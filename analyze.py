"""Check a listing's photos against the listing's own words.

Reads data/listings.json and data/photos/*.jpg, computes a small set of colour statistics
per photo with PIL and numpy, and decides for each *checkable* claim whether the pixels
support it, contradict it, or cannot speak to it at all.

Nothing here is a model with an opinion: every verdict comes from a threshold stated in
THRESHOLDS below, and the numbers behind each verdict are written into data/results.json so
anyone can recompute or dispute them.
"""
import json, glob, os, re
from PIL import Image
import numpy as np

THRESHOLDS = {
    "water_min_frac": 0.030,      # a water claim needs 3% of some frame to be water
    "water_support_frac": 0.080,  # 8%+ and we call it supported rather than partial
    "pool_min_frac": 0.010,       # a pool is small in frame; 1% is enough to exist
    "green_min_frac": 0.050,      # a garden claim needs 5% of some frame to be vegetation
    "bright_luma": 120,           # "bright" needs mean luminance over this in most photos
}
HUE_WATER = (180, 260)
HUE_GREEN = (70, 170)
SAT_MIN = 0.25
VAL_MIN = 0.18

def stats(path):
    im = Image.open(path).convert("RGB").resize((320, 240))
    a = np.asarray(im).astype(np.float32) / 255.0
    mx = a.max(axis=2); mn = a.min(axis=2)
    v = mx
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    hue = np.zeros_like(mx)
    d = mx - mn + 1e-6
    m = (mx == r); hue[m] = ((g - b)[m] / d[m]) % 6
    m = (mx == g); hue[m] = ((b - r)[m] / d[m]) + 2
    m = (mx == b); hue[m] = ((r - g)[m] / d[m]) + 4
    hue *= 60.0
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    water = ((hue >= HUE_WATER[0]) & (hue <= HUE_WATER[1]) & (s >= SAT_MIN) & (v >= VAL_MIN))
    green = ((hue >= HUE_GREEN[0]) & (hue <= HUE_GREEN[1]) & (s >= SAT_MIN) & (v >= VAL_MIN))
    top = slice(0, a.shape[0] // 3)
    sky = ((hue[top] >= HUE_WATER[0]) & (hue[top] <= HUE_WATER[1]) & (s[top] < 0.30) & (v[top] > 0.55))
    return {"file": os.path.basename(path), "w": im.width, "h": im.height,
            "luma": round(float(lum.mean()) * 255, 1),
            "water": round(float(water.mean()), 4),
            "green": round(float(green.mean()), 4),
            "sky_top": round(float(sky.mean()), 4)}

# claim patterns: (id, regex, kind)
CLAIMS = [
    ("sea_view",   r"\b(sea|ocean)\s*(view|front)", "water"),
    ("marina_view", r"\bmarina\s*(view|facing)", "water"),
    ("water_view", r"\b(water|canal|lagoon|beach)\s*(view|front)", "water"),
    ("palm_view",  r"\bpalm\s*(jumeirah)?\s*view", "water"),
    ("pool_view",  r"\bpool\s*view", "pool"),
    ("garden_view", r"\b(garden|park|green)\s*view", "green"),
    ("high_floor", r"\bhigh\s*floor", "unverifiable"),
    ("furnished",  r"\bfurnished\b", "unverifiable"),
    ("bedrooms",   r"\b(\d)\s*bedroom", "unverifiable"),
    ("bathrooms",  r"\b(\d)\s*bathroom", "unverifiable"),
    ("vacant",     r"\bvacant\b", "unverifiable"),
    ("walk_in",    r"\bwalk[- ]in\s*(wardrobe|closet)", "unverifiable"),
    ("bright",     r"\b(bright|sunny|sunlit)\b", "bright"),
]

def verdict(kind, photos):
    if not photos: return "no photos", None
    if kind == "water":
        best = max(p["water"] for p in photos)
        if best >= THRESHOLDS["water_support_frac"]: return "supported", best
        if best >= THRESHOLDS["water_min_frac"]: return "partial", best
        return "contradicted", best
    if kind == "pool":
        best = max(p["water"] for p in photos)
        return ("supported" if best >= THRESHOLDS["pool_min_frac"] else "contradicted"), best
    if kind == "green":
        best = max(p["green"] for p in photos)
        return ("supported" if best >= THRESHOLDS["green_min_frac"] else "contradicted"), best
    if kind == "bright":
        med = float(np.median([p["luma"] for p in photos]))
        return ("supported" if med >= THRESHOLDS["bright_luma"] else "contradicted"), med
    return "cannot verify from pixels", None

def main():
    listings = json.load(open("data/listings.json"))
    out = []
    for L in listings:
        files = sorted(glob.glob("data/photos/%s-*.jpg" % L["key"]))
        photos = [stats(f) for f in files]
        text = " ".join([L.get("title") or "", L.get("desc") or ""]).lower()
        claims = []
        for cid, pat, kind in CLAIMS:
            if re.search(pat, text):
                v, ev = verdict(kind, photos)
                claims.append({"claim": cid, "kind": kind, "verdict": v,
                               "evidence": (round(ev, 4) if isinstance(ev, float) else ev)})
        checkable = [c for c in claims if c["kind"] != "unverifiable"]
        contradicted = [c for c in checkable if c["verdict"] == "contradicted"]
        out.append({"key": L["key"], "title": L["title"], "url": L["url"], "price": L["price"],
                    "beds": L["beds"], "baths": L["baths"], "size": L["size"], "location": L["location"],
                    "broker": L["broker"], "photos": photos, "claims": claims,
                    "checkable": len(checkable), "contradicted": len(contradicted)})
    json.dump({"thresholds": THRESHOLDS, "listings": out}, open("data/results.json", "w"), indent=1)
    tot_c = sum(l["checkable"] for l in out); tot_x = sum(l["contradicted"] for l in out)
    print("listings", len(out), "photos", sum(len(l["photos"]) for l in out),
          "checkable claims", tot_c, "contradicted", tot_x)
    for l in out:
        print(" %-12s %-46s checkable=%d contradicted=%d" % (l["key"], (l["title"] or "")[:46], l["checkable"], l["contradicted"]))
        for c in l["claims"]:
            if c["kind"] != "unverifiable": print("    %-12s %-26s %s" % (c["claim"], c["verdict"], c["evidence"]))

if __name__ == "__main__":
    main()

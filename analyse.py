"""Every number the page shows, computed from visits.csv. Definitions live in the page."""
import csv, json, statistics as st

rows = list(csv.DictReader(open("visits.csv", encoding="utf-8")))
waits = sorted(float(r["wait_min"]) for r in rows)
n = len(rows)
walk = sum(1 for r in rows if r["booked"] == "no")
by_hour = {}
for r in rows:
    h = int(r["hour"]); w = float(r["wait_min"])
    d = by_hour.setdefault(h, {"arrivals": 0, "wait_sum": 0.0, "waits": []})
    d["arrivals"] += 1; d["wait_sum"] += w; d["waits"].append(w)

total_wait = sum(waits)
hours = []
for h in sorted(by_hour):
    d = by_hour[h]
    hours.append({
        "hour": h,
        "arrivals": d["arrivals"],
        "mean_wait": round(d["wait_sum"] / d["arrivals"], 1),
        "total_wait": round(d["wait_sum"], 0),
        "share_of_wait": round(100 * d["wait_sum"] / total_wait, 1),
    })
top2 = sorted(hours, key=lambda x: -x["total_wait"])[:2]
top2 = sorted(top2, key=lambda x: x["hour"])
booked = [float(r["wait_min"]) for r in rows if r["booked"] == "yes"]
walkin = [float(r["wait_min"]) for r in rows if r["booked"] == "no"]

def pct(a, b): return round(100 * a / b, 1)

summary = {
    "visits": n,
    "first_day": min(r["date"] for r in rows),
    "last_day": max(r["date"] for r in rows),
    "branches": sorted({r["branch"] for r in rows}),
    "walkin_share": pct(walk, n),
    "walkin_count": walk,
    "booked_count": n - walk,
    "mean_wait": round(st.mean(waits), 1),
    "median_wait": round(st.median(waits), 1),
    "p90_wait": round(waits[int(0.9 * (n - 1))], 1),
    "max_wait": round(max(waits), 1),
    "total_wait_hours": round(total_wait / 60, 1),
    "mean_wait_walkin": round(st.mean(walkin), 1),
    "mean_wait_booked": round(st.mean(booked), 1),
    "hours": hours,
    "top2": top2,
    "top2_share": round(sum(h["share_of_wait"] for h in top2), 1),
    "top2_wait_hours": round(sum(h["total_wait"] for h in top2) / 60, 1),
    "over_16min": pct(sum(1 for w in waits if w > 16), n),
}
json.dump(summary, open("summary.json", "w"), indent=1)
print(json.dumps({k: v for k, v in summary.items() if k not in ("hours", "top2")}, indent=1))
print("top2:", [(h["hour"], h["mean_wait"], h["share_of_wait"]) for h in summary["top2"]], "combined share", summary["top2_share"])
print("per hour:", [(h["hour"], h["arrivals"], h["mean_wait"], h["share_of_wait"]) for h in hours])

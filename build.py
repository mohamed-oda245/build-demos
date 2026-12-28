"""Write index.html from summary.json. No CDN, no external font, no script: one file that opens offline."""
import json, datetime

s = json.load(open("summary.json"))
t = open("template.html", encoding="utf-8").read()

top2 = s["top2"]
peak = max(s["hours"], key=lambda h: h["mean_wait"])
maxbar = max(h["mean_wait"] for h in s["hours"]) or 1

rows = []
for h in s["hours"]:
    width = round(100 * h["mean_wait"] / maxbar, 1)
    cls = " class=\"peak\"" if h["hour"] in [x["hour"] for x in top2] else ""
    rows.append(
        f"<tr{cls}><td>{h['hour']:02d}:00</td><td class=\"num\">{h['arrivals']:,}</td>"
        f"<td class=\"num\">{h['mean_wait']}</td>"
        f"<td class=\"bar-cell\"><span class=\"bar\" style=\"width:{width}%\"></span></td>"
        f"<td class=\"num\">{h['share_of_wait']}%</td></tr>")

def mins(m):
    return f"{m:.1f}".rstrip("0").rstrip(".")

v = {
 "VISITS": f"{s['visits']:,}",
 "FIRST": s["first_day"], "LAST": s["last_day"],
 "BRANCHES": " and ".join(s["branches"]),
 "WALKIN_SHARE": f"{s['walkin_share']}",
 "WALKIN_COUNT": f"{s['walkin_count']:,}",
 "BOOKED_COUNT": f"{s['booked_count']:,}",
 "MEAN": mins(s["mean_wait"]), "MEDIAN": mins(s["median_wait"]),
 "P90": mins(s["p90_wait"]), "MAX": mins(s["max_wait"]),
 "WAIT_HOURS": f"{s['total_wait_hours']:,.0f}",
 "OVER16": f"{s['over_16min']}",
 "TOP2_SHARE": f"{s['top2_share']}", "TOP2_HOURS": f"{s['top2_wait_hours']:,.0f}",
 "H1": f"{top2[0]['hour']:02d}:00", "H1_MEAN": mins(top2[0]['mean_wait']), "H1_SHARE": f"{top2[0]['share_of_wait']}",
 "H2": f"{top2[1]['hour']:02d}:00", "H2_MEAN": mins(top2[1]['mean_wait']), "H2_SHARE": f"{top2[1]['share_of_wait']}",
 "PEAK": f"{peak['hour']:02d}:00", "PEAK_MEAN": mins(peak['mean_wait']),
 "WALKIN_MEAN": mins(s["mean_wait_walkin"]), "BOOKED_MEAN": mins(s["mean_wait_booked"]),
 "ROWS": "\n".join(rows),
 "BUILT": datetime.date.today().isoformat(),
}
for k, val in v.items():
    t = t.replace("{{" + k + "}}", str(val))
open("index.html", "w", encoding="utf-8").write(t)
print("index.html written:", len(t), "bytes")

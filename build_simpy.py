"""Fill template.html from results.json. No CDN, no script, one file that opens offline."""
import json, datetime, simpy, csv

r = json.load(open("results.json"))
A, B, C, D = (r["arms"][k] for k in "ABCD")
pub = r["published_page"]
visits = list(csv.DictReader(open("visits.csv", encoding="utf-8")))
days = len({v["date"] for v in visits})
saved = round(A["total_wait_hours"] - C["total_wait_hours"], 1)
ratio = round(saved / C["extra_room_hours"], 1)

def row(key, arm, cls=""):
    return (f"<tr{cls}><td class=\"arm\">{key}<small>{arm['label']}</small></td>"
            f"<td class=\"num\">{arm['mean_wait']}</td><td class=\"num hide-sm\">{arm['median_wait']}</td>"
            f"<td class=\"num\">{arm['p90_wait']}</td><td class=\"num\">{arm['over_16min']}%</td>"
            f"<td class=\"num\">{arm['total_wait_hours']:,.0f}</td>"
            f"<td class=\"num hide-sm\">{arm['extra_room_hours'] or '-'}</td></tr>")

rows = "\n".join([row("A", A), row("B", B, " class=\"warn\""), row("C", C, " class=\"best\""), row("D", D)])

v = {
 "VISITS": f"{A['visits']:,}", "FIRST": visits[0]["date"], "LAST": visits[-1]["date"],
 "TRIGGER": str(r["extra_room_trigger"]), "IDLE": str(r["extra_room_idle_min"]),
 "A_MEAN": f"{A['mean_wait']}", "B_MEAN": f"{B['mean_wait']}", "C_MEAN": f"{C['mean_wait']}",
 "A_BOOKED": f"{A['mean_wait_booked']}", "B_BOOKED": f"{B['mean_wait_booked']}",
 "A_WALKIN": f"{A['mean_wait_walkin']}", "B_WALKIN": f"{B['mean_wait_walkin']}",
 "D_BOOKED": f"{D['mean_wait_booked']}", "D_WALKIN": f"{D['mean_wait_walkin']}",
 "A_WAITHOURS": f"{A['total_wait_hours']:,.0f}", "C_EXTRA": f"{C['extra_room_hours']}",
 "SAVED": f"{saved:,.0f}", "RATIO": f"{ratio}",
 "PERDAY_ROOM": f"{round(C['extra_room_hours']/days,1)}",
 "PERDAY_WAIT": f"{round(saved/days,1)}", "DAYS": str(days),
 "PUB_MEAN": f"{pub['mean_wait']}", "SSEED": str(r["service_seed"]),
 "SIMPY": simpy.__version__, "BUILT": datetime.date.today().isoformat(),
 "ROWS": rows,
}
t = open("template_simpy.html", encoding="utf-8").read()
for k, val in v.items():
    t = t.replace("{{" + k + "}}", str(val))
assert "{{" not in t, "unfilled placeholder"
open("index.html", "w", encoding="utf-8").write(t)
print("index.html written:", len(t), "bytes")

"""Seeded arrival and service-start timestamps for a two-branch Gulf primary-care group.

This is simulated data. It is not a real clinic's export, it is generated so the page
has something to measure, and every page built from it says so. Seed 20261228: the same
run always produces the same file.
"""
import csv, random, datetime as dt

random.seed(20261228)
BRANCHES = ["Al Wasl", "Deira"]
DOCTORS = {"Al Wasl": 2, "Deira": 2}   # consulting rooms open at once, per branch
RATE = {8: 4, 9: 9, 10: 11, 11: 10, 12: 6, 13: 5, 14: 7, 15: 8, 16: 7, 17: 6, 18: 4, 19: 2}
WALKIN_P = {8: 0.84, 9: 0.86, 10: 0.85, 11: 0.83, 12: 0.80, 13: 0.78,
            14: 0.79, 15: 0.81, 16: 0.82, 17: 0.82, 18: 0.80, 19: 0.78}

rows = []
start = dt.date(2026, 12, 1)
day = start
vid = 0
while day <= dt.date(2026, 12, 27):
    if day.weekday() != 6:
        for branch in BRANCHES:
            servers = [dt.datetime.combine(day, dt.time(8, 0))] * DOCTORS[branch]
            for hour in sorted(RATE):
                n = max(0, int(round(random.gauss(RATE[hour], 1.6))))
                arrivals = sorted(dt.datetime.combine(day, dt.time(hour, 0)) +
                                  dt.timedelta(minutes=random.uniform(0, 59)) for _ in range(n))
                for arr in arrivals:
                    k = min(range(len(servers)), key=lambda i: servers[i])
                    svc = max(arr, servers[k])
                    dur = max(4.0, random.lognormvariate(2.60, 0.40))   # mean about 15 minutes
                    servers[k] = svc + dt.timedelta(minutes=dur)
                    vid += 1
                    rows.append({
                        "visit_id": f"V{vid:05d}",
                        "date": day.isoformat(),
                        "branch": branch,
                        "hour": hour,
                        "arrival": arr.strftime("%Y-%m-%d %H:%M:%S"),
                        "service_start": svc.strftime("%Y-%m-%d %H:%M:%S"),
                        "wait_min": round((svc - arr).total_seconds() / 60, 1),
                        "booked": "no" if random.random() < WALKIN_P[hour] else "yes",
                    })
    day += dt.timedelta(days=1)

with open("visits.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"{len(rows)} visits written, {start} to {day - dt.timedelta(days=1)}, seed 20261228")

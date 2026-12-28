"""Four queue designs over one arrival stream, in SimPy (row 345 of the library).

Same arrivals as the published walk-in page (visits.csv, seed 20261228). The arms differ only in
the two things that page said it could not model: booked-patient priority, and a third room that
opens when the queue builds. Every arm sees the same arrivals and the same service draws
(common random numbers), so a difference between arms is the rule, not the sample.
"""
import csv, json, random, statistics as st, datetime as dt
import simpy

SERVICE_SEED = 20261229
EXTRA_ROOM_TRIGGER = 6
EXTRA_ROOM_IDLE_MIN = 10

rows = list(csv.DictReader(open("visits.csv", encoding="utf-8")))
t0 = min(dt.datetime.strptime(r["arrival"], "%Y-%m-%d %H:%M:%S") for r in rows)
rng = random.Random(SERVICE_SEED)
service = [max(4.0, rng.lognormvariate(2.60, 0.40)) for _ in rows]

by_branch = {}
for i, r in enumerate(rows):
    arr = dt.datetime.strptime(r["arrival"], "%Y-%m-%d %H:%M:%S")
    by_branch.setdefault(r["branch"], []).append(
        {"t": (arr - t0).total_seconds() / 60.0, "walkin": r["booked"] == "no",
         "svc": service[i], "id": r["visit_id"]})


class Clinic:
    def __init__(self, env, visits, priority, extra_room):
        self.env, self.priority, self.extra_on = env, priority, extra_room
        self.queue = simpy.PriorityStore(env)
        self.log, self.extra_hours, self.extra_open, self.seq = [], 0.0, False, 0
        for _ in range(2):
            env.process(self.room())
        for v in visits:
            env.process(self.patient(v))

    def patient(self, v):
        self.seq += 1
        yield self.env.timeout(v["t"])          # wait until this patient actually arrives
        ev = self.env.event()
        prio = 0 if (self.priority and not v["walkin"]) else 1
        yield self.queue.put((prio, self.seq, v["t"], v["svc"], v["walkin"], ev))
        if self.extra_on and not self.extra_open and len(self.queue.items) >= EXTRA_ROOM_TRIGGER:
            self.extra_open = True
            self.extra_start = self.env.now
            self.env.process(self.extra_room_process())
        yield ev

    def serve(self):
        prio, seq, t, svc, walkin, ev = yield self.queue.get()
        self.log.append((self.env.now - t, walkin))
        ev.succeed()
        yield self.env.timeout(svc)

    def room(self):
        while True:
            yield from self.serve()

    def extra_room_process(self):
        idle_since = None
        while True:
            if not self.queue.items:
                if idle_since is None:
                    idle_since = self.env.now
                if self.env.now - idle_since >= EXTRA_ROOM_IDLE_MIN:
                    self.extra_open = False
                    self.extra_hours += (self.env.now - self.extra_start) / 60.0
                    return
                yield self.env.timeout(1)
                continue
            idle_since = None
            yield from self.serve()


def run(priority, extra_room):
    waits, wi, bk, extra = [], [], [], 0.0
    for branch, visits in by_branch.items():
        env = simpy.Environment()
        c = Clinic(env, visits, priority, extra_room)
        env.run(until=60 * 60 * 24 * 30)
        for w, is_walkin in c.log:
            waits.append(w)
            (wi if is_walkin else bk).append(w)
        extra += c.extra_hours
    ws = sorted(waits); n = len(waits)
    return {"visits": n, "mean_wait": round(st.mean(waits), 1), "median_wait": round(st.median(waits), 1),
            "p90_wait": round(ws[int(0.9 * (n - 1))], 1), "mean_wait_walkin": round(st.mean(wi), 1),
            "mean_wait_booked": round(st.mean(bk), 1), "walkin_n": len(wi), "booked_n": len(bk),
            "over_16min": round(100 * sum(1 for w in waits if w > 16) / n, 1),
            "total_wait_hours": round(sum(waits) / 60, 1), "extra_room_hours": round(extra, 1)}


arms = {
    "A": ("First-come-first-served, two rooms (what the page assumed)", run(False, False)),
    "B": ("Booked patients served first, two rooms", run(True, False)),
    "C": ("First-come-first-served, third room at a queue of 6", run(False, True)),
    "D": ("Booked first, third room at a queue of 6", run(True, True)),
}
pub = list(csv.DictReader(open("visits.csv", encoding="utf-8")))
pw = sorted(float(r["wait_min"]) for r in pub)
out = {"source": "visits.csv, seed 20261228, 3,645 visits, two branches, 1-26 Dec 2026",
       "service_seed": SERVICE_SEED, "extra_room_trigger": EXTRA_ROOM_TRIGGER,
       "extra_room_idle_min": EXTRA_ROOM_IDLE_MIN,
       "published_page": {"mean_wait": round(st.mean(pw), 1), "median_wait": round(st.median(pw), 1),
                          "p90_wait": round(pw[int(0.9 * (len(pw) - 1))], 1),
                          "mean_wait_walkin": round(st.mean([float(r["wait_min"]) for r in pub if r["booked"] == "no"]), 1),
                          "mean_wait_booked": round(st.mean([float(r["wait_min"]) for r in pub if r["booked"] == "yes"]), 1)},
       "arms": {k: {"label": v[0], **v[1]} for k, v in arms.items()}}
json.dump(out, open("results.json", "w"), indent=1)
for k in "ABCD":
    a = out["arms"][k]
    print(k, "| mean", a["mean_wait"], "| walkin", a["mean_wait_walkin"], "| booked", a["mean_wait_booked"],
          "| p90", a["p90_wait"], "| >16", a["over_16min"], "| wait-h", a["total_wait_hours"],
          "| extra-h", a["extra_room_hours"])
print("published:", out["published_page"])

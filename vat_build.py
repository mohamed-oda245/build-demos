"""Turn vat_jobs.csv into tax invoices, a reconciliation and a refusal list.

Rules applied, and printed on the page:
  - a job becomes one invoice; a row that cannot be invoiced is refused with the reason
  - the invoice carries the fields the FTA sheet lists (read 29 Dec 2026)
  - VAT is 5% (UAE Ministry of Finance, read 29 Dec 2026)
  - an invoice dated more than 14 days after the supply is issued and flagged
"""
import csv, json, datetime as dt
from decimal import Decimal, ROUND_HALF_UP

VAT_RATE = Decimal("0.05")
D = lambda x: Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

rows = list(csv.DictReader(open("vat_jobs.csv", encoding="utf-8")))
invoices, refused = [], []

for r in rows:
    why = []
    try:
        qty = Decimal(str(r["quantity"]).strip())
        if qty <= 0: why.append("quantity is zero or negative")
    except Exception:
        why.append("quantity is not a number (%r)" % r["quantity"])
    try:
        unit = Decimal(str(r["unit_price_aed"]).strip())
        if unit <= 0: why.append("unit price is zero or negative")
    except Exception:
        why.append("unit price is not a number (%r)" % r["unit_price_aed"])
    if not (r["service_en"].strip() or r["service_ar"].strip()):
        why.append("no description of the service")
    try:
        supply = dt.date.fromisoformat(r["supply_date"].strip())
        issue = dt.date.fromisoformat(r["invoice_date"].strip())
        if issue < supply: why.append("invoice dated before the supply")
    except Exception:
        why.append("a date could not be read"); supply = issue = None
    if why:
        refused.append({"job_id": r["job_id"], "customer": r["customer_name"], "why": why})
        continue
    invoices.append({"job_id": r["job_id"], "customer_id": r["customer_id"],
                     "customer": r["customer_name"], "customer_ar": r["customer_name_ar"],
                     "address": r["customer_address"], "trn": r["customer_trn"],
                     "service_en": r["service_en"], "service_ar": r["service_ar"],
                     "qty": str(qty), "unit": str(unit), "line": str(D(qty * unit)),
                     "supply": supply.isoformat(), "issue": issue.isoformat(),
                     "late_days": (issue - supply).days})

invoices.sort(key=lambda i: (i["issue"], i["job_id"]))
for n, inv in enumerate(invoices, 1):
    inv["number"] = "INV-2026-%04d" % n
    sub = Decimal(inv["line"]); vat = D(sub * VAT_RATE)
    inv["subtotal"] = str(sub); inv["vat"] = str(vat); inv["total"] = str(D(sub + vat))

tot_ex = sum(Decimal(i["subtotal"]) for i in invoices)
tot_vat = sum(Decimal(i["vat"]) for i in invoices)
tot_inc = sum(Decimal(i["total"]) for i in invoices)
control = sum(Decimal(i["line"]) for i in invoices)
late = [i for i in invoices if i["late_days"] > 14]

by_customer = {}
for i in invoices:
    c = by_customer.setdefault(i["customer_id"], {"name": i["customer"], "name_ar": i["customer_ar"],
                                                  "invoices": 0, "ex": Decimal(0), "vat": Decimal(0), "inc": Decimal(0)})
    c["invoices"] += 1
    c["ex"] += Decimal(i["subtotal"]); c["vat"] += Decimal(i["vat"]); c["inc"] += Decimal(i["total"])
for c in by_customer.values():
    for k in ("ex", "vat", "inc"): c[k] = str(c[k])

results = {
    "jobs_read": len(rows), "invoices": len(invoices), "refused": len(refused),
    "customers": len(by_customer), "vat_rate_pct": 5,
    "total_ex": str(tot_ex), "total_vat": str(tot_vat), "total_inc": str(tot_inc),
    "control_sum_matches": control == tot_ex, "late_invoices": len(late),
    "late_detail": [{"number": i["number"], "job": i["job_id"], "days": i["late_days"]} for i in late],
    "first_invoice_date": min(i["issue"] for i in invoices),
    "last_invoice_date": max(i["issue"] for i in invoices),
    "by_customer": by_customer, "refused_rows": refused, "invoice_list": invoices,
}
json.dump(results, open("vat_results.json", "w"), indent=1, ensure_ascii=False)
print("%d rows -> %d invoices, %d refused, %d late" % (len(rows), len(invoices), len(refused), len(late)))
print("ex %s + VAT %s = %s; control sum matches: %s" % (tot_ex, tot_vat, tot_inc, control == tot_ex))

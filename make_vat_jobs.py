"""Seeded job rows for a small UAE service business that bills from a spreadsheet.

Every row is one completed job. The business has five customers and bills monthly.
Two rows are deliberately broken, and one breaks the 14-day invoicing rule, so the
builder has something to refuse and something to flag.
"""
import csv, random, datetime as dt

random.seed(20261229)
CUSTOMERS = [
    ("C001", "Al Wasl Facilities LLC", "الوصي للمرافق", "Office 1204, Business Bay, Dubai", "[recipient TRN]"),
    ("C002", "Marina Tower Owners Association", "جمعية ملاك برج المارينا", "Marina Walk, Dubai Marina, Dubai", "[recipient TRN]"),
    ("C003", "Green Oasis Clinic", "عيادة الواحة الخضراء", "Al Wasl Road, Jumeirah 1, Dubai", "[recipient TRN]"),
    ("C004", "Falcon Logistics FZE", "فالكون للخدمات اللوجستية", "Jebel Ali Free Zone, Dubai", "[recipient TRN]"),
    ("C005", "Sunrise Bakery", "مخبز الشروق", "Al Rigga Road, Deira, Dubai", "[recipient TRN]"),
]
SERVICES = [
    ("AC maintenance visit", "زيارة صيانة مكيفات", 350.00),
    ("Deep cleaning, 2BR unit", "تنظيف عميق، وحدة غرفتين", 480.00),
    ("Plumbing repair callout", "زيارة إصلاح سباكة", 275.00),
    ("Annual maintenance contract, monthly instalment", "عقد صيانة سنوي، قسط شهري", 1250.00),
    ("Emergency callout, after hours", "زيارة طارئة خارج الدوام", 600.00),
    ("Water tank cleaning and certification", "تنظيف خزان المياه وإصدار الشهادة", 900.00),
]

rows = []
inv_day = dt.date(2026, 12, 1)
n = 0
for c in CUSTOMERS:
    for _ in range(random.randint(3, 5)):
        n += 1
        svc_ar, svc_en = random.choice([(s[1], s[0]) for s in SERVICES])
        unit = next(s[2] for s in SERVICES if s[0] == svc_en)
        qty = random.choice([1, 1, 1, 2, 3])
        supply = inv_day + dt.timedelta(days=random.randint(0, 12))
        issue = supply + dt.timedelta(days=random.randint(0, 6))
        rows.append({
            "job_id": f"J{n:03d}", "customer_id": c[0], "customer_name": c[1],
            "customer_name_ar": c[2], "customer_address": c[3], "customer_trn": c[4],
            "service_en": svc_en, "service_ar": svc_ar, "quantity": qty,
            "unit_price_aed": f"{unit:.2f}",
            "supply_date": supply.isoformat(), "invoice_date": issue.isoformat(),
        })

# one job invoiced 20 days after the supply: the 14-day rule is broken, not the data
rows.append({"job_id": "J900", "customer_id": "C003", "customer_name": "Green Oasis Clinic",
             "customer_name_ar": "عيادة الواحة الخضراء", "customer_address": "Al Wasl Road, Jumeirah 1, Dubai",
             "customer_trn": "[recipient TRN]", "service_en": "AC maintenance visit",
             "service_ar": "زيارة صيانة مكيفات", "quantity": 1, "unit_price_aed": "350.00",
             "supply_date": "2026-12-02", "invoice_date": "2026-12-22"})
# two rows that cannot become invoices
rows.append({"job_id": "J901", "customer_id": "C001", "customer_name": "Al Wasl Facilities LLC",
             "customer_name_ar": "الوصي للمرافق", "customer_address": "Office 1204, Business Bay, Dubai",
             "customer_trn": "[recipient TRN]", "service_en": "Deep cleaning, 2BR unit",
             "service_ar": "تنظيف عميق، وحدة غرفتين", "quantity": "three", "unit_price_aed": "480.00",
             "supply_date": "2026-12-10", "invoice_date": "2026-12-12"})
rows.append({"job_id": "J902", "customer_id": "C004", "customer_name": "Falcon Logistics FZE",
             "customer_name_ar": "فالكون للخدمات اللوجستية", "customer_address": "Jebel Ali Free Zone, Dubai",
             "customer_trn": "[recipient TRN]", "service_en": "", "service_ar": "",
             "quantity": 1, "unit_price_aed": "275.00",
             "supply_date": "2026-12-14", "invoice_date": "2026-12-15"})

random.shuffle(rows)
with open("vat_jobs.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"{len(rows)} job rows written, {len(CUSTOMERS)} customers, seed 20261229")

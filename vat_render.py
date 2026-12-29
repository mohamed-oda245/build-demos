"""Render invoices.html from vat_results.json. No CDN, no script, one file that opens offline."""
import json, datetime
from decimal import Decimal

r = json.load(open("vat_results.json", encoding="utf-8"))
money = lambda s: "{:,.2f}".format(Decimal(s))

def invoice_html(i):
    late = i["late_days"] > 14
    flag = (f'<p class="flag">Issued {i["late_days"]} days after the supply, above the 14-day limit.</p>'
            if late else "")
    return f"""  <article class="inv{' late' if late else ''}">
    <div class="inv-top">
      <div class="t">TAX INVOICE<span class="rtl">فاتورة ضريبية</span></div>
      <div class="inv-meta">No. <b>{i['number']}</b><br>Issued <b>{i['issue']}</b><br>Supply <b>{i['supply']}</b></div>
    </div>
    <div class="parties">
      <div><div class="h">Supplier</div>[your business name]<br>[street, area]<br>Dubai, United Arab Emirates<br>TRN [your TRN]</div>
      <div><div class="h">Recipient</div>{i['customer']}<br><span class="rtl">{i['customer_ar']}</span><br>{i['address']}<br>TRN {i['trn']}</div>
    </div>
    <table>
      <thead><tr><th scope="col">Description / الوصف</th><th scope="col" class="num">Qty</th><th scope="col" class="num">Unit AED</th><th scope="col" class="num">VAT</th><th scope="col" class="num">Amount AED</th></tr></thead>
      <tbody><tr><td>{i['service_en']}<br><span class="rtl">{i['service_ar']}</span></td><td class="num">{i['qty']}</td><td class="num">{money(i['unit'])}</td><td class="num">{r['vat_rate_pct']}%</td><td class="num">{money(i['line'])}</td></tr></tbody>
    </table>
    <div class="totals"><table>
      <tr><td>Subtotal</td><td class="num">{money(i['subtotal'])}</td></tr>
      <tr><td>VAT {r['vat_rate_pct']}%</td><td class="num">{money(i['vat'])}</td></tr>
      <tr class="grand"><td>Total AED</td><td class="num">{money(i['total'])}</td></tr>
    </table></div>
    {flag}
  </article>"""

refused_rows = "\n".join(
    f"<tr><td>{x['job_id']}</td><td>{x['customer']}</td><td>{'; '.join(x['why'])}</td></tr>"
    for x in r["refused_rows"]) or "<tr><td colspan=\"3\">none</td></tr>"

customer_rows = "\n".join(
    f"<tr><td>{c['name']}<br><span class=\"rtl\">{c['name_ar']}</span></td><td class=\"num\">{c['invoices']}</td>"
    f"<td class=\"num\">{money(c['ex'])}</td><td class=\"num\">{money(c['vat'])}</td><td class=\"num\">{money(c['inc'])}</td></tr>"
    for _, c in sorted(r["by_customer"].items()))

late_detail = "; ".join(f"{d['number']} ({d['job']}, {d['days']} days)" for d in r["late_detail"]) or "none"

v = {
 "JOBS": str(r["jobs_read"]), "INVOICES": str(r["invoices"]), "REFUSED": str(r["refused"]),
 "CUSTOMERS": str(r["customers"]), "LATE": str(r["late_invoices"]), "LATE_DETAIL": late_detail,
 "TOTAL_EX": money(r["total_ex"]), "TOTAL_VAT": money(r["total_vat"]), "TOTAL_INC": money(r["total_inc"]),
 "CONTROL": "the control sum matches, and every fils in the spreadsheet is in an invoice" if r["control_sum_matches"]
            else "THE CONTROL SUM DOES NOT MATCH: a row was dropped between the spreadsheet and this page",
 "FIRST": r["first_invoice_date"], "LAST": r["last_invoice_date"],
 "REFUSED_ROWS": refused_rows, "CUSTOMER_ROWS": customer_rows,
 "INVOICES_HTML": "\n".join(invoice_html(i) for i in r["invoice_list"]),
 "BUILT": datetime.date.today().isoformat(),
}
t = open("vat_template.html", encoding="utf-8").read()
for k, val in v.items():
    t = t.replace("{{" + k + "}}", str(val))
assert "{{" not in t, "unfilled placeholder"
open("vat-invoices.html", "w", encoding="utf-8").write(t)
print("vat-invoices.html written:", len(t), "bytes,", r["invoices"], "invoices rendered")

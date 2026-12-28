"""Build the publishable page from data/results-public.json.

No photographs, no listing titles, no brokerages, no source links: the page is a tool a
brokerage can point at its own listings, with one worked example that is not identifiable.
"""
import json, html
R = json.load(open('data/results-public.json'))
L = R['listings']; T = R['thresholds']
tot_c = sum(l['checkable'] for l in L); tot_x = sum(l['contradicted'] for l in L)
ex = L[0] if L else {'photos': [], 'claims': [], 'checkable': 0, 'contradicted': 0, 'label': ''}
NAMES = {'sea_view':'sea view','marina_view':'marina view','water_view':'water / beach view','palm_view':'Palm view',
         'pool_view':'pool view','garden_view':'garden / park view','high_floor':'high floor','furnished':'furnished',
         'bedrooms':'bedroom count','bathrooms':'bathroom count','vacant':'vacant on transfer','walk_in':'walk-in wardrobe',
         'bright':'bright / sunlit'}
def chip(v):
    cls = {'contradicted':'bad','supported':'ok','partial':'mid'}.get(v,'na')
    return '<span class="chip %s">%s</span>' % (cls, html.escape(v))
def ev(c):
    if c['evidence'] is None: return '—'
    if c['kind'] in ('water','pool','green'): return '%.1f%% of the best frame' % (c['evidence']*100)
    if c['kind'] == 'bright': return 'median luminance %.0f / 255' % c['evidence']
    return '—'
rows = ''.join('<tr><td>%s</td><td>%s</td><td class="ev">%s</td></tr>'
               % (NAMES.get(c['claim'], c['claim']), chip(c['verdict']), ev(c)) for c in ex['claims'])
frames = ''.join('<tr><td>%d</td><td>%.1f%%</td><td>%.1f%%</td><td>%.0f</td></tr>'
                 % (p['frame'], p['water']*100, p['green']*100, p['luma']) for p in ex['photos'])
hit = [c for c in ex['claims'] if c['verdict'] == 'contradicted']
hitline = ('; '.join('%s — no frame shows it above the threshold, best frame %.1f%% water'
                     % (NAMES.get(c['claim'], c['claim']), (c['evidence'] or 0)*100) for c in hit)
           if hit else 'none on this example')

page = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Check a listing's photos against its own words</title>
<style>
 :root { --ink:#14120f; --dim:#6b635a; --line:#e2ddd4; --bg:#faf8f4; --bad:#a3341f; --ok:#2f6b46; --mid:#8a6a1f; }
 * { box-sizing:border-box; }
 body { margin:0; background:var(--bg); color:var(--ink); font:15px/1.6 ui-serif,Georgia,serif; }
 .wrap { max-width:960px; margin:0 auto; padding:52px 24px 80px; }
 h1 { font-size:36px; line-height:1.12; margin:0 0 12px; letter-spacing:-.015em; }
 .lede { color:#3a352e; max-width:64ch; margin:0 0 30px; font-size:16px; }
 .hero { display:flex; gap:30px; align-items:flex-end; border-top:1px solid var(--line); border-bottom:1px solid var(--line); padding:24px 0; margin-bottom:14px; flex-wrap:wrap; }
 .big { font:600 66px/1 ui-sans-serif,system-ui,sans-serif; letter-spacing:-.03em; color:var(--bad); }
 .bigsmall { font:600 30px/1.2 ui-sans-serif,system-ui,sans-serif; color:var(--dim); }
 .hero p { margin:0; color:var(--dim); max-width:48ch; font-size:14px; }
 .ex { background:#fff; border:1px solid var(--line); padding:20px 22px; margin:22px 0 34px; }
 .ex h2 { font-size:17px; margin:0 0 4px; }
 .ex .sub { color:var(--dim); font-size:13px; margin:0 0 14px; }
 table { width:100%; border-collapse:collapse; font-size:14px; }
 th { text-align:left; font:600 11px/1 ui-sans-serif,system-ui,sans-serif; text-transform:uppercase; letter-spacing:.07em; color:var(--dim); padding:6px 8px; border-bottom:1px solid var(--line); }
 td { padding:7px 8px; border-bottom:1px solid #f1ede6; }
 td.ev { color:var(--dim); font-size:13px; }
 .chip { display:inline-block; font:600 11px/1 ui-sans-serif,system-ui,sans-serif; text-transform:uppercase; letter-spacing:.05em; padding:4px 7px; border-radius:2px; }
 .chip.bad { background:#f7e3de; color:var(--bad); } .chip.ok { background:#e3f0e7; color:var(--ok); }
 .chip.mid { background:#f6efdc; color:var(--mid); } .chip.na { background:#eeeae3; color:var(--dim); }
 .cta { border:1px solid #cfc7b8; background:#fff; padding:18px 20px; margin:30px 0; }
 .cta p { margin:0; }
 .cta b { font-size:16px; }
 h3 { font-size:16px; margin:34px 0 10px; }
 .method { border-top:1px solid var(--line); padding-top:16px; font-size:14px; color:#3a352e; }
 .method code { background:#f1ede6; padding:1px 4px; font-size:12.5px; }
 .limits { background:#fff; border:1px solid var(--line); padding:16px 18px; font-size:14px; }
 ul { padding-left:18px; }
 footer { color:var(--dim); font-size:12.5px; margin-top:34px; border-top:1px solid var(--line); padding-top:16px; }
 @media (max-width:700px){ .hero{gap:16px;} h1{font-size:28px;} }
</style></head><body><div class="wrap">
<h1>Check a listing's photos against its own words</h1>
<p class="lede">Point this at one of your listings. It reads the words in the listing, measures every photo, and tells you which claims the pictures do not support — before a buyer notices. No photographs are published here, only the measurements.</p>

<div class="hero">
  <div class="big">__TOTX__</div>
  <div class="bigsmall">of __TOTC__</div>
  <p>claims a photo can settle, contradicted across the five listings we checked. The worked example below is one of them, and the rest of its claims were supported. Claims a photo cannot settle are listed as cannot verify and left out of the count.</p>
</div>

<div class="ex">
  <h2>Worked example: __LABEL__</h2>
  <p class="sub">__NPH__ photos, __NC__ checkable claims, __NX__ contradicted. The listing is not named and its photographs are not shown: the numbers below are the whole of what the check returns.</p>
  <table><thead><tr><th>claim in the listing</th><th>what the photos say</th><th>evidence</th></tr></thead><tbody>__ROWS__</tbody></table>
</div>

<h3>The same eight photos, frame by frame</h3>
<table><thead><tr><th>frame</th><th>water</th><th>green</th><th>luminance</th></tr></thead><tbody>__FRAMES__</tbody></table>
<p class="sub" style="color:var(--dim);font-size:13px;margin-top:8px">This is what the check returns instead of a verdict you have to trust: the measurement behind each one.</p>

<div class="cta">
  <p><b>Send a listing and you get this back for yours.</b><br>
  One listing link, or a set. You get the claims table, the per-frame numbers and the list of claims the check cannot settle, in the same shape as above. Nothing about your listing is published, and the photographs never leave your page.</p>
</div>

<h3>How the comparison is computed</h3>
<div class="method">
<p>Each photo is resized to 320×240 and converted to HSV. Three numbers are measured per frame:</p>
<ul>
<li><b>water</b>: pixels with hue 180–260°, saturation ≥ 0.25, value ≥ 0.18. Catches sea, marina, lagoon and most pools.</li>
<li><b>green</b>: pixels with hue 70–170°, saturation ≥ 0.25, value ≥ 0.18. Catches lawns, trees and planting.</li>
<li><b>luminance</b>: mean of 0.2126R + 0.7152G + 0.0722B, for "bright" claims.</li>
</ul>
<p>A view claim is <b>contradicted</b> when no frame reaches the threshold: water below __WMIN__% of the best frame for a sea, marina or beach view, water below __PMIN__% for a pool view, green below __GMIN__% for a garden or park view, median luminance under __BRIGHT__ for "bright". It is <b>supported</b> at __WSUP__% water or above and <b>partial</b> between the two. Every threshold sits in <code>THRESHOLDS</code> at the top of <code>analyze.py</code>; change one and the page changes with it.</p>
<p>The script and the numbers behind every verdict are in this folder: <code>analyze.py</code>, <code>build_page.py</code>, <code>data/results-public.json</code>.</p>
</div>

<h3>What this does not check</h3>
<div class="limits">
<ul>
<li><b>Anything that needs object detection.</b> Bedroom counts, "fully furnished", "walk-in wardrobe", "vacant on transfer" and "high floor" cannot be settled from pixels, so they are marked <b>cannot verify</b> and excluded from the count. That is why the number is out of __TOTC__ and not out of every claim in the listing.</li>
<li><b>Colour is a proxy, not a reading.</b> A blue sofa counts as water; a grey sea under cloud does not. The per-frame numbers are printed so you can see where the proxy is wrong — and it will be wrong sometimes, which is why the raw numbers ship with the verdict.</li>
<li><b>Your photos are yours.</b> Nothing is republished, cached publicly or shown to anyone else. The check reads them and returns numbers.</li>
</ul>
</div>

<footer>Worked example measured on __DATE__ from a live Dubai sale listing, anonymised: no name, no brokerage, no photographs. Method, thresholds and every per-frame number are in this folder so the result can be recomputed or disputed.</footer>
</div></body></html>"""

page = (page.replace('__TOTX__', str(tot_x)).replace('__TOTC__', str(tot_c))
            .replace('__LABEL__', html.escape(ex['label'])).replace('__NPH__', str(len(ex['photos'])))
            .replace('__NC__', str(ex['checkable'])).replace('__NX__', str(ex['contradicted']))
            .replace('__ROWS__', rows).replace('__FRAMES__', frames)
            .replace('__WMIN__', '%.0f' % (T['water_min_frac']*100))
            .replace('__PMIN__', '%.0f' % (T['pool_min_frac']*100))
            .replace('__GMIN__', '%.0f' % (T['green_min_frac']*100))
            .replace('__BRIGHT__', str(T['bright_luma']))
            .replace('__WSUP__', '%.0f' % (T['water_support_frac']*100))
            .replace('__DATE__', R.get('checked_on','')))
open('listing-photo-check.html','w').write(page)
print('wrote listing-photo-check.html', len(page), 'bytes', tot_x, 'of', tot_c, '| example', ex['label'], ex['contradicted'], 'of', ex['checkable'])

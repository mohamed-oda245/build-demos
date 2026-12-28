"""Recompute every verdict from the published per-frame numbers.

The photographs are not published, but the measurements are, so a reader can check that each
verdict follows from the numbers under the stated thresholds. Exits non-zero on any mismatch.
"""
import json, sys
R = json.load(open('data/results-public.json'))
T = R['thresholds']
bad = 0
for L in R['listings']:
    photos = L['photos']
    for c in L['claims']:
        k, v = c['kind'], c['verdict']
        if k == 'unverifiable':
            continue
        if k == 'water':
            best = max(p['water'] for p in photos)
            want = 'supported' if best >= T['water_support_frac'] else ('partial' if best >= T['water_min_frac'] else 'contradicted')
        elif k == 'pool':
            want = 'supported' if max(p['water'] for p in photos) >= T['pool_min_frac'] else 'contradicted'
        elif k == 'green':
            want = 'supported' if max(p['green'] for p in photos) >= T['green_min_frac'] else 'contradicted'
        elif k == 'bright':
            lum = sorted(p['luma'] for p in photos)
            med = lum[len(lum)//2] if len(lum) % 2 else (lum[len(lum)//2-1]+lum[len(lum)//2])/2
            want = 'supported' if med >= T['bright_luma'] else 'contradicted'
        else:
            continue
        if want != v:
            bad += 1
            print('MISMATCH %s %s: published %s, recomputed %s' % (L['ref'], c['claim'], v, want))
print('%d listings, %d claims checked, %d mismatches' % (len(R['listings']), sum(len(l['claims']) for l in R['listings']), bad))
sys.exit(1 if bad else 0)

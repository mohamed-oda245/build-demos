# Check a listing's photos against its own words

A small tool a brokerage can point at its own listings. It reads the claims in a listing's
text, measures every photograph, and reports which claims the pictures do not support - with
the number behind each verdict, and an explicit list of the claims a photo cannot settle.

Open `index.html`. Flat: no build step, no server, no network.

## What is published, and what is not

Published: the method, the thresholds, the page, and the per-frame measurements behind every
verdict (`data/results-public.json`).

Not published: the photographs, the listing titles, the brokerages and the source links. The
worked example on the page is anonymised - "a 2-bedroom Dubai apartment" - and its
photographs are not shown. A brokerage's listing stays theirs.

## What the worked example found

Eight photographs, two claims a photo can settle, **one contradicted**: a listing advertising a
pool view whose eight frames top out at 0.4% water. Across the five listings measured for this
build, 1 of 7 checkable claims was contradicted and 6 were supported.

## How it is computed

Each photo is resized to 320×240 and converted to HSV. Per frame:

- **water**: hue 180–260°, saturation ≥ 0.25, value ≥ 0.18
- **green**: hue 70–170°, saturation ≥ 0.25, value ≥ 0.18
- **luminance**: mean of 0.2126R + 0.7152G + 0.0722B

A view claim is **contradicted** when no frame reaches 3% water (1% for a pool), **partial**
between 3% and 8%, **supported** at 8% or more. Garden claims need 5% green; "bright" needs a
median frame luminance of 120. Thresholds are the `THRESHOLDS` dict in `analyze.py`.

## Reproduce or dispute it

    python3 verify.py

recomputes every published verdict from the published per-frame numbers under the stated
thresholds and exits non-zero on any mismatch. Right now: 5 listings, 21 claims checked,
0 mismatches.

`analyze.py` is the full pipeline that produced those numbers from the photographs. It is
included for transparency; it needs the images, which are not published.

## What it does not check

Bedroom and bathroom counts, "fully furnished", "walk-in wardrobe", "vacant on transfer" and
"high floor" need object detection, so they are marked **cannot verify** and excluded from the
count. Colour is a proxy for content, and a wrong one sometimes: a blue sofa reads as water, a
grey sea under cloud does not. That is why the per-frame numbers ship beside every verdict.

## Licence

Code: MIT. Text and page: the user's.

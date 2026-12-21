# Rosevault · The loose petal

At [Rosevault](http://127.0.0.1:5081/?world=yerevan), choose **Call train → Four → Four**. The sorting arm catches a flower from the porters’ key. Find the loose fourth petal just below the arm. The player must pick its colour.

[Touch at 2×](sorter-320-2.jpg) · [Touch at 1×](sorter-320-1.jpg) · [Desktop at 2×](sorter-1120-2.jpg) · [Wrong answer at 1×](sorter-320-Blue.jpg)

## What the courier sees

The loose piece looks brown next to the orange lights on the jaws. With default WebGL at 1×, only nine pixels in the loose petal met our warm colour threshold on a 320-pixel screen. With smoothing enabled this fell to three. Selecting **Blue → Look** returned to precisely the same 1× view. Selecting **Orange** advanced to the ticket punch. Both routes returned to the start in Chrome with emulated touch at 320 × 568 and keyboard at 1120 × 790.

Using the existing amber lamp material on the detached petal raised the 1× warm count to 17 with standard WebGL and 21 with smoothing. These two pairs show the smaller smoothed view.

| Detail | 1× | 2× |
| --- | --- | --- |
| Current sorter | [View](installed-1.webp) | [View](installed-2.webp) |
| Private colour trial | [View](amber-1.webp) | [View](amber-2.webp) |

## Reading the pictures

The [driver](../../../../qa/raincurl_rose.py) used the two actual **Sorter jaw** camera positions and drawing buffer dimensions recorded in the public tour. It rendered each twice at the same time in WebGL and again on the Canvas fallback. The public tours started with smoothing unchecked. A third pass enabled smoothing on the narrow WebGL view. The public page stayed unchanged. In separate browser pages it suppressed only the loose petal, then tried the sorter’s amber lamp finish on that petal. The shaft, jaws, three other petals and the rest of the world kept their original materials.

[Measurements](results.json) compare each view with its matching view without the detached petal. The [pixel records](pixels.json.gz) give each affected coordinate followed by RGB with and without the petal. A grayscale change of at least 32 counts as strong. A warm pixel here has red at least 32 above green and green at least 16 above blue. For the bright subset, red must also reach 160. These are diagnostic thresholds. They do not measure how many players would choose correctly. Browser emulation leaves physical phones untested.

| Drawing buffer | Zoom | Warm pixels | Bright warm pixels | Strong grayscale pixels |
| --- | --- | --- | --- | --- |
| 288 × 137 WebGL | 1× | 9 → 17 | 0 → 9 | 17 → 17 |
| 288 × 137 WebGL | 2× | 48 → 57 | 0 → 48 | 57 → 57 |
| 288 × 137 smoothed | 1× | 3 → 21 | 0 → 11 | 17 → 21 |
| 288 × 137 smoothed | 2× | 41 → 61 | 0 → 52 | 56 → 64 |
| 288 × 137 Canvas | 1× | 15 → 15 | 0 → 15 | 15 → 15 |
| 288 × 137 Canvas | 2× | 48 → 59 | 0 → 53 | 53 → 60 |
| 1044 × 552 WebGL | 1× | 199 → 232 | 0 → 199 | 232 → 232 |
| 1044 × 552 WebGL | 2× | 825 → 891 | 0 → 825 | 891 → 891 |
| 1044 × 552 Canvas | 1× | 173 → 242 | 0 → 189 | 225 → 243 |
| 1044 × 552 Canvas | 2× | 781 → 952 | 0 → 833 | 898 → 961 |

All ten petal bounding boxes stayed fixed. Nine trial views contained at least one exact match for the nearby amber light (`#ff7336`). In the smoothed 1× view, the closest pixel’s largest channel difference fell from 132 to 61. On the installed petal that difference was 98 in the other nine views.

## Suggested follow-up

**ROSE-PETAL** · Try `flLamp` on the loose petal alone in `fourfold.js`. Retain the hollow centre, the three attached petals, the blue teeth and the shape of both sides. Check both zooms after **Blue → Look**, the matching radio key and the ticket punch. Before release, check the effects of changing the material on player silhouettes and rendering cost. This browser-only experiment left game files untouched.

## Repeat

Verify the archive with Python 3.10 or later, Pillow and `python -B game/qa/raincurl_rose.py verify`. With Playwright and Chrome, use `python -B game/qa/raincurl_rose.py capture --url http://127.0.0.1:5081` against Raincurl. Only `seal` copies a fresh recording from `.local-check/raincurl-rose` to this folder.

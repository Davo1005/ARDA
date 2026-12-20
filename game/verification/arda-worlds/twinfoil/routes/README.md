# Opal Viaduct · Looking past the two bars

[Comparison](comparison.json) · [Sealwake room](before-live.json) · [Twinfoil room](after-live.json)

**At tick 43 C8 and A8 can hit each other. At tick 44 post 30 blocks the shot in both directions, even though parts of both players remain visible.** This held in both publications, for both destinations and all four standing and crouching combinations.

## What the players see

Each sequence counts pixels that change colour when the indicated rival is removed at ticks 42, 43 and 44. Both players stand. C8 heads to mark A and A8 to mark B. The last two columns give minima over 128 intended hits and 24 intercepted shots with equipment visible, in each renderer.

| Graphics | C8 sees A8 | A8 sees C8 | Intended recipient | Bystander |
|---|---|---|---:|---:|
| WebGL 800 × 450 | 37, 36, 22 | 42, 32, 32 | 23 | 9 |
| WebGL 360 × 204 | 7, 7, 7 | 8, 8, 8 | 4 | 1 |
| Smoothed WebGL 360 × 204 | 30, 31, 31 | 32, 32, 32 | 19 | 4 |
| Canvas 640 × 360 | 26, 14, 14 | 23, 23, 23 | 8 | 5 |

All **2,656 paired geometric masks** matched. Each graphics mode covers 264 native poses and 56 additional C8/A8 views with 20 Hz client presentation. We repeated those with the carried item hidden and measured the actual bystander separately in 24 more views. The three passes use fixed camera poses and time, with all other actors present. The camera faces the intended rival and the rival keeps the movement pose.

Only the smoothed narrow mode changed colour measurements. The equipped, item-hidden and bystander passes changed 64, 68 and 2 records respectively. At tick 43 A8 sees 24 distinguishable pixels of crouching C8, up from 23. At tick 49 C8 sees 8 of standing A8, up from 7. Each gain occurs on both assignments with and without the carried item. No count fell. **The weakest intercept still has just one pixel** when crouched A3 aims at crouched C8 at tick 112 and hits standing C3. These desktop Chrome samples cannot establish recognition on a physical phone.

## Movement and damage

The [native room test](../../../../qa/twinfoil_routes.cs) replayed nine pairings on both assignments, moving two racers at 60 Hz in a fresh 16-seat room for each sample. Fourteen players stayed at spawn. The server accepted **912 shots per release** with 416 intended hits, 24 interceptions and 472 misses. Sight and pulse reach matched the movement windows. At ticks 8 and 9 C8 aims at A8 and hits A1. A3 hits C3 at tick 112. These results match all 84 overlapping standing shots in the [Kitewire controls](../../kitewire/native/after-opal-recipients.json).

The 32 walks match [Kitewire](../../kitewire/native/after-opal-tracks.json.gz) for all 31,640 shared positions and headings through arrival. The two fresh OpalArrivals runs also matched [Splice](../../splice/after-opal.json) on the full paths, 128 opening assignments, crossings, returns and patrols. Each team reached the deck first 64 times.

## Straight from Explore into 8v8

In each publication we followed *Fly signal → Teal → Gold → Vane → Fly → Right → Star*. With both flags raised, the scene callback returned 299 faces. We closed Explore and joined Gun Game in that same tab with 15 bots. The [observer](../../../../qa/twinfoil_routes_live.py) counted precisely the 108 permanent survey light faces per active frame and no kite or tug signal. Sealwake recorded 295 full frames over 5.292 s and Twinfoil 294 over 5.201 s. These are independent matches with keyboard movement on isolated servers and temporary accounts.

## Verify

From the repository root with Python, Playwright and Pillow, run `python -B game/qa/twinfoil_routes.py verify`. The verifier rebuilds the second set of mask readings from the baseline and changed records, checks both digests and compares the native witnesses with the historical archives.

For fresh captures with Chrome and .NET 10, run the [driver](../../../../qa/twinfoil_routes.py) with `before`, `after`, then `compare`. Defaults use Sealwake on 5081 and Twinfoil on 7254. The live matches use private ports 7280 and 7281. Override with `--publication`, `--url` or `--port`. Use `--arrivals` with the sealed directory of a matching OpalArrivals run to reuse those movement records.

[Before shots](before-native.json.gz) · [After shots](after-native.json.gz) · [Equipped](before-masks.json.gz) · [Changes](after-masks.json.gz) · [Item hidden](before-bare.json.gz) · [Changes](after-bare.json.gz) · [Bystanders](before-intercept.json.gz) · [Changes](after-intercept.json.gz)

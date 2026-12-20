# Salt Archive · When A2 changes direction

[Results and remaining case](comparison.json) · [2,533 ms comparison](focus.json) · [Plot data](plot.json.gz) · [Recorded decisions](decisions.json.gz) · [Timings](timing.json.gz) · [Runner](../../../../qa/sealwake_salt.py) · [Forecast](../../../../qa/sealwake_salt.cs)

**Using both current commands with a 1.20 m trigger removed all 34 closer passes** in the 2,400–2,600 ms sweep in both planning orders. It also gave up 85 earlier arrivals per order. This remains a private experiment. Inherited close passes persist, including an approach to just 121 mm with A6.

## Two independent changes

A1 resumes the shelf order at 2,800 ms. The [Tuglight pilot](../../tuglight/salt/README.md) can issue one sideways input when it detects a wall risk and the ally has known reservations with no shared route cell. Each candidate projects both players’ current inputs for 100 ms. Every rule rejects an input that would bring them within one player diameter of 90 cm. If the smallest gap is at 100 ms, the rule also rejects it below the chosen trigger.

The first factor is when the prediction reads the ally’s input. It can use the command available while A1 steers, or wait until both actors have steered in that same update. Both predictions finish before either actor moves. The second factor is widening the terminal trigger from 1.10 to 1.20 m. The additional 10 cm equals one 60 Hz update at the 6 m/s walking limit for one player. Neither rule changes planning order, inserts an update or sees a future command.

| Timing and trigger | A1 first, earlier arrivals | A1 first, closer passes | A2 first, earlier arrivals | A2 first, closer passes |
| --- | ---: | ---: | ---: | ---: |
| Available, 1.10 m | 420 | 34 | 420 | 34 |
| Both current, 1.10 m | 420 | 34 | 420 | 34 |
| Available, 1.20 m | 420 | 34 | 335 | 0 |
| Both current, 1.20 m | 335 | 0 | 335 | 0 |

Each column covers 1,005 visits. A closer pass is a minimum below 90 cm that is also smaller than the published route’s minimum in that schedule. When A2 steers first, its new command is already available. In the opposite order, changing only one factor leaves the full set of 34 closer passes.

## The 2,533 ms departure

A2 sets off for (16, 5). The restored order is followed by updates of 100, 1, 100 and 1 ms. A1 first sees A2 aiming west. Its 100 ms forecast gives **1.256041 m** of clearance. A2 changes direction on this very update. The fresh forecast gives **1.136575 m**. With a 1.10 m trigger both estimates allow the lateral input. A 1.20 m trigger distinguishes them.

| Measured result | Lateral input accepted | Lateral input withheld |
| --- | ---: | ---: |
| Time below 90 cm since spawn | 2,983.509–3,150.050 ms | 3,064.542–3,273.179 ms |
| Duration | 166.541 ms | 208.636 ms |
| Minimum gap | 669.04 mm | 748.59 mm |
| Arrival | 9,768.667 ms | 10,802.000 ms |
| A1 wall contacts | 1 | 2 |

The [native motion records](../../tuglight/salt/residual.json) show the different initial commands and the same physical input after both players steer. The later predictions in this trial use the updated command directly. The measured branch is selected by an independent replay of every rule.

With a 2,534 ms departure the current forecast rises to 1.256374 m. Both triggers now allow the input. On that same four-update burst the measured minimum improves from 770.12 to 802.73 mm. Rescoring the recorded current-input minima at 1.15 and 1.25 m gives the same decisions as 1.20 m across this sweep. At 1.30 m no lateral input survives. Only the 1.10 and 1.20 m thresholds were run natively.

## Costs and remaining exposure

The combined rule withholds the input in all 85 visits with departures from 2,517 through 2,533 ms, giving up the gains in the other 51 visits along with the 34 closer passes. Compared with the original 1.10 m pilot, that costs 89.533 seconds of aggregate arrival gains and adds 6.872 seconds of aggregate exposure per order. Compared with the published route, it still saves 335 wall contacts and reaches the shelf earlier 335 times.

| Combined rule | Earlier arrivals | A1 contacts, published → trial | Visits below 90 cm | Shortest gap | Total exposure, published → trial |
| --- | ---: | ---: | ---: | ---: | ---: |
| 725 controls, A1 first | 405 | 1,440 → 1,035 | 143 → 88 | 121.09 mm | 39.930 → 19.416 s |
| 725 controls, ally first | 425 | 1,445 → 1,020 | 148 → 88 | 121.09 mm | 41.675 → 20.218 s |
| 2,100–2,300 ms, either order | 0 | 2,010 → 2,010 | 1,005 → 1,005 | 702.04 mm | 169.905–169.906 s, unchanged |
| 2,400–2,600 ms, either order | 335 | 2,010 → 1,675 | 1,005 → 922 | 703.83 mm | 213.730 → 172.809 s |

No tested rule introduces a new near visit, prolongs an encounter or delays arrival against the published route. Some players still pass closer above the threshold in the 725 controls, in 78 visits with A1 first and 85 with the ally first. Each control set includes 25 simultaneous departures. Fifteen receive an input with the ally first and none with A1 first. Each fine sweep includes 15 repeated controls. Compare suites separately.

**Next case.** At 60 Hz, A6 departs at 2,700 ms towards (20, −6). At restoration, A6 has 77 reserved cells and shares cell 44765 with A1. The retry at step 230 shares 45953. None of these rules gets a proposal. In both orders the players come within 90 cm between 7,079.916 and 7,301.164 ms. The minimum is 121.09 mm at 7,184.498 ms, 1.164 ms into update 432. Compare actual occupancy near the shared route and the later pass before testing any new input.

## Measurement

The timing process used one logical processor with tiered compilation disabled. It warmed the predictor, rotated the rule order across schedules and measured four calls per proposal per rule on the regular clocks. The first forecast is independent of the later uneven updates. The 15,680 measured predictions each allocate 100 KiB for private movement copies at the median.

| Rule | Median | p95 |
| --- | ---: | ---: |
| Available, 1.10 m | 341.8 µs | 433.0 µs |
| Both current, 1.10 m | 341.9 µs | 426.5 µs |
| Available, 1.20 m | 342.0 µs | 445.8 µs |
| Both current, 1.20 m | 342.4 µs | 461.1 µs |

The clock measures the forecast itself. It excludes planning, waiting for the second actor, rendering and full-room scheduling. Small differences on one host do not establish a game performance change.

Both orders replayed all 2,735 schedules against the Tuglight publication. Before reusing the [earlier measurements](../../tuglight/salt/orders.json.gz) the driver compared every baseline and earlier decision, including native movement intervals. Each of the four new runs must reproduce the chosen branch’s position, velocity, yaw, contact sequence and route cursor for both actors at every update. The full visit also matches by digest. The archive stores these comparisons and the fresh predictions.

The [native measurement method](../../latchmark/salt/README.md#estimating-time-between-updates) samples intervals at most 0.0625 ms apart and refines detected crossings. A brief crossing between samples could be missed. These scripted runs use one moving teammate, no combat and per-update planning eligibility. The results do not establish behavior with several allies or commands arriving over a network.

## Repeat

The plot and focus files use meters and milliseconds. `available`, `updated`, `wider` and `combined` follow the table order. Forecast offsets are relative to restoration. Measured `atMs` and `spans` count time from spawn. Yaw is in radians. Python 3.10+ verifies the archive offline. Replaying the publication requires the matching checkout and .NET 10 SDK.

```powershell
$script = 'game/qa/sealwake_salt.py'
$work = '.local-check/sealwake-salt-repeat'
python -B -X utf8 $script verify
python -B -X utf8 $script capture .local-check/tuglight-live $work
python -B -X utf8 $script timing .local-check/tuglight-live $work
python -B -X utf8 $script seal $work --out "$work/review"
python -B -X utf8 $script verify --out "$work/review"
```

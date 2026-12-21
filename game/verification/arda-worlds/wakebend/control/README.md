# Breakwater · A6 and the open apron

**Wakebend keeps the Claylight route.** The [release comparison](release.json) reproduces all 384 races across Rosevault, Breakwater and Rime Ferry. Every seat’s first entry, contact, five-second deck occupancy and projected overlap counts agree. Every one of the 249,920 timed room shots also has the same outcome.

The [private diagonal](trial.json) was rejected. It connected (−10.8, 10) and (−8.4, 7.6) across the apron when both points were already on the planned path. The faster crossing changed who arrived first and who could be hit later.

## The cost of a shorter crossing

| Breakwater measurement | Claylight and Wakebend | Private diagonal |
|---|---:|---:|
| A6 time between 4 and 8 m, ticks | 126 | 74 |
| A6 first rise, marks A / B | 639 / 647 | 543 / 551 |
| A6 deck entry, marks A / B | 711 / 720 | 615 / 624 |
| First entries, Cyan / Amber / tied | 63 / 63 / 2 | 61 / 65 / 2 |
| Both on deck, intervals out of 38,400 | 20,018 | 20,850 |
| Projected overlap intervals | 959 | 1,009 |

A6 reached the deck 96 ticks (1.6 seconds) earlier on both marks and overtook C6. Only the 16 Breakwater A6 races changed. First contact came 130 ticks earlier against C7 and 75 ticks later against C8. All three sectors use [grounded presence](../../claylight/control/README.md) as a measurement. They award no deck points.

## Position and time

The [room probe](../../../../qa/wakebend_control.cs) records native positions for A6 and each Cyan seat, using standing movement and opposite deck marks. A fresh room of 16 Fitters places A6 on its recorded path. The Cyan opponent either remains at its start or follows its own path. Other seats stay parked. Ground height and occupancy are checked on placement. Each direction uses centre aim and offsets of ±54 and ±449.99 mm, with yaw adjusted by the arctangent of offset over horizontal distance. The checker records the seat losing health or armour, restores health and ammunition, and verifies that nobody moved during the shots.

Each replay covers 781 ticks from zero through 13 seconds, two marks, two movement conditions, eight opposing seats, two firing directions and five headings. These independent samples test recipient selection. Sustained fire and human matches remain untested.

**At identical coordinates**, both engines agreed on every recipient on both recorded paths. Each comparison therefore covered 499,840 cases. For these samples, changing only the engine left the outcome unchanged.

**At the same elapsed tick**, the private crossing put A6 in different places. The table counts misses becoming hits, hits becoming misses, and hits going to another opponent. The centre rows are subsets of the five-heading rows.

| Private comparison | Samples | New hits | Lost hits | Transfers |
|---|---:|---:|---:|---:|
| Centre | 49,984 | 3,208 | 540 | 476 |
| Centre without projected overlaps | 47,004 | 2,828 | 540 | 414 |
| All headings | 249,920 | 16,491 | 2,460 | 2,305 |
| All headings without projected overlaps | 235,020 | 14,634 | 2,429 | 1,966 |

The overlap filter excludes a case if a mover comes within two player radii of anyone else on either build in the horizontal plane. The simulations do not model players blocking each other. Of the 2,305 transfers, 455 went to parked C1, 143 to parked A1 and 1,707 from A1 to the intended target. Parked A3 and A8 never took damage in these fixtures. This does not address other lines of fire at spawn.

**Aligning A6 by arrival time** explains much of the difference. Comparing private tick *t* with Claylight tick *t* + 96, A6 stays within 1 mm of its prior route from tick 182 through the common window. All 109,600 parked-opponent samples match under this shift. With both opponents moving, 8,908 samples still differ because shifting time moves the Cyan runner too.

## Read and reproduce

The [checker](../../../../qa/wakebend_control.py) saves changes per race as the Cyan mark, Cyan seat, Amber seat and two observations. Each observation lists first contact, joint deck ticks, projected overlap ticks and overlap ticks with both on deck. Arrival changes are listed separately. The room results use the Amber mark first. Incoming shots aim at A6. Outgoing shots aim at Cyan. The stage counts use the original and trial A6 clocks separately.

Run from the checkout root with Python 3.10+ and .NET 10. The first command checks saved totals. The second gives a fast movement report. The last runs both published folders, then rebuilds the rejected diagonal using a [disposable copy](../../../../qa/wakebend_control_trial.py) of the server sources. Use a fresh scratch folder for full traces. No server is started.

```powershell
python -I -B game/qa/wakebend_control.py verify
python -I -B game/qa/wakebend_control.py quick .local-check/wakebend-live
python -I -B game/qa/wakebend_control.py compare .local-check/claylight-live .local-check/wakebend-live --diagonal --scratch .local-check/wakebend-repeat
```

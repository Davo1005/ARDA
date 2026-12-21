# Stride · movement regression

[Movement results](movement.json) compare the published Foldsignal and Stride servers. The [test course](../../../../qa/StrideMovement/Program.cs) uses the real Player controller. We supplied nine fixed intervals from 10 to 240 Hz and one repeating sequence of 13, 43, 7, 84, 35 and 18 ms. These are simulation inputs. The test does not measure client frame rate or network latency.

## What players feel

A runner reaches 6 m/s before takeoff. Releasing the key now preserves forward motion. Reversing still steers, with a slower change of direction in the air. A weapon swap changes the speed multiplier on landing. All ten schedules reached the same Stride measurements within 0.0000001 m.

| Input and observation | Foldsignal | Stride |
| --- | ---: | ---: |
| Release on takeoff, travel by 200 ms | 0.300 m | 1.152 m |
| Reverse on takeoff, forward travel by 400 ms | 0 m | 1.680 m |
| Switch to knife at 125 ms, travel by touchdown | 3.405 m | 3.000 m |
| Switch from knife at 125 ms, travel by touchdown | 3.135 m | 3.540 m |
| Walk off a 1.10 m platform, height at 700 ms | 0.560–0.850 m | 0.856 m |

In the 100 ms schedule, the earlier build recorded an extra landing on a 0.275 m hurdle. Stride cleared it and landed once at every rate. A 0.41 m barrier still stopped the same jump. We also checked a 0.18 m step down, wall sliding, repeat wall contact, forced displacement, crouch priority, turning in midair and respawn. All 21 weapon slots retained the same ground sprint and diagonal speed limits.

## World checks

Each build completed 3,840 standing jumps at the 384 published starts. For ramp coverage the harness positioned one runner at each end of the crossing and used the actual map for every movement step. The 1,920 traversals combined walking, crouching, sprinting and knife sprinting across 24 sectors and all ten schedules.

All 31 live rooms passed in each release. The 2,368 fixed bot visits, 384 pursuits, 150 cover positions and 3,072 opening races matched. Six existing pursuit contacts remained. The movement replay retained 596,772 clear samples out of 2,211,840. The route tests also matched 196,788 frames along 286 directed paths and 98 saved states across 22 guided walks.

## Repeat

Use .NET 10 SDK, Node 22+ and Python with the repository QA dependencies, including Playwright. From the repository root, point the [runner](../../../../qa/stride_movement.py) at both publications and a new scratch directory. The full comparison writes `verified/movement.json`. Use `--suite players` to run only the native course and `--suite verify` to evaluate all saved checks.

```powershell
python -B game/qa/stride_movement.py .local-check/foldsignal-r3 .local-check/stride-r1 .local-check/stride-repeat
```

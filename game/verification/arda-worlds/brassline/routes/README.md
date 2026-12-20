# Rosevault · the platform line

At the station, bear slightly left from (−2, 12) toward (−2.44, 13.20). Stay straight past the cabinet until z 15 and ease back to (−2, 17). The original line x −2 leaves 25 mm of foot clearance. The marked line at x −2.44 leaves 465 mm. The cabinet still stops anyone who cuts the corner.

## Claywing and Brassline

In Chrome the test opened Station walk at its normal origin and immediately hid the guide. Each run turned with view drags and used W on desktop or the forward button on an emulated 320 × 568 portrait touchscreen. On the return the camera turned around and faced its direction of travel. The crouch passes used C or the touch pace menu. Playwright advanced a fixed browser clock in 16 ms frames. The observer logged the published camera's output without adjusting its pose. This exercises the input path and collision at controlled timing. It cannot measure device latency or how readily people notice the paint.

| Check per build | Result |
| --- | --- |
| Four unguided round trips | Both desktop and portrait cleared the cabinet standing and crouched. All turns came within 37 mm and every return within 4 mm. |
| Explore lateral margin | At least 454.93 mm outbound and 465.01 mm returning while the feet overlapped the expanded depth of the cabinet. |
| Native player inputs | Both teams and stances, 2,524 steps at 60 Hz, minimum distance 444.87 mm to the expanded rectangle including diagonal approaches. |
| Assigned bot goals on this bend | All 16 seats completed 128 legs with one plan per leg and zero contacts. |
| Parallel lines | Both directions and stances at 30 and 60 Hz, 7,448 clear of 7,456 probes. The eight deliberate stops all occurred 466 mm east of the mark. |

The painted centre rose reaches x −2.20 on the cabinet side, leaving 225 mm of clearance at its eastern edge. The two larger end roses reach x −2.10. Even that heading leaves a 125 mm margin through the narrow section. These dimensions come from the generated floor mesh. Marking this route leaves the original collision boundaries unchanged.

The parallel test moves four metres along each fixed x. Every millimetre from −465 to +465 passed. The exact east tangent x −1.975 is a boundary case. One millimetre farther east, the player's 450 mm radius reaches block 92 at z 13.225 or 14.775. The separate 48 tests centred on the original line still gave 32 passes and 16 deliberate stops.

The [Claywing station and jar tests](../../claywing/routes/README.md) also ran on each publication. All 28,995 player steps, 800 bot legs, 21 inspection points per team and stance, both gates, 112 reciprocal cover lines, 41,760 width probes and 92 deliberate passage attempts matched. Six browser configurations reproduced all 192 [clockwork bird](../../pinion/routes/README.md) visits and verified six postcard downloads in each build.

## Repeat

Use Python with Playwright, Chrome, Node and .NET 10 from the repository root. Serve the two builds separately. The final command checks the stored evidence offline.

```sh
python -B game/qa/brassline_routes.py before .local-check/claywing-live http://127.0.0.1:7101
python -B game/qa/brassline_routes.py after .local-check/brassline-live http://127.0.0.1:7155
python -B game/qa/brassline_routes.py seal .local-check/brassline-nav/proof
python -B game/qa/brassline_routes.py verify game/verification/arda-worlds/brassline/routes
```

`manual.json.gz` contains the paired browser traces in `before` and `after`. Frames contain x, y, z, yaw, crouching, sprinting and elapsed seconds, with zero-based waypoint indices in `stops`. The same file keeps the millimetre intervals and the matched native bend trace. `bird.json.gz` holds the browser visits. The verifier restores publication stamps on the saved movement records and the earlier Claywing station and camera data, then checks both builds against their recorded digests.

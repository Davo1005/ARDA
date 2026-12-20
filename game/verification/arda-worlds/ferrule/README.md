# Ferrule · see the edge of cover

[Open the local comparison](index.html) in a browser. Start at the front wheel and switch from 108 to 162 mm. The camera stays put and the shooter turns slightly. The amber ring marks the calculated point of contact with cover. Green marks the near edge of the opponent’s hit volume. Switch to the bench to see the result reversed. Drag the divider to see what changed. The new metalwork leaves the two teams’ positions and shot outcomes intact.

To see the additions in the [local game](http://127.0.0.1:5081/?world=montreal), select **Skip trailer → Explore world → Bicycle walk**. At the third stop face the narrow end of the bicycle stand. Follow the three slotted rails around the front wheel. Turn to the bench across the aisle. The tray has a new end plate and three gauges sit in a folded socket on the opposite corner.

## Tested limits

- [All 21,800 workshop directions](checks/README.md) now have visible backing on the 8,808 lines that crossed the furniture. This closes 777 gaps at the stand and 224 at the bench. All 12,892 direct hits remained free of equipment geometry. The other 100 shots missed at exact tangency, without intersecting either fixture. This finite set cannot rule out a gap at every other viewing angle.
- [The 439 occupied oblique views](checks/angle-views.json) kept the target visible, including the test with gear hidden. Some shoulder outlines narrowed. The 200 centre controls also passed. [Both teams](checks/regression.json) retained the 24 worlds’ starts, cover, bot visits, races, 22 walks, initial silence and saved sound choices.
- [Movement checks](routes/README.md) kept the usable strip for the player’s centre at 1.51 m. The two studio return trips measured 54.74 and 55.61 m. The [two local runs](live.json) completed the four stops, restored progress and restarted. The touch runs used Chrome emulation. No physical handset was measured.
- [84 image pairs](views/README.md) cover 14 poses with and without opponents. The [viewer test](viewer.json) checked all 168 images at desktop and narrow touch widths.
- [The publication](release.json) changes two browser files against Spokeguard `ed95fa5f`. Only the Frostwheel revision changed. [The sector atlas](atlas.json) retains its original photographs. The [east deck steering experiment](routes/east/README.md) runs separately from this build. It clears the two stalled starts but spends more time checking the same corridor at each update.

## Draw cost

The [paired replay](timing.json) measured 1,728 frames per release at 800 × 450. Six empty views use the three detail tiers with a standing 1× camera and a crouched 2× camera. Each paired block alternates which release goes first. Times include a synchronous single-pixel read. Each group contains 864 frames per release.

| Group | Spokeguard median / p95 | Ferrule median / p95 | Median paired change |
| --- | ---: | ---: | ---: |
| Rack and rear approach | 5.9 / 10.1 ms | 6.1 / 10.1 ms | +0.1 ms |
| Tool case and bench end | 4.5 / 7.5 ms | 4.7 / 7.7 ms | +0.1 ms |
| All views | 5.1 / 9.5 ms | 5.3 / 9.7 ms | +0.1 ms |

This comparison is local to this camera set, graphics driver and machine load. Keep the paired changes separate from the difference of the medians.

[Reproduction notes](../../../../context/TECHNICAL.md#ferrule-checks) · [Resonance route survey](resonance/README.md) · [Next work](../../../../tasks/engineering/city-exploration.md#next-in-line)

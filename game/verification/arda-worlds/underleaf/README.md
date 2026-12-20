# Underleaf · Rain Gardens

[Open the offline viewer](index.html) · [Watch the shutters open](film/underleaf.webp) · [Save the postcard](story/motion/webgl-1120-motion-ninth.png) · [Play locally](http://127.0.0.1:5081/?world=rain-gardens)

The AI counts eight lamps above the nursery. The growers keep a ninth bed under the cloth. The butterfly shows the player how to open it.

| Seed pocket before | The growers’ lock | After the butterfly lands |
| --- | --- | --- |
| ![Blue seed pocket](film/before-pocket.webp) | ![Three tags above five brass keys](film/lock0.webp) | ![Pink and blue flowers under eight lights](film/bed.webp) |

## Open the bed

1. Choose **Skip trailer → Explore world → Divert rain → Cross → Right → Water → Pink**.
2. Touch three different flowers or use keys 1–5. Try **3 → 1 → 5**. The game remembers the order you choose. The offline viewer uses this one example.
3. Open **Tray → Lift cloth → Bed 9**. Read the three tags from left to right and repeat the butterfly's route on the brass keys. A wrong key clears the attempt. **Reset** keeps the tags. **Flowers** lets you choose a new route. If the cloth is open before three visits, use **Flowers** to finish the flight.
4. The shutters swing apart, three pink flowers open in order and two blue flowers follow. The butterfly lands on the final pink flower. Save **Ninth bed**, select **Replay** or use **Return to start** to restore the original camera and zoom. Reduced motion shows the final state immediately.

The [previous rack](film/before-rack.webp) and [current rack](film/after-rack.webp) match, as do both views of the [open pocket](film/after-pocket.webp). The hidden scene appears only during this branch in Explore. [Capture results](film/film.json) cover 60 possible orders at four states each and 116 distinct frames of the example opening. The [six playthroughs](story/tour.json) cover WebGL, Canvas, keyboard, emulated touch, both zoom levels, replay and recovery. All three downloaded postcards match their source frames. [Five runs](pump/pump.json) revisit the original 18 choices.

## At the corner

![The first possible hit, first changed colour, first visible body and first strong patch from each side](sight/detail.webp)

In the viewer, select **Անկյան փորձը → A7 → C6**, keep 20 Hz smoothing and compare ticks 11, 14, 15 and 17. At 360 × 204 the server accepts the shot at 11. Only a boot shadow changes the image at 14. The first body pixels appear at 15, followed by a 2 × 2 patch with stronger contrast at 17. From the crouched C6 side, the mirrored shot first lands at 13. The two lines pass different points on the cover.

The same gap exists in Drawell. The [room tests](rooms/README.md) keep 16 players and compare 12,456 shots per build. The [image comparison](sight/README.md) separates body, weapon, shadow and contrast over 184 paired poses at two sizes. At each size 12 samples allow damage with no body pixels visible. The first-person weapon did not affect those counts. These tests cannot say when a player recognises the opponent.

## Release checks

* [Both teams, bots, audio and retained routes](checks/README.md) cover 24 worlds, 22 walks and a 16-player replay. In ordinary inspection the 95th percentile went from 7.7 to 8.0 ms. In the replay it went from 1.65 to 1.15 ms. The 16 sampled images and 143 actor sets match.
* [The optional animation](film/cost.json) took 8.8 ms at the median and 12.7 ms at the 95th percentile over 348 draws on desktop Chrome at 800 × 450, High, 2×. This includes WebGL completion and a one-pixel readback. No physical phone or display latency was measured.
* [Package and served files](release.json) · [Live postcard checks](live.json) · [Offline viewer checks](viewer.json) · [World atlas](atlas.json) · [Repeat the checks](../../../../context/TECHNICAL.md#underleaf-checks)

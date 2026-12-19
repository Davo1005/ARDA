# Watchglass · Breakwater

[Compare the five stops](index.html) or [replay the first second](step.html#sight). Both pages work offline. In the game open **Breakwater → Skip trailer → Explore world → Follow the sand**. At each stop select the next name. **Return to start** restores your camera and zoom at any point. Choosing **1×** shows the surroundings and keeps that zoom for the next stop.

| Stop | Detail | Desktop | Touch |
|---|---|---|---|
| Water tug | The pump crew have one glass of sand between patrols. | [Brass timer](story/sand-1120-1.jpg) | [Timer](story/sand-320-1.jpg) |
| Transfer hose | A second glass hangs in the stern window. | [Stern](story/sand-1120-2.jpg) | [Stern](story/sand-320-2.jpg) |
| Life ring locker | The pilots have hidden a spare in the ring. | [Locker](story/sand-1120-3.jpg) | [Locker](story/sand-320-3.jpg) |
| Tug reserve | A clamp diverts the grains before they reach the lower bulb. | [Tap](story/sand-1120-4.jpg) | [Tap](story/sand-320-4.jpg) |
| Battery feed | The tap recurs beside the tank’s last orange bar. | [Tank](story/sand-1120-5.jpg) | [Tank](story/sand-320-5.jpg) |

The [new camera sequence](story/sand.json) opens at 2×. The final close-up aims at the tank to keep it in frame on narrow screens. The standard [machine detour](battery-feed.json) retains its wider angle. The [Quay walk](walk/walk.json) still runs from Torn net through North gangway to Tide staff. Keyboard and [emulated touch](walk/portrait/walk.json) both support resume, reload and replay. The [journal](journal/receipt.json) still has 20 walks.

## The cabinet on the first shot

* On tick 5, Amber 3 aims at Cyan 2. In the full room the shot hits Cyan 1. In the [smoothed view](photos/full-5f3ca9864d62cca7ee56.png) the cabinet completely hides Cyan 1. [Removing the visible cabinet](photos/full-2e5b952d9575b441334b.png) at the same camera recovers 199 natural-colour pixels. Removing the player instead sends the shot to Cyan 2. Both controls are confined to QA.
* Cyan 2 can hit Amber 3 on ticks 5–29 and 33–60, including frames in which teammate Cyan 1 hides the target. The game allows fire through teammates. The cabinet closes the line for three ticks. Cyan 3 and Amber 2 exchange direct hits on ticks 5–16.
* [Both mark assignments](after-breakwater-contact.json) reproduced the Watermark outcomes across 7,808 independent shots. In the 488 occupied attempts there were 154 intended hits, 106 interceptions and 228 misses. In 488 duels there were 260 intended hits and 228 misses. The [occupied start sweep](damage.json) found no new damage in 120,336 shots per edition. [12,078 paired observations](watchglass-sight.json) found identical player masks and colour differences. The inherited visibility issue remains open. [Camera index](photos.json) and [replay UI tests](step-checks.json).

## Movement and rendering

* [Both approaches](comparison.json) matched on 32 walks, 13,140 signed positions, four team and stance circuits and two 21-leg patrols. Each side took the deck first 63 times, with two ties. [Moving sightlines](sight.json) matched in 92,160 directional samples. The [24-map survey](first-arrivals.json) covered 3,072 distinct starts in 3,456 comparisons. [286 paths](paths.json) matched for 196,788 frames. All [20 guided walks](walks.json) matched over 68 stops and 8,338 frames on the two deployed layouts. [Sound checks](audio.json) cover quiet defaults and saved player choices.
* [Detailed artwork](art/watchglass.json) passed both renderers and all three tiers. The [six camera pairs at both zooms](watchglass-views.json) include the story and standard tank views. [20 static views](cost.json) held at 151 multi-draw calls, with 2.83% more vertices. The single-draw fallback rose from 182 to 187 calls and added 1.70% vertices. The [first](inspection-first.json), [second](inspection-second.json) and [third](inspection-third.json) paired trials each measured 288 frames per build. Median changes were +0.15, +0.10 and −0.10 ms. The [room replay](performance.json) checks the renderer modes on the same build. This desktop run and Chrome touch emulation leave physical handset costs unmeasured.

[Reproduction steps](../../../../context/TECHNICAL.md#watchglass-checks) · [Native measurements](../../../qa/BreakwaterArrivals/README.md) · [Previous release](../watermark/README.md)

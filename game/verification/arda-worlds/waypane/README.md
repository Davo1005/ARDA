# Waypane · 24 illustrated entrances and a clearer turn on the pier

Open the [Armenian gallery](index.html) from the checkout. It works offline. Select an entrance, a saved postcard or a view of a bot and move the divider. The 42 pairs include the same 24 sectors on Kilnrest and Waypane. [Viewer checks](viewer.json) cover widths of 320, 390, 760 and 1,280 pixels.

At Switchyard a crew is trying to get one last tram out before the press takes its rails. At Glaze Circuit they plant seedlings in a bowl the machines discarded. Each entrance has its own [drawing and message](../../../work/full-game/PrismYard.Server/wwwroot/sector-brief.js). The existing location title stays visible. A fine pointer and a viewport of at least 850 × 600 bring up the sign. Starting a story or expanding the view gives the space back to the scene.

## Starting elsewhere

From the repository root on a clean checkout with Python 3.10+ and the .NET 10 SDK, run the first two commands. Use the last command in a second terminal after the server starts. The first check also works offline with Python alone.

```powershell
python -I -B game/qa/waypane_smoke.py
python tools/run_local.py --port 5081
python -I -B game/qa/waypane_smoke.py --url http://127.0.0.1:5081
```

Open [Glaze Circuit](http://127.0.0.1:5081/?world=seoul) on desktop. Choose **Explore**, read the sign and check the movement keys below the image. Choose **Mend the bowl** and **Return to start**. Save a postcard. Change zoom and repeat. For setup on another machine, see the [handoff](../../../../context/START-HERE.md). Accounts and browser preferences stay local. Ambience and footsteps start silent on a fresh profile. Each saved choice works independently.

The [smoke test](../../../qa/waypane_smoke.py) verifies local source hashes, [release data](release.json), 144 [atlas images](atlas.json), the photo pairs and recorded results. With a URL it also checks health, 24 map revisions and the five changed client files. HTTP checks alone cannot identify the server executable. Restart the server from this checkout and reload the page. [Clean launch](portable.json) and [local replays](live.json) record the tested version and 27 visits with eight saved postcards each on keyboard and emulated touch.

## What changed in play

- [Movement guide](panels/README.md) · In 1,248 paired layouts the guide went from 686 clipped cases to zero. Scroll the journal independently. All 288 first story views and 192 compact touch views kept their previous dimensions.
- [Postcards](cards/README.md) · The desktop entrance gives up some image height for the text. Saving immediately on return captured the new frame at both scales in every sector.
- [Breakwater](delivery/README.md) · Both renderers now draw a targeting bot facing the latest received direction at once. All 50 acquisitions matched on each of three simulated schedules. The largest previous error was 121.525°. Only a Boolean accompanies the heading. Server aim and weapon timing stayed the same.
- [Both teams](checks/README.md) · All 384 starts, 150 cover positions, 2,368 fixed visits and 2,211,840 visibility rays matched. Six contacts in 384 pursuits remained unchanged. No geometry, route or map revision changed. A native loop took 2,444.02 ms before and 2,455.67 ms after. These single runs cannot establish a frame-rate difference.

## Still visible

A walking bot on the lighthouse approach turned 21.21° in one 60 Hz frame after a simulated 172 ms gap. The speed limit trial remains offline. On a 320 × 568 emulated screen, **Water tug** still has only 288 × 69 pixels for its picture. Test both issues on real hardware when available. Follow the [work queue](../../../../tasks/engineering/city-exploration.md#next-in-line).

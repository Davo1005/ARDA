# Foldsignal · release checks

[Results](regression.json) compare Echofoil with Foldsignal. The served arena layouts matched across all 24 sectors. Coil Market received the only visual revision. Its dispatch mesh gained 261 faces. All other mesh data, instance transforms and materials matched. The only changes to the atlas were the current front and crew plates.

## Courier bridge

At both entrances we advanced the first-person controller in 60 Hz walking steps. We placed an animated character on those recorded positions at 1.4, 3.5, 5.2, 7.0 and 9.2 m from the camera. We tested standing and crouched poses for both teams, two zooms and three detail levels. All 240 WebGL masks matched the earlier build with depth testing enabled and with depth cleared. The bridge already obscured part of 168 masks. No character disappeared. The smallest visible mask occupied 577 pixels at 480 × 270. The groups in `coil.depth` list full-detail pixel counts in distance order, standing then crouched at each mark.

The 1,168 vertices in the new model account for the entire increase in the dispatch mesh. The lowest point of the overhead signs is 4.503 m. On the four pillars, the nearest new point is 130–135 mm inside its existing horizontal collision bounds.

Four native circuits, with both teams standing and crouched, retained 240 routes, 32 room visits and 16 crossings. The 416 door returns stayed within 2 mm. All 160 courier legs, 26 patrol turns and 16 shelter walks matched. The 160 fixed bot visits and 16 pursuits recorded no contacts. Neither team had a clear starting shot in 256 directed checks.

The opening replay matched all 23,746 positions on 32 paths and all 128 paired contacts. Each side reached the deck first 64 times. Median first contact stayed at 2.758 seconds. Of 92,160 moving sight samples, 40,476 stayed clear. These scripted results measure route access and visibility. They cannot predict match winners.

## Across 24 sectors

- The builds retained 384 starts, 150 cover positions and 3,072 opening races. All 31 live rooms passed per release. The 2,368 fixed bot visits and 384 pursuits matched, including six previous pursuit contacts. Of 2,211,840 sight samples, 596,772 stayed clear.
- WebGL and Canvas each passed 288 initial movements. The 144 bridge walks, sprints and crouched runs matched through 20,530 steps. The 286 directed paths matched over 196,788 frames. Twenty-two guided walks covered 76 stops and 98 saved states.
- The 3,994 server method bodies and managed resources matched. All 37 player fields matched over 53,260 observations. Breakwater retained 64 controlled clock windows and 72 actor masks. Live room sample counts can vary.
- Ambience and footsteps began silent. All four saved combinations worked with mute, hidden-page cutoff and silent exit. Chrome emulated touch input for both zooms and postcard recovery. Ten atlas journeys per build included offline and delayed responses and a changed map revision.

## Performance

The two static renderer paths matched on 480 frames with the same final scene inputs. We checked 48 lighting views and 139,152 floor samples. The separate two-publication replay held all 20 Coil Market camera frames fixed. Submissions stayed at 761, ranges rose from 1,686 to 1,693 and submitted vertices rose from 2,259,369 to 2,288,841. The 24-sector increase in both counts came entirely from this bridge.

Four alternating pairs of fresh native processes replayed the 2,368 fixed bot visits. Median elapsed time went from 1,765.51 to 1,751.83 ms. Median CPU time went from 1,828.13 to 1,820.31 ms. Coil Market alone took 244.25 and 243.13 ms elapsed. Local simulation timings exclude network and browser costs. These small differences lie within normal run variation.

## Repeat

Serve the two publications separately. The [driver](../../../../qa/foldsignal_checks.py) needs .NET 10 SDK, Node 22+, Python, Playwright, Pillow and Chrome. Run it from the repository root with a fresh scratch directory. It writes `verified/regression.json` there.

```powershell
python -B game/qa/foldsignal_checks.py .local-check/echofoil-r3 .local-check/foldsignal-r3 .local-check/foldsignal-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7343
```

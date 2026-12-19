# Rosevault · Conductor

[Comparison album](index.html) · [Clock and ticket punch](webgl-punch-1.jpg) · [Automatic gate](webgl-gate-1.jpg) · [From the ramp](webgl-ramp-1.jpg)

The west approach has a cast-metal ticket machine with two faces. A clock on the porters’ side points to four, the hour marked on the radio and the luggage sorter. A copper slot holds the punched ticket. On the other side a scanner has closed its brass jaws. Four stripes on the casing mark the side facing the ramp. The cabinet provides cover without adding a control or a sound.

Open [Rosevault](http://127.0.0.1:5081/?world=yerevan), skip the film and choose **Explore world → Visit front line → Crew mark → Radio link → 2×**. Use **Station clock** to go back. Take **Visit crossing → Visit machine → Machine log → Sorter pause**, then **Clock echo** to return. [Lockplate](../lockplate/README.md) at `f613547` is the comparison build.

## West approach

In the old layout, a standing cyan 6 could hit amber 3 without seeing an opponent pixel at one of the tested offsets. Some shots aimed back at cyan 6 hit cyan 2 instead. The new cabinet at (−2.89, −0.88) screens both directions and the line between amber 3 and cyan 2. Compare [cyan 6 before](before-cyan6.jpg) and [after](after-cyan6.jpg), [cyan 2 before](before-cyan2.jpg) and [after](after-cyan2.jpg), and the shot from [amber 3 before](before-amber3-to-cyan2.jpg) and [after](after-amber3-to-cyan2.jpg). [The six images](west-photos.json) pair the actual recipient with the visible silhouette at the recorded aim angle. The 86 cm wide case is 55 cm deep and 1.85 m tall.

[Native room test](damage.json) · [Starting views](edges.json) · [Moving sight](sight.json) · [24-map survey](survey.json)

| Sample | Lockplate | Conductor |
|---|---:|---:|
| West approach damage across the three uniform rosters | 228 | 0 |
| Hits on the intended opponent per roster, 21 offsets | 236 | 184 |
| Interceptions per roster, 21 offsets | 184 | 160 |
| Centre shots hitting a different opponent per roster | 8 | 8 |
| Rosevault hits on the intended opponent in the 17-offset Wayfinder survey | 188 | 148 |
| Rosevault interceptions in that survey | 156 | 136 |

Each publication received 32,976 native shots in this check. The 32,256 uniform trials cover 128 directions, four stances, 21 offsets and three models. Another 720 shots vary the character heights and the presence, position and stance of the intervening player. No new or transferred damaging samples appeared. Counts from the separate 208,896-shot survey use a different grid.

## What remains open

**Cyan 1 and cyan 5 can still damage amber 3 while aiming at amber 7.** Moving amber 3 one metre east or removing that player stops the damage. [In all 216 model and stance combinations per shooter](mixed-recipients.json), cyan 1 sees amber 3, while cyan 5 sees zero amber 3 pixels at both tested resolutions. The strict centre test still fails. Its 456 damaging samples include 432 repeated mixed-model trials and the 24 centre hits across the three uniform rosters. The west-approach check rejects any new or redirected damage and requires all three west lines to clear.

[Route clearance](clearance.json) and [rejected placements](trials.json) document the constraint. The station and house routes use the straight path from (−2, −19) to (−2, 27). At first contact the cyan 1 shot is 43.65 cm from that path’s centre, inside the 45 cm player radius. A cabinet tall enough to stop it here obstructs the route. The rear trial between cyan 1 and 5 left only 1.05 m of spawn clearance against the existing 1.4 m minimum. It changed 1,962 sampled positions and opened 1,792 moving sight samples. That placement was discarded.

## Movement and shelter

[Previous circuits](earlier-return.json) · [Current circuits](rosevault-return.json) · [All spawns and bypasses](routes.json) · [Opening races](races.json)

All 32 standing tracks to the paired deck marks matched. Of 92,160 moving sight samples, 3,696 became screened, none became exposed and no sampled position changed. Each team arrived first 64 times. Ten first contacts came 8–102 ticks later. The median first contact shifted from 1.85 to 1.892 seconds. The four native walking circuits each kept their 48 directed routes, including the original platform walk, the clockmaker, the house and Potters Lane. The new shelter adds six directional sight checks per circuit. All 416 door returns and 96 shelter returns completed.

All 106 patrol goals were reached. Three legs on each team took different times. The fourth and fifth were 77 and one tick faster, and the tenth was 65 ticks slower. Amber’s first leg took 29 fewer ticks. Some door approaches also took different times. The [286 archived walks](paths.json) matched across 196,788 frames. There are now 140 cover pieces across the 24 maps. All map revisions changed with the shared files. Only Rosevault added collision geometry.

[Opening guards](opening-guards.json) confirm the same starts and zero added opponent pixels in both resolutions. In the [separate Switchyard check](switchyard.json), amber 4 aiming at cyan 4 and cyan 5 aiming at amber 5 can still graze a hidden player at 36–45 cm outward. That is the next geometry issue. The [four 90-second matches](rosevault-rooms.json) and [earlier matches](rosevault-earlier.json) recorded bot impacts and device use in both modes.

## Rendering and controls

[Station details](conductor.json) · [Switchyard panels](lockplate.json) · [Workshop shields](shields.json) · [Static views](views.json)

Across 20 Rosevault views, draw calls held at 641. Submitted vertices went from 2,739,105 to 2,759,208 and ranges from 1,758 to 1,764. [Switchyard](lockplate-cost.json) lost three hidden underside faces. In the same 20-view comparison there, multi-draw submitted 4,542 fewer vertices and two fewer ranges. Ordinary draws saved 5,886 vertices. Fixed views, close end views, actor masks, shadows and depth matched. Removing side or lid faces changed pixels and was rejected.

The [58.66 m replay](rosevault.json.gz) recorded 142 frames with 15 bots. [The performance check](performance.json) compares multi-draw off and on within Conductor. With multi-draw enabled on Intel UHD 770 at 800 × 450, 95th percentile frame times were 4.0 ms on High, 3.81 ms on Balanced and 3.9 ms on Low. These are local measurements. Actor masks, colours and the three tiers passed the replay comparison.

[Phone](tour-320.json) and [desktop](tour-1120.json) checks cover all 24 maps, 72 stops and both directions at every crossing. [Static controls](static.json), [lighting](lighting.json), [fallback](fallback.json) and [repeated Canvas checks](conductor-repeat.json) passed. [Audio](audio.json) starts with ambience and footsteps off and restores the player's choices. The [relay](relay-races.json), [dispatch](dispatch-races.json), [signal](signal-races.json), [Saffron](saffron-races.json) and [original](races.json) suites cover 1,664 paired opening races per build.

[Reproduction commands](../../../../context/TECHNICAL.md#conductor-checks) · [Next work](../../../../tasks/engineering/city-exploration.md#next-in-line)

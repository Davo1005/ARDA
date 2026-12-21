# Moorleaf · release checks

[Comparison results](regression.json) cover Towline and Moorleaf with matching server method bodies, 24 map revisions, arena layouts, 814 meshes, 966 instances and 664,546 faces. The web package changed four files and added the postcard marks module plus compressed copies.

The server DLLs include different Git revisions in their build information, `4a70febd9` and `11c4f5529`. The [assembly check](../../../../qa/moorleaf_checks_methods.cs) compared all 4,044 method definitions and hashed the 3,994 method bodies including their headers and exception regions. Those 265,296 bytes matched, as did the managed resources. The report includes both complete assembly hashes.

## A pin that survives an update

On a 320 × 568 touch screen, opening the Water tug postcard in Towline needed **130 px of scrolling** to bring the pin into view. In Moorleaf the 78 × 60 button appeared immediately. The game accepted a tap at its centre, and all four inset corners passed hit testing. With the journal closed, the story remained 288 × 173 at both camera scales.

| WebGL view | Towline | Moorleaf |
| --- | --- | --- |
| Just after choosing Postcards | [Before](before-pin.jpg) | [After](after-pin.jpg) |
| Saved pin after reload | [Before](before-reopened.jpg) | [After](after-reopened.jpg) |

We also [reopened a Towline pin after updating the page](upgrade-reopened.jpg). Playwright served just the five new or changed web files from the verified Moorleaf build on reload. This kept the original URL, browser profile and IndexedDB store intact. Each file matched its separately served copy. The old pin gained the sand timer, and the downloaded PNG stayed byte-for-byte identical.

WebGL and Canvas each passed all three cases. After reloading, the saved pin opened the correct card, closing the preview returned focus to the thumbnail, and a separate browser profile at the same address showed no saved pins. Removing the pin and reloading cleared the last pin in the original profile. The checks used temporary browser profiles and Chrome touch emulation. They cover local browser persistence and isolation. They do not test accounts on shared profiles or physical phones.

## Game checks

- Both teams kept 384 starts and 150 cover positions across 24 worlds. All 31 live rooms per release passed. The 3,072 opening results, 2,368 fixed visits and 384 pursuits matched, including six existing pursuit contacts.
- Breakwater retained 120 routes, 16 crossings, 42 patrol legs and eight shelter walks. Both stances and both teams returned within 2 mm of spawn. All 64 fixed visits and 16 pursuits finished without contact. The 32 approaches retained 13,140 positions and 128 results with 63 first entries per side and two ties. Damage and recipients matched for 120,336 room shots, 7,808 moving shots and 122 additional shots.
- Classic and Gun Game matched through 64 controlled room runs. Four separate 90-second activity samples per build used the system clock. Each saw eight bot impacts on Towline and eleven on Moorleaf. Only the controlled runs held tick intervals constant. Across 48 sessions, 53,260 player records matched all 37 fields after mapping random player IDs to stable seats. Breakwater marked 454 walking bot records and 932 aiming records. Respawn and moving-human probes passed. The snapshot checks measure the state sent by the server before client smoothing.
- Visibility matched at 276,480 positions and 2,211,840 directions, with 596,772 clear. Breakwater retained 72 actor masks and 24 occupied and empty frame pairs per renderer.
- All 480 static frames, 139,152 floor samples and 48 lighting headings passed. The 286 directed paths matched over 196,788 frames. The 22 guided walks preserved 76 stops, 9,002 camera frames and 98 saved states.
- Background audio and footsteps started silent without opening an audio context. All four saved combinations, mute, hidden tabs, indoor return, and silence after closing Explore passed. Touch movement passed four releases and four cancellations per build. Returning to the entrance, closing and reopening restored the camera without drift.

Four pairs of fresh native processes alternated the first build and replayed all fixed visits. Median total wall time was 1,851.82 ms for Towline and 1,835.27 ms for Moorleaf. Breakwater took 115.23 ms and 116.33 ms. The ranges overlapped. These timings measure local simulation on one computer. Network latency and renderer frame rates are outside the timing test.

## Reproduce

The [driver](../../../../qa/moorleaf_checks.py) uses the [Towline checks](../../../../qa/towline_checks.py) and [room observer](../../../../qa/towline_checks_snapshots.cs). Serve both publications separately and run from the checkout root with .NET 10 SDK, Node 22+, Python 3.11+, Pillow, Playwright and Chrome.

```powershell
python -B game/qa/moorleaf_checks.py .local-check/towline-live .local-check/moorleaf-live .local-check/moorleaf-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7304
```

Separate stages run in order using `--suite native`, `--suite benchmark`, `--suite browser` and `--suite verify`. Use the same browser and graphics backend throughout. The final stage writes the report and five images under `verified` in the scratch directory.

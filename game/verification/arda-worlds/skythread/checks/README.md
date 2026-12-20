# Skythread paired checks

[The measurements](regression.json) compare Reedtip with Skythread. Only two Rosevault modules changed in the published client, `station-panorama.js` and `valley-signals.js`, together with their compressed copies. Only `24-front-now.webp` changed among the 144 atlas photographs.

## Station sky and routes

Chrome first fails the foothills image request and shows the geometric ridge. Two simultaneous selections then share one successful request. A later selection returns the same painter, and all six sky samples repeat exactly. The normal ImageBitmap path and both Canvas fallbacks (bitmap support absent or creation rejected) pass. Equivalent angles at −180° and 180°, and at 0° and 360°, match in each path. The source texture grows from 1,911 × 724 to 1,975 × 724. Both 32-pixel margins wrap the sky at the join.

In the 640 × 180 sky-only probe, the new bitmap differs at 90° and ±180° and matches at 0°, −90° and 360°. The two fallback paths agree with each other and have changed pixels at all sampled headings. All 144 station frames, including six in Rosevault, and all 720 station actor masks still match.

The release under test is `cf378b75b106` on port 7201. The earlier pilot `6ebb4283891a` on 7200 preceded a one-pixel extension to the sky fill and the front atlas refresh. The `pilot` section records the initial report fingerprint and the results checked against that pass. The sky-only probe is landscape. The saved walk checks also include portrait controls.

The three-stop walk reaches Platform exit, Clockmaker’s bench and Potters’ lane with keyboard and emulated touch. Hiding, resuming, detouring, reloading and replaying preserve the route. Both screen widths traverse all 20 thread links. Six bird routes cover WebGL and Canvas with and without motion. Each publication saves six postcards verified against their displayed frames. The captions, poses, choices and stop cameras agree. These checks use desktop Chrome with narrow and touch layouts emulated.

## Play and cover

Across all 24 maps both teams retain 384 starts, 150 cover positions, 2,368 bot visits, 384 pursuits and 3,072 opening races. Each publication runs one live room per map and four extra 90-second Rosevault rooms. Room activity and scores may vary. The 286 routes match across 196,788 frames. All 22 guides keep 76 stops, 9,002 camera frames and 98 saved states. Ambience and steps default to off, saved settings persist and returning to the waiting room stops the mix.

The Rosevault comparison covers 84 workshop and yard pairs, 60 platform pairs and moving C1 and C5 encounters with A7. The 603 local floor probes, 470,880 static shots, 1,952 moving shots and 92,160 moving sight samples agree. The 4,608 WebGL masks and 1,536 software masks match exactly. Of these, 4,269 and 1,423 respectively show some part of a rival.

The ten oblique directions use [Nutfall’s accepted shot indices](../../nutfall/checks/regression.json). Both renderers show the target on 96 of 120 accepted shots. The remaining 24 at `fired/7/amber` and `north/12/cyan` were already hidden in Reedtip. The team in each label identifies the target. A room hit alone does not prove that a player could see the rival.

## Reproduce

Use .NET 10, Node, Python with Playwright and Pillow, and Chrome. Serve the two published builds at separate addresses with isolated data directories. From the repository root, for example

```powershell
./game/qa/skythread_checks.ps1 -Before .local-check/reedtip-brass-live -Old http://127.0.0.1:7101 -After .local-check/skythread-sky-live -New http://127.0.0.1:7201 -Scratch .local-check/skythread-repeat
```

This regenerates every measurement including the earlier build, writing `verified/regression.json` beneath the scratch directory. For this run, the baseline movement, pursuit, route, audio, station-view and direct-entry files came from [Reedtip](../../reedtip/checks/regression.json) after confirming the complete client manifest and server assembly fingerprints. The final build shares its server assembly and world layout with the pilot, so the pursuit and movement traces were reused after checking those inputs. Live rooms, openings, actor masks, sky controls and tours ran separately on each build. To repeat the optional pilot comparison, first run the same command with the earlier Skythread package and its URL, then copy its `verified/regression.json` to `pilot/regression.json` in the final scratch folder before the release run.

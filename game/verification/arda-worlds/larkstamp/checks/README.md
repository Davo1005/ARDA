# Larkstamp paired checks

[The comparison](regression.json) records results for Threadwell and Larkstamp. **Only Rosevault changed.** All 144 atlas files, 144 station views and 720 station actor masks match.

## What the player sees

The keyboard and touch walks reach Platform exit, Clockmaker’s bench and Potters’ lane. Both runs hide and reopen the guide, resume from the first stop, return from a detour, reload a completed walk and replay. The thread story traverses 20 links at each width. Six clockwork bird routes use WebGL and Canvas, with motion and still views. Each build saves six postcards checked against the displayed frame. Touch and narrow screens are emulated in desktop Chrome.

The local checks in Rosevault cover 84 workshop and yard pairs, 60 platform pairs, moving C1 and C5 encounters with A7, and 603 floor probes. The 4,608 WebGL and 1,536 software actor masks include held equipment. The software counts include extra samples at the centre of the image. All masks match exactly, with 4,269 of 4,608 WebGL views and 1,423 of 1,536 software views showing some part of the opponent.

The ten original oblique firing directions use [Nutfall’s fixed indices](../../nutfall/checks/regression.json). Both renderers still show the target at 96 of 120 accepted shots. All 480 additional angle masks match the prior build. The 24 exceptions remain at `fired/7/amber` and `north/12/cyan`. The team in a key is the target. A successful room hit can occur even while the isolated actor is hidden at that angle.

## Gameplay

- Across 24 worlds the checks compare both teams, 16 starts per world, 150 cover locations, 2,368 bot visits, 384 pursuits and 3,072 opening races. Each build also runs 24 live rooms. Timing and incidental match scores can vary.
- The 286 movement paths cover 196,788 frames. The 22 guides retain 76 stops, 9,002 camera frames and 98 saved progress states. Both releases start with ambience and footsteps off, preserve player choices and silence the waiting room on return.
- Rosevault adds 470,880 static room shots, 1,952 moving room shots, 92,160 moving sight samples and four 90-second active-room checks per build.

## Reproduce

From the repository root, use .NET 10, Node, Python with Playwright and Pillow, and Chrome. Serve the two published packages separately with isolated data directories. The URLs are examples.

```powershell
./game/qa/larkstamp_checks.ps1 -Before .local-check/threadwell-live -Old http://127.0.0.1:7101 -After .local-check/larkstamp-live -New http://127.0.0.1:7196
```

The command regenerates every measurement under `.local-check/larkstamp-checks` and writes `verified/regression.json`. For this comparison the unchanged Threadwell motion, pursuit, direct-entry and station-view records were reused after checking the prior publication’s server and client fingerprints. Room activity, local views, walk controls and sound settings were measured again.

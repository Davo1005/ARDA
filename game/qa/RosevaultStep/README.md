# Rosevault centreline step

Replay the two C1 sidesteps and compare the actual pulse recipient before and after a game publication. The project is self-contained and can live at `game/qa/RosevaultStep/`. It uses Python 3, the .NET 10 SDK and Node 22.13 or later. It reads the published game DLL, web assets and the client’s own `RivalMotion` implementation. All build outputs and receipts go into the chosen output directory.

Run each phase with its publication directory and the same fresh output directory. For example, from the game repository root:

```powershell
python game/qa/RosevaultStep/run.py before .local-check/turnback-player .local-check/rosevault-step-check Turnback
python game/qa/RosevaultStep/run.py after .local-check/sidelight-player .local-check/rosevault-step-check Sidelight
```

The `sealed` subdirectory contains one receipt and one compressed JSON sequence per publication. Each receipt fingerprints the complete publication and the server DLL. The candidate receipt compares native snapshots and shot outcomes, interpolated actor poses, and 160 static controls. The process returns a nonzero exit code if those comparisons differ. The `before-frames.json` and `after-frames.json` files outside `sealed` contain the same sequences uncompressed for renderer QA.

## Reading a frame

A frame key comprises `side`, `posture` and `tick`. Left/right means negative/positive world X from C1’s original standing spawn. Postures SS, SC, CS and CC are ordered as shooter C5 then aimed A7, with S standing and C crouched. A3 is the standing intercepting rival. All 16 actors retain their original seats. Actual movement runs at 60 Hz for half a second. C1 holds full strafe through tick 18 and then brakes naturally. Every shot is an independent new room at the recorded pose, as damage and cooldown from one trial would otherwise change the next.

Use `camera` and `timeMs` for the view. Use `renderActors` for ideal-network remote presentation, or `actors` for exact native coordinates. Both arrays include the camera seat, which an ordinary first-person renderer excludes. C1’s server snapshots contain position and stance. The client computes visual gait. The fixture supplies exact published interpolation with one snapshot per three native ticks and zero jitter. `shot` and `controls` record the accepted pulse sequence, actual recipient, damage and firing yaw. The gaze at A7 remains fixed while C1 steps out of the sightline. The fixture does not measure first visible pixels or colour. Its frames feed the companion rendering check.

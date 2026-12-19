# Rosevault delayed teammate update

Replay the signed Rosevault sidestep fixture, then feed its pre-shot poses to the **published client’s RivalMotion**. Each walk produces an ideal presentation, one late C1 snapshot, and one missing C1 snapshot. The same native shot underlies all three. The fixture also checks the 32 deck paths and runs the signed station return and patrol checks.

These files can live together at `game/qa/RosevaultDelivery/`. Requirements are Python 3, Node 22.13 or later, the .NET 10 SDK, an ARDA checkout and two published games. All output goes into the requested scratch directory. The checkout supplies `game/qa/RosevaultStep/`, the existing deck and station route fixtures, and the signed Bobbin and Sidelight recordings. Use `--repo <checkout>` if running the fixture outside the checkout.

```powershell
python game/qa/RosevaultDelivery/run.py before .local-check/flagman-player .local-check/rosevault-delivery-check Flagman
python game/qa/RosevaultDelivery/run.py after .local-check/lastpost-player .local-check/rosevault-delivery-check Lastpost
```

Portable receipts and compressed JSON frames are written to `sealed/`. The candidate receipt counts any native, interpolation or navigation changes. The raw per-edition frame files, signed-route results and XYZ deck tracks are also available uncompressed in the output directory. The process exits with an error if a signed comparison differs.

## Frame and timing conventions

Use `side`, `posture` and `tick` to locate a frame. First stance letter is shooter C5 and second is aimed A7. The standing recipient A3 and the moving teammate C1 keep their original seats. Use `camera` for the local shooter and `timeMs` for the scene. The actor arrays are `actors` (native), `renderActors` (ideal), `delayedActors` and `omittedActors`. Each array includes the shooter, whose seat must be excluded when drawing first-person remote actors.

All walks start at 4,500 ms, take snapshots every three render ticks, and display at 60 Hz. The selected C1 source tick is 9 with a standing shooter, 6 when crouched C5 watches C1 move left, and 3 when crouched C5 watches C1 move right. Left/right describes C1’s movement along world X. C5 remains at spawn throughout. In the delayed variant only that snapshot arrives two ticks late (33⅓ ms). The client receives its original C1 pose at its actual arrival time. In the omitted variant C1 remains present and that single update never arrives. The following scheduled C1 snapshot stays on time in both variants. The recorded `c1Schedule` distinguishes the age of the source state from elapsed time since arrival.

The native checks establish movements and damage. Pixel masks and sustained natural colour are measured separately by rendering these exported actor arrays.

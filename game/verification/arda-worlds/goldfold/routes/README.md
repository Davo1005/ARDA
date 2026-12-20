# Coil Market · from counter to canopy

Leave the kitchen through the white-lantern door, turn along the rail at x 53.075, then turn into the umbrella yard at z −11.36. Continue to the opposite gate and retrace the route. At x 53.60 the rail blocks the player. At x 53.075 the straight section leaves 435 mm of space on either side of the expanded footprint.

Inkferry and Goldfold produced the same client trajectory and courier records. Native ledgers matched byte for byte after restoring the release identifiers. The archive stores the Goldfold packet and both original hashes.

| Check | Result in each publication |
| --- | --- |
| Market walk and extension | 55.17746 m one way through both exits. Standing and crouched round trips used 3,332 Explore steps. |
| Native players | Both teams in both stances, 16,166 steps through the prescribed legs, no wall contacts. Minimum gap 433.53 mm beside the lantern court wall. |
| Inspection poses | All 14 [Inkferry views](../../inkferry/coil/README.md) on each team and stance. Minimum gap 433.22 mm. Players returned within 2 mm of spawn. |
| Bot steering | All 16 seats independently reached 512 assigned goals at 60 Hz across 76,140 ticks. Every leg took one plan without a wall contact. |
| Pulse traces | 64 clear and 48 blocked, in reciprocal pairs. The kitchen counter is the first contact toward the shelter. From the yard the back wall comes first. |
| Courier story | The original Waxwing suite recorded the same 43 steps on both desktop and emulated touch. Both routes, wrong turns, receipt, replay, zoom, reduced motion and exit passed. |

The Explore replay uses `SoloCamera` with W and optional C held at 60 Hz. The last step of each leg is shortened to meet its endpoint. Native players accelerate and brake toward each target with a 2 mm tolerance. Clearance measures the distance from the feet to the block expanded by player radius on each axis. The cover probes check the first static contact returned by `TracePulse`, including its contact height. They do not assess match damage or rendered actor visibility.

Run from the repository root with Python and Playwright, Chrome, Node and .NET 10. The two capture commands require the listed publications and matching servers. The final command verifies the archive offline.

```sh
python -B game/qa/goldfold_routes.py before .local-check/inkferry-live http://127.0.0.1:7101
python -B game/qa/goldfold_routes.py after .local-check/goldfold-run http://127.0.0.1:7132
python -B game/qa/goldfold_routes.py seal .local-check/goldfold-nav/market-proof
python -B game/qa/goldfold_routes.py verify game/verification/arda-worlds/goldfold/routes
```

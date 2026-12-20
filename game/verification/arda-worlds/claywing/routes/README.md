# Rosevault · two gates and a clockwork bird

From the pottery shelf, turn north through the arch and follow the paving to z 61.25. Go left to x −42.60, then past the fired jar. Turn back through the side gate at z 53.60 to rejoin Potters’ lane. The extension is 30.90 m. Entering from the side gate instead tests the same circuit in reverse.

## Goldfold and Claywing

The station, clockmaker and lane plus one circuit measure 114.62 m. Both publications used the same prescribed inputs and returned the same feet, contacts, cover and bot paths. The camera and player tests cover standing and crouched travel in both directions. The minimum recorded gap to expanded collision on the extension was 573.51 mm at the west end of the arch. The narrowest point of the full path is on the original platform, with 25 mm to block 92.

At the platform stay on x −2 or slightly west while passing the shelter. A separate camera test held a straight heading for 4 m at 30 and 60 Hz in both directions and stances. All 32 traversals at offsets −100, 0, +24 and +25 mm passed. All 16 attempts at +26 and +100 mm stopped at z 13.225 outward or 14.775 returning. The exact +25 mm tangent is a boundary check.

| Check per publication | Result |
| --- | --- |
| Explore camera | 6,900 movement steps at up to 1/60 s per step including 1,864 on the added circuit |
| Players on both teams | 28,995 native steps at 60 Hz, 10,036 on the added circuit, no wall contacts or elevation changes |
| [Goldfold viewpoints](../../goldfold/rose/README.md) | All 21 reached from each team in both stances, 84 visits and returns within 2 mm of spawn |
| Assigned bot goals | All 16 seats completed 800 legs in 67,701 ticks, one plan per leg and no wall contact |
| Reciprocal cover | 56 clear lines and 56 blocked by the expected first solid |
| Gate and plinth checks | 41,760 one-millimetre rows plus 92 physical attempts and clean releases |

Both gates measure 2.10 m across. A player needs 450 mm of clearance on either side, leaving a 1.20 m band for the centre. Both teams crossed 590 mm off centre and stopped 610 mm off centre, on either side and from either direction. These 80 attempts include 32 deliberate wall contacts.

Between the plinths the centre band is just 120 mm. Heading west from the yard at z 56.34 reaches the low curb at x −46.135. Starting 70 mm to either side stops at x −44.45 on the respective plinth. All 12 deliberate contacts released. This space ends at the curb.

## Bird and earlier controls

The [Pinion archive](../../pinion/routes/README.md) supplies the exact earlier movement and cover traces. The new tests reproduce all eight station walks, 80 shop threshold probes, eight cabinet contacts, 58 bot goals and 171 samples of the moving ornament. The prior 119 close approaches where a projection reaches past the bench remain in the Explore display. The projection keeps about 416 mm clear of the player on the prescribed approach.

The six original browser passes cover keyboard, emulated touch, WebGL, Canvas, motion and reduced motion. They exercise winding, resetting, flying to the tiles and returning to Station walk. All 192 visit records match. The harness verified six downloaded postcards against the selected frames in each build. The raw browser records retain image digests. Screenshots remain in scratch, since the background artwork changes.

## Repeat

Run from the repository root using Python with Playwright, Chrome, Node and .NET 10. For comparison use each publication on its matching local port. The last command rechecks the compressed ledgers against the archived controls offline.

```sh
python -B game/qa/claywing_routes.py before .local-check/goldfold-run http://127.0.0.1:7101
python -B game/qa/claywing_routes.py after .local-check/claywing-live http://127.0.0.1:7143
python -B game/qa/claywing_routes.py seal .local-check/claywing-nav/proof
python -B game/qa/claywing_routes.py verify game/verification/arda-worlds/claywing/routes
```

The camera test uses published `SoloCamera` with W and optional C held. Native players accelerate and brake toward each waypoint. Gaps measure distance to each rectangle after expanding both axes by player radius. Bots use the production route planner and steering one seat at a time with assigned destinations. The static pulse tests identify first contact independently of rendered visibility. Only publication identifiers differ in the two native records, so the archive keeps the Claywing packet and reconstructs both hashes.

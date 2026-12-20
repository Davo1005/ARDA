# Coil Market · first damage and the kitchen counter

Brassline and Shutterfin matched in every paired movement and damage trial. Two existing limitations matter for play. A carefully angled shot can strip armour immediately when the round begins. The narrow space behind the kitchen counter can hold a player model but is isolated from the normal walk.

## The first legal shot

We retested the [ten previously identified directions](../../goldfold/checks/regression.json) in 764 fresh, fully occupied classic rooms per build. All players joined through `TryJoin` with the default Fitter and M4A4, 12 loaded rounds, 50 armour and 100 HP. A pulse with one seat still empty spent no ammunition. Once the last seat joined, the untouched spawn heading and centre aim missed in every pair. A sampled off-centre heading stripped 50 armour in **all ten** at room time zero.

The follow-up controls rejected shots at 1 and 299 ms. At 300 ms the second hit left 50 HP. At 600 ms the third forced a respawn. A shot at 900 ms stripped the restored armour. In four separate runs A1 and A8 alternated the final shot and the first shot after C7 or C8 respawned. At the same 600 ms timestamp the other shooter could immediately strip the fresh armour. We observed no timed immunity in these classic rooms.

The independent static control used three uniform models, four stance pairs and 109 historical headings per direction. That reproduced all 2,157 positive outcomes in 13,080 attempts. Those trials reset damage, ammunition and timing between angles. They give no estimate of a player's chance of hitting.

## Moving targets

The room clock advanced in 50 ms steps. For each delay from 50 to 600 ms the test opened a fresh room, held the movement inputs from the start, then aimed and fired once. A read-only target check at those feet selected a heading before the shot. The test sends the resulting input and pulse through the room command handler with the fair-play guard. The firing player comes off the movement keys at this instant. No time elapses during aim selection. The room resolves the actual damage.

| Opening | Damaging first attempts out of 120 |
| --- | ---: |
| Both stationary | 120 |
| Both holding forward | 100 |
| Only the target holding forward | 102 |
| Target forward, shooter left | 86 |
| Target forward, shooter right | 62 |
| Both forward, integer mouse shifts only | 94 |

Each survey wrapped headings and rounded them to four decimals as the client does. The extra mouse check sampled integer deltas from −180 through +180 at 0.0024 radians per count. At spawn, nine of the ten pairs had a valid delta. A8 toward C8 first did at 200 ms with both holding forward. C8 reaches cover 111 at z −22.275 at 400 ms and stops moving for the following step. A1 and A8 could still reach C8 at 600 ms.

These are controlled server outcomes. Network delay, reaction time and visual recognition were outside this test. The [comparison](comparison.json) lists each direction. The twelve characters in each delay row run from 50 to 600 ms, with a star for damage. In `rooms.json.gz`, `movingS` and `movingT` record movement during the final interval before the command.

## Where players can walk

Both sides of counter 90 stop movement, including jumps. The north contact is at z −6.04, the south contact at z −7.96. Shots from the two test poses first hit the counter after 1.44 m and 0.58 m respectively. Sixteen standing, crouched, walking and jumping trials across the two teams used explicitly staged positions. The south camera at z −8.09 sits between the counter and cooktop. At z −7 every one of 6,750 one-millimetre samples across the room failed occupancy.

All 16 bots reached the customer side. Given the south position they finished their planned paths on the north side, 2.147–2.148 m short. The route's `Arrived` flag records the last reachable cell. Those sixteen trials count as **zero** arrivals at the requested south position.

The customer-side detour past the booth to the lantern door and both yard exits completed in 9,052 player steps and 320 assigned bot legs with no wall contacts. The [original market route](../../goldfold/routes/README.md) also matched over 16,166 player steps, 3,332 Explore steps, 512 bot legs, 56 inspections and 112 sight lines. Chrome completed the Market walk and 43 courier visits each on keyboard and emulated portrait touch, including resume, reload and replay.

## Repeat

Use Python with Playwright, Chrome, Node and .NET 10. Serve the releases separately. The last command verifies the saved results offline using the earlier Goldfold files, restoring version stamps to check both native hashes.

```sh
python -B game/qa/shutterfin_routes.py before .local-check/brassline-live http://127.0.0.1:7101
python -B game/qa/shutterfin_routes.py after .local-check/shutterfin-release http://127.0.0.1:7165
python -B game/qa/shutterfin_routes.py seal .local-check/shutterfin-nav/proof
python -B game/qa/shutterfin_routes.py verify game/verification/arda-worlds/shutterfin/routes
```

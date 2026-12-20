# Detent · shared character geometry

The offline check compares Pinion and Detent in Node. It exercises the production rig builders without allocating a canvas or submitting a draw. A test-only module hook exposes private helpers in memory and selects deterministic time steps for the Echo rotor. The renderer files on disk are unchanged.

**All comparisons passed.** The sweep matched 4,410,561,792 packed bytes, 13,336,552 Canvas faces, 26,355,108 grain UV coordinates, 9,096 boot soles, 2,244 firearm tips, 682,200 joint transforms and 4,548 release rings. The comparison includes 1,632 two-hand bindings.

## Coverage

- **4,548 distinct rig keys** span Fitter, Signal and Wayfinder, Cyan and Amber, and the normal or Echo-target vest. Each combination contains 379 loadout states, including an unequipped actor, all 38 slots, the three legacy finishes where accepted and every registered finish for slots 18–38. The unselected finish is also checked.
- The sweep uses all 12 Echo rotor and marker states, all four chime beats, both halo states, three lunar, chorus and lantern states each, and attached or released expansion devices. Shield and emitter attachment geometry follows the real model builder.
- Each pair compares every byte of the packed Float32 upload, per-joint hierarchy and ranges, vertex coordinates, face indices, normals, colours, emitter coefficients, grain coordinates and mip textures, boot soles, support hands and weapon tips. The test also compares the smaller pose-only rig used for distant pulse effects.
- Both rigs produce 15 joint transforms for five situations. The checks cover standing, a crouched hit, sprinting on a slope, an airborne stride and reaching for the station radio. They include world-space muzzle positions for firearms and the hand release ring.
- Batches of eight compile in opposite orders. Each key is requested again to check cache identity. The two outer maps are then cleared to bound memory. Reusable inner caches survive throughout. A final 120 keys revisit earlier models, finishes and Echo states in reversed groups.

## Repeat

From the repository root with Node 24 and both game folders, run the comparison into a scratch directory. Use `--smoke` for a ten-key sample that writes a separate report.

```powershell
node --max-old-space-size=768 game/qa/detent_rigs.mjs .local-check/pinion-clock/wwwroot game/work/full-game/PrismYard.Server/wwwroot .local-check/detent-rigs
```

`comparison.json` records renderer source digests, a digest of the ordered keys, a streaming digest of the checked packed sequence, and totals by slot. The comparison fails at the first disagreement. It covers geometry and transforms on this Node build. Browser image comparisons and frame timings are separate tests.

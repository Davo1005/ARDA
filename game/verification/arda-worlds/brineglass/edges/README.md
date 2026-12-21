# Parallax · Private trial of the field case returns

**The trial closes all measured openings and preserves all 192 successful shots.** It also hides more of the opposing player on blocked lines. Leave the trial in QA while the team checks the eastern guard and four overlapping undersides. The released game retains its original case.

[Results](comparison.json) · [First private trial](../../daypost/edges/README.md) · [Test geometry](../../../../qa/brineglass_edges.js)

| View | Released case | Trial |
| --- | --- | --- |
| South face | [Front](before-webgl-front.webp) | [Front](after-webgl-front.webp) |
| North face | [Rear](before-webgl-rear.webp) | [Rear](after-webgl-rear.webp) |
| East edge, open by 4 mm | [360](before-narrow-open.webp) · [Canvas](before-canvas-open.webp) | [360](after-narrow-open.webp) · [Canvas](after-canvas-open.webp) |
| East edge, blocked by 80 mm | [360](before-narrow-closed.webp) · [Canvas](before-canvas-closed.webp) | [360](after-narrow-closed.webp) · [Canvas](after-canvas-closed.webp) |
| West strap, standing players | [360](before-narrow-centre.webp) · [Canvas](before-canvas-centre.webp) | [360](after-narrow-centre.webp) · [Canvas](after-canvas-centre.webp) |
| West edge, crouched target | [360](before-narrow-returning.webp) · [Canvas](before-canvas-returning.webp) | [360](after-narrow-returning.webp) · [Canvas](after-canvas-returning.webp) |
| East edge, both crouched | [360](before-narrow-head.webp) · [Canvas](before-canvas-head.webp) | [360](after-narrow-head.webp) · [Canvas](after-canvas-head.webp) |
| East edge, largest loss | [360](before-narrow-large.webp) · [Canvas](before-canvas-large.webp) | [360](after-narrow-large.webp) · [Canvas](after-canvas-large.webp) |

## Fit and sight

A narrow plate bridges the 19 mm slot between the parcel and receiver. Two recessed pieces span the 63 mm opening near the outer knob. The steel folds now reach the four corners of the collision box. The trial adds 96 faces, 144 vertices and 192 triangles to the original model.

The mesh survey samples parallel lines at 1 mm intervals at torso heights of 0.83 and 1.21 m. It checks the two principal axes and sixteen oblique directions spaced 10° apart. Some survey lines lie outside playable positions.

| Crossings without visible material | Released | First trial | New trial |
| --- | ---: | ---: | ---: |
| 6,100 axis segments | 475 | 90 | 0 |
| 63,624 diagonal segments | 6,182 | 1,112 | 0 |

The two rooms use the same Daypost server. C1 and A2 walk from spawn while the other 14 players occupy their seats. The 432 shots cover both directions and all four combinations of standing and crouching. Both builds deliver 192 hits to the intended player and stop 240 shots. All 54 former gaps now show material on the server's shot line. All eight lines through the central patch retain their original first visible contact.

An independent [camera check](sight.json.gz) starts 120 mm above the firing point at the player's eye and ends at the rival's torso. In the released case, 70 blocked shots have an unobstructed view along that line. These include the 54 original gaps and 16 more in mixed stances. The trial matches all 240 stops and keeps the 192 successful directions unobstructed.

## Player visibility

All 48 bot legs and 10,902 ticks match, with zero contacts. Both teams pass the two faces at both heights with clear torso sight for 628 steps. The 128 opening races, 21,687 path samples, 128 door returns and 62 patrol legs match the Parallax reference.

The [Crestmail baseline](../../crestmail/routes/README.md) has identical released arena art, revision, actors, poses, floors and Chrome version. Each pose runs with and without equipment in WebGL 800 × 450, WebGL 360 × 204 with and without smoothing, and Canvas 640 × 360. Depth coverage measures the shape of the rival. Contrasting pixels count where the rival changes the displayed colour.

* All **1,536 clear projections** keep a visible target. The smallest contrasting area is 757 pixels. The worst proportional change occurs in Canvas on the east line 4 mm outside the box. C1 retains 4,112 of 5,186 covered pixels, or 79.29%.
* All 3,200 walking views retain identical coverage at the current and interpolated positions.
* On 1,920 blocked projections, 1,104 still show some part of the rival, down from 1,256 in the released case. The 432 views on the 54 repaired lines still reveal part of the rival.

### What disappeared

The [isolated part passes](parts.json.gz) keep the original depth buffer and replay selected groups of mesh faces. The test compares full mask hashes with the baseline, including the versions without equipment. Isolated parts can overlap and their counts cannot be summed.

* **Original 60 losses.** In 58 cases the arms alone reproduce the exact mask. Removing them leaves zero target pixels. The remaining two are the same crouched A2 view of crouched C1, 180 mm inside the east edge. The head alone reproduces all 19 pixels on unsmoothed narrow WebGL. The helmet group alone covers 11.
* **Additional 92 losses.** Arms alone reproduce 22 masks, the head alone reproduces 24, and the remaining 46 require multiple parts. The largest loss is crouched C1 looking at standing A2, 180 mm inside the east edge. At 800 × 450 the head and upper body contributed 1,934 of 10,812 unobstructed pixels. The trial hides all 1,934. The server already blocked this shot.

## Render cost

| Renderer | Median, released → trial | 95th percentile, released → trial | Paired change | Control change |
| --- | ---: | ---: | ---: | ---: |
| WebGL 360 × 204 | 1.60 → 1.60 ms | 2.5 → 2.6 ms | 0.000 ms | −0.025 ms |
| Canvas 640 × 360 | 12.40 → 12.45 ms | 19.2 → 17.4 ms | +0.150 ms | +0.075 ms |

Canvas has a small positive paired difference in this run. A longer test should include slower devices before drawing conclusions about frame rate.

On one desktop, two cameras face opposite sides at 1× and 2×. Each renderer tests three independent pages in all six orders, with a duplicate original as the control. The 24 measured blocks per page contain six moving frames each after warm-up. Paired changes use the median difference between matched block medians and include synchronous readback.

## Limits and next check

The survey covers the two torso heights, selected camera lines and the sampled stances. Each of four [lower joints](underside.json) has a 9 × 86 mm coplanar overlap at y 0.723 m, below both player eye heights. Before considering a release, trim the concealed undersides and test a lower return behind the eastern knob. Check the large loss illustrated above, the 70 camera lines, the two zooms, the cross sections and every successful direction again.

## Reproduction

From the repository root with Python, Pillow and Playwright, check the archive offline.

```
python -B game/qa/brineglass_edges.py verify
```

For fresh measurements, also install Chrome, Node and .NET 10. The [driver](../../../../qa/brineglass_edges.py) copies the Daypost publication to `.local-check/brineglass-edges`, changes only the private copy and uses separate databases on loopback ports 7282, 7284 and 7285. The first command captures and checks the geometry, occupied rooms, actor masks and photos. Run the second on an idle desktop.

```
python -B game/qa/brineglass_edges.py capture --publication .local-check/daypost-live
python -B game/qa/brineglass_edges.py measure --publication .local-check/daypost-live
```

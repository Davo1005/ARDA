# Cinder Library · the binders’ schedule

At **Binders’ stamp**, look at the book above the latches. The new stitches run down the dark fold on the forked gold ribbon. The small flat book symbol below the radio is a separate mark. In **Find book five**, **Send** brings you back to the same field case with a different clue and the lens already at 2×. At that angle you can see the three knobs and the symbol. The ribbon is beyond the left edge.

## Try it

1. Explore Cinder Library. Follow the circuit to Field radio and choose Binders’ stamp. At 1× you can see the whole ribbon.
2. Magnify, then drag left across about one eighth of the picture. Both tips come back into view. Expand the frame to see more of the page. On a narrow portrait screen this shows all nine stitches. On desktop, switch back to 1× for the full height.
3. Turn magnification off. Visit Empty shelf and return. The previous turn is preserved. Back to route returns to the outpost and Return to start restores the original camera.
4. Try Find book five → Shelf → Four → Ring → Signal → Window → Send. Fold moth opens Night watch. Choose Middle → Tilt glass → Fly → Three.

## Public views

These are full Chrome screenshots of the regular game controls, including the manual drag. Each pair links to Rivetmark and Hemline. The pixel counts use the underlying canvas before JPEG compression.

| Stop | 1120 × 790 | 320 × 568 | Changed pixels, desktop / touch | Stitch centres, desktop / touch |
|---|---|---|---:|---:|
| Binders’ stamp 1× | [Before](before-crewWide-1120.jpg) · [After](after-crewWide-1120.jpg) | [Before](before-crewWide-320.jpg) · [After](after-crewWide-320.jpg) | 3,603 / 264 | 9 / 9 |
| Expanded 1× | [Before](before-crewExpandedWide-1120.jpg) · [After](after-crewExpandedWide-1120.jpg) | [Before](before-crewExpandedWide-320.jpg) · [After](after-crewExpandedWide-320.jpg) | 5,490 / 508 | 9 / 9 |
| Default 2× | [Before](before-crew-1120.jpg) · [After](after-crew-1120.jpg) | [Before](before-crew-320.jpg) · [After](after-crew-320.jpg) | 0 / 0 | 0 / 0 |
| Expanded 2× | [Before](before-crewExpanded-1120.jpg) · [After](after-crewExpanded-1120.jpg) | [Before](before-crewExpanded-320.jpg) · [After](after-crewExpanded-320.jpg) | 0 / 0 | 0 / 0 |
| Drag left at 2× | [Before](before-manual-1120.jpg) · [After](after-manual-1120.jpg) | [Before](before-manual-320.jpg) · [After](after-manual-320.jpg) | 6,168 / 470 | 5 / 5 |
| Expand after drag | [Before](before-manualExpanded-1120.jpg) · [After](after-manualExpanded-1120.jpg) | [Before](before-manualExpanded-320.jpg) · [After](after-manualExpanded-320.jpg) | 10,162 / 1,343 | 6 / 9 |
| Send 2× | [Before](before-safe-1120.jpg) · [After](after-safe-1120.jpg) | [Before](before-safe-320.jpg) · [After](after-safe-320.jpg) | 0 / 0 | 0 / 0 |

The survey and story both use (−10.839, 0, −16.337) and yaw 0.18940770554364536 radians. At this stop 2× also lowers the eye. The mouse drag reached −0.012208 radians and the emulated touch drag reached −0.012396. Neither changed position. The ordinary 2× view still clips the top after the turn. A future close-up should test eye height together with bearing, while preserving manual control and the original 1× survey.

## Coverage and limits

[Tour records](tour.json) contain 34 photo pairs. Each size on each build includes 12 survey visits, 43 book visits covering all 18 choices, 34 Night watch samples from both entrances, retries, replay, return and exit. Desktop uses Enter for the buttons, plus mouse gestures. Mobile uses Chrome touch emulation. Night watch also checks number keys, direct picks and reduced motion. At the field case an independent SoloCamera probe moved 1 m forward over ten 60 Hz steps with 2.262 m initial horizontal clearance. The book route adds 20 repeated probes at four other stops.

The [checker](../../../../qa/hemline_tour.py) compares 14 pairs at matched positions, sizes and headings. It reprojects 61 on-screen stitch centres into lossless samples and checks each against the old gold and its adjacent dark fold. All three knob centres stay in frame. SHA-256 agrees outside the padded ribbon rectangle for every pair, including the six fully clipped views where it covers the whole canvas. The archive keeps the sampled pixels and outside hashes. A fresh capture is needed to regenerate the outside hashes. The story photos also match in fixed central scene rectangles. Touch focus and the background around the panel can vary. All recorded heights match and the compass reads ↑ on both builds.

These checks cover the public approach from the south. They do not establish legibility at every distance, device pixel ratio or viewing angle. The reverse face requires separate views.

## Repeat

Use Python 3.10+ with Pillow from the repo root. The browser passes also need Playwright and Chrome. In the example, the two URLs serve the matching Rivetmark and Hemline packages. The seal step replaces this archive.

```sh
python -B game/qa/hemline_tour.py verify
python -B game/qa/hemline_tour.py http://127.0.0.1:5081 .local-check/hemline-tour/story-before
python -B game/qa/hemline_tour.py http://127.0.0.1:7274 .local-check/hemline-tour/story-after
python -B game/qa/hemline_tour.py seal .local-check/hemline-tour
```

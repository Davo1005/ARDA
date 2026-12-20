# Opal Viaduct · C3 at the edge of cover

During a [recorded shot](../routes/README.md), A3 aims at C8. Standing C3 takes the hit at tick 112. From A3 at 360 × 204, the narrow unsmoothed view has **one pixel** of C3 at the recorded aim. That reading occurred in both publications.

This follow-up moves only the replay camera in Twinfoil. Positions, pose, time and recorded hit stay fixed. The shifted pictures do not represent additional shots. Four A3 and C8 stance combinations, both assignments and 17 offsets give 136 images per setting. The probe checks C3 with and without the other players present, then measures the change on the visible part of C3 when the renderer hides C3.

| WebGL at 360 × 204 | Geometric pixels | Pixels with a colour change on C3 | Exactly one colour pixel |
|---|---:|---:|---:|
| Smoothing off | 1–5 | 1–5 | 26 / 136 |
| Smoothing on | 4–22 | 4–21 | 0 / 136 |

## A weak signal

Stand both A3 and C8 upright and turn the camera by −7/16 of a projected pixel. On both assignments the sole unsmoothed pixel changes by one level in its strongest channel. The A assignment [full room](narrow-standing-room.png) and [control without C3](narrow-standing-control.png) differ only at **(180, 102)** in top-left image coordinates. Each RGB channel changes by one level. The [smoothed room](smooth-standing-room.png) and [smoothed control](smooth-standing-control.png) differ at eight pixels. Neither result demonstrates that a player can identify the character.

The [centre](narrow-0.png) and [five-pixel sample](narrow--6.png) show the crouched pair looking along the same line. The [measurements](comparison.json) list offsets in order from −8/16 to +8/16. The [original samples](turns.json.gz) include mask and colour digests. Run `python -B game/qa/twinfoil_edge.py` with Python Playwright installed. To capture again, supply `--url http://127.0.0.1:5081` on this release with Chrome.

Next, follow the actual approach on either side of tick 112. Separate a persistent obstruction from a brief change as the camera moves. Compare a private background-only adjustment while retaining every recipient, stance, blocked shot and smoothing selection. No player setting or collision geometry changed here.

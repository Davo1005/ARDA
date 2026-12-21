# Cloudbell Conservatory · Reading the ration tanks

The gold markings show the last safe fill level. The growers could use three small cork floats to read the actual water level when the relay takes over. The private [browser study](../../../../qa/ripcord_float.py) attaches an ivory and red mark to each of the existing three blue waterlines on both sides. Each mark spans 121 mm on a 304 mm waterline. The highest float has only 4.5 mm of vertical clearance below the horizontal gold bar.

| Camera | Current | Trial |
|---|---|---|
| Glass dome | [Current](before-webgl-dome-1.webp) | [Trial](trial-webgl-dome-1.webp) |
| Narrow | [Current](before-narrow-dome-1.webp) | [Trial](trial-narrow-dome-1.webp) |
| Reverse 2× | [Current](before-webgl-rear-2.webp) | [Trial](trial-webgl-rear-2.webp) |
| Canvas | [Current](before-canvas-facing-1.webp) | [Trial](trial-canvas-facing-1.webp) |

[24 pairs](report.json) cover standing 1× and 2× views at Glass dome, two facing positions and Pressure spike. The 18 tank pairs change, and the six Pressure spike controls match. Each render repeated exactly. Only a private browser response changed. The trial has no production effect.

At 360 px the high float is close to the gold band. Compare a slimmer cork, test the crouched and occupied views, check the three level ticks, both teams, frame time and the story before selecting the design. Run `python -B game/qa/ripcord_float.py verify` offline. Supplying a Ripcord server URL instead of `verify` recreates the study with Chrome, Playwright and Pillow.

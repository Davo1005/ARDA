# Opal Viaduct · the watch lens

The old final scene says that the machine is following the kite. The red eye used to look the same after the answer. The pupil now moves towards the near spar, the ring turns gold, and three small reflections light in turn. The two pennants still indicate the route below. Only the successful answer triggers the sequence. The other attempts, wind vane and star puzzle are unchanged.

[Open the viewer](../index.html) and drag the time control. Its seven positions come from the 24 Hz game animation. Use the comparison line to check the spar, eye, pennants and bridge at the same moment. The viewer's 5× enlargement is separate from the two camera settings.

| Tick | Time in seconds | Event |
|---:|---:|---|
| 0 | 0.000 | The survey lens and kite match the last flight frame |
| 9 | 0.375 | First glint beside the eye |
| 14 | 0.583 | Central glint begins |
| 17 | 0.708 | Pupil settles |
| 19 | 0.792 | Last glint begins by the kite |
| 25 | 1.042 | Reflections fully open |
| 44 | 1.833 | Both pennants visible |
| 120 | 5.000 | Held frame and reduced-motion destination |

The [geometry sweep](../checks/regression.json) checked 121 instants each for launch, stall, soar and safe. All 484 active-room controls showed the same fixed 108 survey faces. In Explore the new safe effect adds at most six faces. It uses the published geometry of the bowed kite to place each reflection between the two moving objects. The new light stays clear of the star.

The [56 comparisons](comparison.json) use WebGL at 800 × 450, WebGL at 360 × 204 with smoothing off and on, and Canvas at 640 × 360. On each surface and zoom the very first picture matches. Every later checkpoint has a difference of at least 32 levels in one or more pixels. The terminal frame matches reduced motion and an elapsed time of nine seconds, byte for byte. On the narrow WebGL view at 1× the settled change covers 68 pixels without smoothing and 104 with smoothing. This is a desktop rendering check.

[Before](before-webgl-2-120.png) · [After](after-webgl-2-120.png) · [First glint](after-webgl-2-9.png) · [Narrow 1×](after-narrow-1-120.png) · [Full route](../tour/tour.json)

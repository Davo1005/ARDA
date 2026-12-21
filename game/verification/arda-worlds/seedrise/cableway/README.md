# Cableway · Returning the trolley

The trolley uses the same inspection restoration code as the bowl. The [paired runs](controls.json) matched on 33 controls in each of six conditions. These include both widths, the two WebGL motion settings and reduced motion on Canvas. The original scene returned after the rescue. All four saved WebGL postcards matched, including the camera and downloaded pixels. The Canvas driver checks the controls only. Twenty of 36 full-window captures matched byte for byte. The capture times and motion frames can vary.

| Safe landing | Touch 320 | Keyboard 1120 |
| --- | --- | --- |
| Reduced motion | [Postcard](webgl-320-still-postcard.png) | [Postcard](webgl-1120-still-postcard.png) |
| Motion | [Postcard](webgl-320-motion-postcard.png) | [Postcard](webgl-1120-motion-postcard.png) |

With [both builds](../README.md#repeat) running, execute the [tour driver](../../../../qa/haulback_tour_check.py) once per build. The final command replaces this local archive with the new measurements.

```powershell
python -B game/qa/haulback_tour_check.py http://127.0.0.1:5081 .local-check/seedrise-winch/haul-before
python -B game/qa/haulback_tour_check.py http://127.0.0.1:7288 .local-check/seedrise-winch/haul-after
python -B game/qa/seedrise_winch.py seal --folder .local-check/seedrise-winch
```

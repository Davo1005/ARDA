# Cerulean Lift · The clinic rope

This is a baseline for the next sector. In [Cerulean Lift](http://127.0.0.1:5081/?world=lisbon), choose **Carry supplies → Take stairs → Follow tiles → Hook sling**. Pull twice, lower twice, pull again and hand over the parcel. The AI keeps the lift locked throughout.

| Window | Hooked | Halfway | Landing | Delivery |
| --- | --- | --- | --- | --- |
| 320 × 568 | [Low](hook-320.jpg) | [Half](half-320.jpg) | [Top](top-320.jpg) | [Handed over](sent-320.jpg) |
| 1120 × 790 | [Low](hook-1120.jpg) | [Half](half-1120.jpg) | [Top](top-1120.jpg) | [Handed over](sent-1120.jpg) |

The current [Handline scene](../../handline/README.md) uses a fixed relief on the lintel. The clue icon moves the parcel 10 units per pull and moves the grip in the other direction. With reduced motion on the 320 px replay, the canvas hashes at halfway and at the landing matched on both ascents. The icon and text provided the change. The wider viewport had different canvas hashes. The camera stayed fixed at both widths.

For the next pass, test an actual hanging parcel under the pulley during this inspection. Match the three icon heights, reverse on Lower and remove the load at Hand over. Preserve the existing relief, the locked car, reduced motion, controls and saved camera. Check that the load can be followed at 320 px without reading the clue.

[Reference recording](route.json) · [Checker](../../../../qa/quillmark_lift.py)

Run `python -B game/qa/quillmark_lift.py verify` to check the eight reference photographs. For a new run use the server URL and an empty output folder. It runs the existing 27-visit journey, then a separate eight-step reduced-motion sequence, on keyboard and emulated touch.

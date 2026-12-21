# Saffron Tideworks · Follow the two bars

1. Choose **Explore Saffron Tideworks → Free the case**. Two pale bars on a frayed red tab match the marks on the parcel. The medics took the shipment off the automatic line.
2. Choose **Locker → Badge → Two → Middle → Vane → Unlatch**. From the other side the loose end points the opposite way. The claw marked by the left choice still holds its load.
3. Choose **Deliver case → Middle → Shutter → Sail** to reach the clinic. For the return choose **Signal → Two → Go dark**. Selecting a different crate or signal lets you retry.

| View | Hemline | Ripcord |
|---|---|---|
| Clinic | [Keyboard](before-clinic-1120.jpg) | [Keyboard](after-clinic-1120.jpg) |
| Clinic | [Touch](before-clinic-320.jpg) | [Touch](after-clinic-320.jpg) |
| Open latch | [Touch](before-latch-320.jpg) | [Touch](after-latch-320.jpg) |
| Night arrival | [Touch](before-return-320.jpg) | [Touch](after-return-320.jpg) |

The [paired record](tour.json) covers 35 route visits including 13 one-metre probes and 59 boat states including 30 on the night return per input per build. The tests use 1120 × 790 keyboard and 320 × 568 touch emulation with reduced motion for the boat. Camera positions, choice labels, clue text and frame sizes were compared. Each phone run downloaded two postcards and checked the embedded frame and caption. Compare [the clinic](after-postcard.png) with [home port](after-home.png). The [player ports](../live.json) repeated the sequence after deployment.

Use `python -B game/qa/ripcord_tour.py verify` from the repository root. For fresh evidence, run the [driver](../../../../qa/ripcord_tour.py) with each build URL followed by a scratch directory ending in `before` or `after`. Use Chrome, Playwright and Pillow. The optional `seal` command takes their parent folder and replaces the archived pairs.

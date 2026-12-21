# Glaze Circuit · Before the seeds

Open [Glaze Circuit](http://127.0.0.1:5081/?world=seoul) and choose **Mend the bowl**. Try **Take shard → Find gold** and **Find gold → Take shard**. Continue with **Check stamp → Fit leaves**. At **Seed tray** the badge shows the joined bowl and **Sow seeds** is still available, yet a fan of five leaves already rises from the rim. The next view, **Sprouting bowl**, shows the other face of the same planter.

| Step | Current story | Unchanged render | Fan hidden in test |
| --- | --- | --- | --- |
| Seed tray, before sowing | [320](goldleaf-320-repair.jpg) · [1120](goldleaf-1120-repair.jpg) | [Joined](installed-smooth-repair.webp) | [Bare](bare-smooth-repair.webp) |
| Sprouting bowl, after sowing | [320](goldleaf-320-grow.jpg) · [1120](goldleaf-1120-grow.jpg) | [Grown](installed-smooth-grow.webp) | [Bare](bare-smooth-grow.webp) |

The [two route records](study.json) include 18 visits each on keyboard and emulated touch. The [probe](../../../../qa/pinroll_bowl.py) omitted only the fan in a browser test on both sides. No Glaze Circuit source or atlas image changed. At the 288 × 140 diagnostic size the repair view lost 1,869 pixels at a difference of at least 32 in one colour channel. At 288 × 122 the grown view lost 366 such pixels. The two smaller captures use the recorded cameras with rounded test dimensions. WebGL 800 and Canvas 640 confirmed a visible difference in both views.

## Suggested next step

Use the joined bowl without its young shoots for the inspection between **Fit leaves** and **Sow seeds**. Reveal the existing fan after planting. Preserve the soil, jade inlay, gold repair, older leaves behind the bowl and the completed planter in ordinary play. Keep **Before**, **After**, reset, both collection orders, manual steps and camera returns. Compare normal and expanded views, postcards, the two team routes and all three atlas plates.

The [tour](../../../../work/full-game/PrismYard.Server/wwwroot/frontline-tour.js) already sets `repair` to `joined` or `grown`. Track that value through inspection, including manual steps and a postcard saved immediately on arrival. [fitSeedTray](../../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/seoul/seed-trays.js) builds four triangles per leaf on each side, 40 in all. The older 13 leaves in [the rack](../../../../work/full-game/PrismYard.Server/wwwroot/assets/frontline-art.js) reuse the same two materials. Filtering by colour would remove them too.

One option is to mark the fan faces while building the tray, then prepare a second copy of just that mesh in the inspection scene. [showExhibit](../../../../work/full-game/PrismYard.Server/wwwroot/exhibit-switch.js) updates both renderers. Switch only when the stage changes, restore the original on exit and measure the first frame on each transition. The shared combat scene must remain intact.

To verify the archive, run `python -B game/qa/pinroll_bowl.py verify`. Recreate the study in a separate checkout with Pinroll running using the following commands.

```powershell
python -B game/qa/goldleaf_tour_check.py http://127.0.0.1:5081 .local-check/bowl-tour
python -B game/qa/pinroll_bowl.py capture --url http://127.0.0.1:5081 --folder .local-check/bowl-tour
```

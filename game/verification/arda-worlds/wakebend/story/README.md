# Breakwater · Follow the sand

At the water point choose **Follow the sand**. Follow Transfer hose, Life ring locker, Tug reserve and Battery feed. Try Signal tug and Hook, then use Check locker to recover. The [route test](../../../../qa/sounding_tour_check.py) also visits the hoist, trap and pump before checking the water, stowing the flag and replaying the story.

The [comparison](tour.json) keeps 14 image pairs and two 19-visit loops. The 1120-pixel keyboard run and 320-pixel simulated touch run both kept the original camera angles. The [live checks](../live.json) replayed both zoom states after the server switch. Open the third tab of the [viewer](../index.html) to compare.

Run `python -B game/qa/tuglight_tour.py --out game/verification/arda-worlds/wakebend/story` at the root to verify every picture and both recorded routes.

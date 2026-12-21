# Saving on the first frame back

The [browser test](../../../../qa/waypane_cards.py) opens each of 24 sectors at 1120 × 790, enters a story and triggers **Return to start** and the save button in the same JavaScript task. It repeats at the other scale. An animation callback cannot fix the camera or resize the picture between the two clicks.

All 48 PNGs per release matched the canvas at save time. The initial pose, focus and selected zoom returned in every sector. Waypane showed the crew sign again on return. The sign remains outside the saved picture. On Kilnrest the image measured 1044 × 628. On Waypane it measures 1044 × 562 in 22 sectors and 1044 × 517 at Frostwheel and Opal Viaduct.

[Capture results](cards.json) include the badge text and paths read from the page, dimensions and PNG hashes. The [gallery](../index.html) retains 1× and 2× examples from Switchyard, Breakwater, Glaze Circuit and Rosevault. Compare [Glaze Circuit before](before-glaze-circuit-2.png) and [after](after-glaze-circuit-2.png).

Run `python -B game/qa/waypane_cards.py verify` offline from the repository root to check the records and the 16 retained PNGs. To capture again, use Playwright, Chrome with WebGL and Pillow. Serve Kilnrest and Waypane on separate ports and use a fresh scratch directory. Substitute the actual ports in these examples. The final command replaces the tracked evidence.

```powershell
python -B game/qa/waypane_cards.py before --url http://127.0.0.1:7303 --scratch .local-check/waypane-repeat-cards
python -B game/qa/waypane_cards.py after --url http://127.0.0.1:7304 --scratch .local-check/waypane-repeat-cards
python -B game/qa/waypane_cards.py seal --scratch .local-check/waypane-repeat-cards
```

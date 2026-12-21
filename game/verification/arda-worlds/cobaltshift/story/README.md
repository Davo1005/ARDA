# Kiln Arcade · Pass the splint

Choose **Explore Kiln Arcade → Pass the splint**. The first 2× view now shows a clinic splint, its two gold straps and three tags with one, two and three diamonds. Tap the selected 2× control for a wider view. The 1× pairs isolate the artwork at the same camera position. In the 2× pairs the story also changes from crouched to standing with a 0.31 m offset. The other camera positions and the 1× replay match across the two builds.

| Input | Opening 2× | Same pose 1× | Follow the delivery |
| --- | --- | --- | --- |
| 320 × 568 emulated touch | [Earlier](before-night-320.jpg) · [Now](after-night-320.jpg) | [Earlier](before-wide-320.jpg) · [Now](after-wide-320.jpg) | [Trolley](after-cart-320.jpg) · [Signal](after-signal-320.jpg) |
| 1120 × 790 keyboard | [Earlier](before-night-1120.jpg) · [Now](after-night-1120.jpg) | [Earlier](before-wide-1120.jpg) · [Now](after-wide-1120.jpg) | [Trolley](after-cart-1120.jpg) · [Signal](after-signal-1120.jpg) |

## What the player can see

The test projects six tag centres and two strap centres onto the public canvas and reads their RGB values before JPEG compression. The earlier build has pale material at the future tag locations wherever they are in frame. Both regular 2× openings originally cropped all eight points. All eight are now visible in the opening, in expanded view and at 1× on both screens.

| Canvas | Earlier centres in frame at 2× | Current gold centres at 2× | Centres in frame at 1×, both builds |
| --- | --- | --- | --- |
| 288 × 117 | 0 | 8 | 8 |
| 306 × 452 expanded | 8 | 8 | 8 |
| 1044 × 628 | 0 | 8 | 8 |
| 1106 × 732 expanded | 0 | 8 | 8 |

At 320 px the opening shows the diamonds at canvas columns 80, 120, 127, 157, 164 and 170 on rows 39–40. At 1× the same projected sites change from RGB (207, 194, 165) to (207, 150, 53). Both straps retain (207, 136, 24) on the splint and trolley. The signal probe measures the pale centre of the spark. The samples establish framing and colour. Physical phone readability remains untested.

## Route and evidence

Each build and input has 28 story observations and seven additional camera checks. The regular route tries Flame at the clay gate, Splint at firing and Clay bowl at cooling. Each reader shows a red cross. **Read tile** returns to the overview. The player answers Clay bowl, Flame and Splint respectively, then checks the trolley and signal. The test backtracks to the trolley and last reader and chooses **Start over**. A second route with reduced motion takes all three correct choices at 1× and uses **Replay**. **Return to start** restores the saved pose. The test also opens Casting queue and Trolley splint outside the story, exits and reopens Explore.

At each tile, a separate SoloCamera steps forward ten times at 60 Hz from the observed pose. The test requires more than 0.45 m clearance at the start and more than 0.25 m travel. Motion feedback settles for at least 680 ms. Reduced motion responds immediately. The comparison ignores elapsed animation times and checks the expected camera change separately.

[The record](tour.json) contains `builds.before` and `builds.after`, each ordered by keyboard then touch. Rows contain `visits` and `wide`, with camera positions, replies, walk results and pixel samples where applicable. The `photos` object stores SHA-256 digests for 30 pairs. The `matches` array includes the previous and current in-frame counts. The [driver](../../../../qa/cobaltshift_tour.py) reuses the [reader route](../../../../qa/slipmark_tour_check.py).

From the repository root, with Pillow and Playwright available, verify the archive offline. For a live check use Chrome and a scratch directory. Omit `--touch` to run the keyboard route. The live check leaves the archive untouched.

```sh
python -B game/qa/cobaltshift_tour.py verify
python -B game/qa/cobaltshift_tour.py live .local-check/cobaltshift-story/live-touch --url http://127.0.0.1:5081 --touch
```

To regenerate the archive, substitute the addresses of your Brineglass and Cobaltshift servers for OLD_URL and NEW_URL. Only `seal` writes the archive.

```sh
python -B game/qa/cobaltshift_tour.py OLD_URL .local-check/cobaltshift-story/final/story-before
python -B game/qa/cobaltshift_tour.py NEW_URL .local-check/cobaltshift-story/final/story-after
python -B game/qa/cobaltshift_tour.py seal .local-check/cobaltshift-story/final
```

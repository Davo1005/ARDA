# Bellflower · Last train to Rosevault

[Play through the photographs](index.html) · [Step through the reels](index.html#reply) · [Compare the cover](index.html#inspect) · [Explore all 24 worlds](index.html#routes) · [Reproduce the checks](../../../../context/TECHNICAL.md#bellflower-checks)

The AI has crossed the last train off the board. The porters still have a radio key and a hand punch. Read the clock, find the loose petal in the sorter and match the punched ticket to the keyway. Three lamps leave the call box on 04. A fourth pulse brings back 17.

![Ticket punch before and after, with the four-petal impression and the fourth perforation highlighted](art/webgl-ticket-2x.jpg)

## Try it in the game

Start [Rosevault](http://127.0.0.1:5081/?world=yerevan) and choose **Skip trailer → Explore world → Call train**. No account is needed. Keep 2× on for the engravings. Choose **Four → Four → Orange → Board → Call box**. Try **Send 3 → Turn → Turn** to see the AI side and the short pulse on the clock. Choose **Send 4 → 17** to bring the train home. **Reply** holds the final number and **Again** starts another round. **Return to start** restores the earlier camera.

![The call box after three pulses](reels/webgl-700.jpg)
![The porters receive the reply from train 17](reels/webgl-1800.jpg)

The call is local to Explore. It produces no sound. Reduced motion goes straight to the corresponding lamp and reel positions. The [two renderers](reels/reels.json) agree on the outcome. [Keyboard and touch runs](story/bellflower.json) exercise 30 links across 15 scenes, both zoom levels, retries and exits. [The route comparison](tours.json) includes 242 frames of the mechanism and retains the other 23 stories, both crossing approaches and the original inspection views. [All 24 story buttons](departures.json) opened the expected sector on the live local server and returned to the original view. The [offline check](gallery.json) covers the story, all 38 reel photographs, 264 art pairs and both approaches to all 24 worlds.

## What changed at the platform

The ticket punch at 89 and clock relay at 90 gained narrow metal edges at the height of a shot. The ticket, keyway, drum windows and lamp housings all fit inside the existing cover. The two meshes add 289 faces. The repairs keep the server layout, movement, damage and sight rules intact.

| Test | Rivet | Bellflower |
|---|---:|---:|
| Selected crossings with no matching surface | 14 of 32 | 0 of 32 |
| Punch crossings meeting its own mesh | 5,204 of 5,322 | 5,322 of 5,322 |
| Relay crossings meeting its own mesh | 7,956 of 8,644 | 8,644 of 8,644 |
| Clear lines with both players moving | 32,128 | 32,128 |
| Clear lines with the first arrival held | 32,146 | 32,146 |
| Draws across five station views | 645 | 645 |
| Submitted vertices across those views | 2,828,634 | 2,844,780 |

[Native tests](native/bellflower-navigation.json) traced 55,376 chest-height segments per movement policy across 128 assignments. Of the 806 crossings that missed their own surface, 422 already intersected something else. At C3/A1 the relay stops tick 45, then the shot clears by 0.8611 mm horizontally at 46. The punch stops tick 54 and clears again at 97. At C5/A3 the corner clears by 1.8244 mm at 149. Both destination assignments agree.

[Visibility checks](motion/bellflower-sight.json) found no disappearing or newly visible rivals in 3,768 paired readings. Some silhouettes became slightly smaller. In the separate [WebGL and Canvas comparisons](art/bellflower.json), open shots lost at most five and two pixels respectively, including equipment and shadows. An occupied room can still hide a hit behind a teammate. Removing that teammate in a diagnostic camera restored all 84 previously hidden readings at 640 pixels. All 244 recorded recipient frames matched.

The [16-player replay](art-replay.json) preserved actor IDs and depth masks at all 12 selected timestamps. Median frame time across repeated timestamps moved from 2.35 to 2.40 ms and p95 from 3.45 to 3.60 ms on this machine. See the [batching control](performance.json) and [five static views](views.json). Concurrent local runs limit timing comparisons. Touch testing used browser emulation. Physical phone performance and first-glimpse readability remain unverified.

## Routes and follow-up

The [station walk](walk/walk.json), [panels](panels/panels.json), [journal](receipt.json), [22 guides](walks.json) and [286 directed paths](paths.json) retain their stops. The [24-world navigation check](nav.json) and [route checks](routes.json) accompany 3,456 matched races. Both teams reached each story view in both stances. The native report includes 416 doorway returns, 96 shelter returns, bot travel in four live rooms per build and 92,160 moving sight samples. [Audio](audio.json) starts with ambience and footsteps off and retains each player’s settings.

Check [the next panel](native/next-panel.json) at block 93. The independent 1,026-segment visibility pass found two remaining blocked shots without a visible surface, both at C5/A3 tick 109. The broader sweep counted 38 such segments on 93. Keep the approaches at ticks 109 and 130, and check the elevated contacts on 86 separately.

[The recorded positions](post/post.json) include both destinations, both renderers and both cameras. For the next build preserve the first open frame as well as the two stopped shots. These are reference photographs from Bellflower.

| Camera | Tick 108 · Open | Tick 109 · Stops at 93 | Tick 110 · Stops at 93 |
|---|---|---|---|
| Cyan 5 | [Approach](post/webgl-ab-c5-108.jpg) | [First contact](post/webgl-ab-c5-109.jpg) | [Behind cover](post/webgl-ab-c5-110.jpg) |
| Amber 3 | [Approach](post/webgl-ab-a3-108.jpg) | [First contact](post/webgl-ab-a3-109.jpg) | [Behind cover](post/webgl-ab-a3-110.jpg) |

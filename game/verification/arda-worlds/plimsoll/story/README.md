# Plimsoll · Opening the roof

At Cloudbell Conservatory choose **Free the vent → Wall → Gate → Two → Dials → Blue → Wheel**. The graph records two tests. The hand identifies the blue dial. At the wheel choose **Two** to revisit the tanks. Compare [Ripcord](before-pair-320.jpg) with [Plimsoll](after-pair-320.jpg). The floats belong to the water, so the wheel is still the place to count spokes. Use **Retry → Three → Wind** for the [first flight](after-wing-1120.jpg).

Choose **Pump air**, press **Pump** three times, then **Lock**. Compare [the fern before](before-bloom-320.jpg) and [after](after-bloom-320.jpg). [The saved postcard](after-postcard.png) uses the game frame.

[The tour](tour.json) records 53 vent stops including wrong choices, reversals, exits, replays and 34 movement checks per input and build. Only the magnified Glass dome retry changes height and stance. The pumps retain their 25 states, four rapid presses, cameras and frame dimensions. Both 320 px runs matched the fresh air postcard to the live game frame. The 34 photo pairs cover 12 vent stops and five pump views with keyboard and simulated touch.

From the repository root, run `python -B game/qa/plimsoll_tour.py verify` to check the archive. To repeat in Chrome pass a game URL and an empty output directory in place of `verify`. [Deployment results](../live.json) cover touch on 5081 and keyboard on 5080.

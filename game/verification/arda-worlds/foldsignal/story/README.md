# Foldsignal · What the crew remembers

The crew log remembers six actions. On the next visit to an old decision, each tick identifies the most recent use of that option at that step on that branch. This check follows the [Echofoil fifth decisions](../../echofoil/story/outcomes.json) until the tick disappears and the player can try the same button again.

## Reproduce an expiry

In Cloudbell Conservatory choose **Pump air**, then **Bleed** four times. Choose **Pump** three times, **Lock**, **Again**, then **Bleed**. Open the field journal under All and read the list from 11 back to 6. Close it and choose **Bleed** once more. Number 6 has fallen off the list. **Pump** loses its tick and **Bleed** gains one. Choosing **Pump** now raises the pressure to 1/5.

| At the same decision | Action 6 remembered | Action 6 expired |
| --- | --- | --- |
| Cloudbell Conservatory, pressure 0/5 | [11 · Pump](bleed-recalled.jpg) | [12 · Bleed](bleed-expired.jpg) |
| Opal Viaduct, South span | [10 · Again](span-recalled.jpg) | [12 · Replay](span-expired.jpg) |

The 28 immediate repeats and 19 replay endings overlap on eight paths. We followed all 39 unique paths through action 13. Each route returned to the same source without reusing the sixth choice. That choice was still marked at action 11 in 36 cases and at action 10 in three cases with a two-step return. All 39 lost the mark by action 12. Choosing the same button at 13 reached its original destination. A separate Opal trip switched from Fly signal into Light span. The Cloudbell pressure check reached 5/5, tested a further pump, locked at 5, 4 and 3, then replayed and bled to zero.

## Timed arrivals

The journal remained open during both moving scenes. The existing entry changed its destination without consuming another number. With reduced motion the completed name appeared immediately.

| Scene | Numbered actions | Final view |
| --- | --- | --- |
| Kestrel Cableway | 14 · Winch in, 15 · Replay | [Safe landing](safe-landing.jpg) |
| Ink Junction | 9 · Pull, 10 · Again | [Sunbird print](sunbird.jpg) |

## Test scope

- Each build and renderer covered 60 trips in 24 worlds. The other 17 worlds each crossed their first eviction on action 7. Each pass checked 684 story button activations, 328 marks and 308 journal snapshots, plus the moving arrivals. Return to start restored the north-facing entrance and cleared the history.
- WebGL used Chrome touch emulation with normal motion. We checked 99 panels at both 559 × 320 and 560 × 320, including the change from the lower-right tick to the centred tick. Canvas used focused keyboard buttons and Enter at 1120 × 720 with reduced motion. The 44 px target check applies to touch. Ink Junction intentionally crops its wide press canvas inside the frame. We check its centre, controls and clue. Physical device performance and screen reader output were outside this pass.
- Foldsignal R1 covered the eight worlds with the long runs. The only subsequent map change was the depth of Coil Market’s bridge artwork. R3 covered all remaining 16, including Coil Market. Echofoil supplied the earlier measurements. All six images show Foldsignal.
- [Paths](paths.json) lists the actions and expected expiry points. [Report](report.json) records counts and SHA-256 digests. [Observations](observations.json.gz) contains the rendered steps, labels, journal entries, camera states and layout checks.

## Run from the repository root

Use Python, Pillow, Playwright and Chrome. Replace the example URLs with the published Echofoil and Foldsignal sites. Use a fresh scratch folder when changing builds.

```sh
python -B game/qa/foldsignal_story.py before --mode webgl --url http://127.0.0.1:5081
python -B game/qa/foldsignal_story.py before --mode canvas --url http://127.0.0.1:5081
python -B game/qa/foldsignal_story.py after --mode webgl --url http://127.0.0.1:7343
python -B game/qa/foldsignal_story.py after --mode canvas --url http://127.0.0.1:7343
python -B game/qa/foldsignal_story_check.py archive --out .local-check/foldsignal-story/rebuilt
python -B game/qa/foldsignal_story_check.py verify
```

The final command verifies the committed measurements offline. With `game/qa` on Python’s module path, `foldsignal_story_check.live(url, folder, mode='webgl')` plays the Cloudbell expiry and Coil Market retry on a running build.

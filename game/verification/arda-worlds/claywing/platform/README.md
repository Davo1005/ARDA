# Rosevault · first platform cabinet

Standing on the starting line at x −2 with W held gives a clear passage. At x −1.974 the same heading catches on the near corner of the cabinet, before the clock arrow. The narrow margin applies on the way back as well. The [48 offset tests](../routes/README.md) match in Goldfold and Claywing.

| View | Standing | Crouched |
|---|---|---|
| Start of Station walk | [Start](start.webp) | [Start](start-low.webp) |
| 100 mm right of the line | [Approach](inward.webp) | [Approach](inward-low.webp) |
| Just before contact | [Corner](corner.webp) | [Corner](corner-low.webp) |
| Step 420 mm west | [West](west.webp) | [West](west-low.webp) |
| Pass the cabinet | [Side](past.webp) | [Side](past-low.webp) |
| Return at x −2 | [Back](back.webp) | [Back](back-low.webp) |
| Return further west | [Clearance](reverse.webp) | [Clearance](reverse-low.webp) |
| Look at the relay | [Relay](relay.webp) | [Relay](relay-low.webp) |

The west face of block 92 lies at x −1.525. With a 450 mm player radius its tangent is x −1.975. That leaves 25 mm at x −2. The probes passed at +25 mm and stopped at +26 mm at both 30 and 60 Hz. At x −2.42 the same calculation gives 445 mm of space on the cabinet side.

**Next step.** Inspect the approach in motion. Test a small brass marking that guides manual walkers west of the corner from either end, respecting the station art, current cover, start and signed route. Repeat the probes, survey and an unguided controller run before accepting the change.

[Survey data](survey.json) includes the light projection used by both editions and the 16 latest WebGL photo hashes. The first image matches the original start camera of the [main comparison](../views/comparison.json) in the new build.

```powershell
python -B game/qa/claywing_platform.py http://127.0.0.1:7101 http://127.0.0.1:7143 .local-check/platform-review
```

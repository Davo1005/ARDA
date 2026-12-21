# Glaze Circuit · Claylight resource checks

The [paired measurements](checks.json) compare Goldrim on local port 5081 with Claylight on 7298. The same bowl can be repaired, planted, reopened and visited after a renderer failure. The leaf shadows, crew appearance and both tray states match the released images.

## Sampled sunlight and geometry

| Measurement | Goldrim | Claylight |
|---|---:|---:|
| Static sunlight samples during a tray bake | 97,980 | 65,066 |
| Bytes in the saved sunlight mask | 12,248 | 8,136 |
| Canvas returns reusing the same prepared mesh | 0 of 6 | 6 of 6 |
| WebGL reopens without large uploads or texture changes | 4 of 4 | 4 of 4 |

Adjacent triangles of a face share two corners. Each corner now needs only one lighting sample per face. A separate replay counted every access to the saved bits, verified the word order and reproduced every component of the original vertex array. This saves 32,914 lighting queries per cold bake and 4,112 bytes per saved mask. The shade value is unchanged.

The [checker](../../../../qa/claylight_glaze.py) also built the planted and joined scenes independently, without the inspection shortcut. SHA-256 matched for all vertex and normal bytes. The 67 material batches, light direction and crew data matched as well. The planted geometry holds 181,959 vertices in 8,006,196 bytes. Removing the five shoots leaves 181,839 vertices in 8,000,916 bytes. Both results match the [earlier independent builds](../../raincurl/glaze/checks.json).

## Image checks

Each publication passed 144 regular views and eight recovery or invalidation frames against the [Seedrise references](../../seedrise/views/). These cover both sides of the tray, two zoom levels, three view directions, WebGL, smoothed small screens and Canvas.

A separate Chrome session with WebGL disabled drew the same 24 Canvas poses across two visits. Each visit switched from planted to joined, back to planted, then repeated both changes. Every return reused the expected preparation in Claylight. The runs, face colours, orientations and face materials belonged to the selected state. All 120 regular comparisons plus five re-entry and invalidation checks matched the decoded RGB references. Canvas can start with procedural tiles before the surface atlas arrives. The first frame was compared between builds separately. It also matched.

## Storage and recovery

* Each of eight Canvas switches discarded the old renderer, drawing surface, image and five working buffers. Forced garbage collection cleared all 75 observed weak references after each Claylight visit, including the preparation map and both geometry pairs. Repeated references can point to the same preparation.
* The lighting mask survives a normal inspection close for the same scene. A changed map revision, a different world and entering combat each invalidated the mask. Both rendering paths recovered after a simulated opening failure.
* Each renderer completed four normal public close cycles, including two closes from the bare tray, plus one recovery close. WebGL reused its two world buffer handles on ordinary switches. On returning or closing from the bare tray, the planted vertex and normal storage replaced the joined data. Twelve scene textures remained valid through four same-scene reopens. Context loss invalidated the original handles. Restoration created valid replacements of the expected sizes.
* The browser checks measure reachable JavaScript objects and WebGL bindings. They cannot establish when a graphics driver physically frees memory. Performance timing was handled separately.

## Reproduction

Use Chrome with Python, Playwright and Pillow from the repository root. Serve each publication at the supplied URL for its own capture. The captures can run separately. The comparison reads the scratch files. The offline check reads the committed report and original images.

```powershell
python -B game/qa/claylight_glaze.py before --url http://127.0.0.1:5081
python -B game/qa/claylight_glaze.py after --url http://127.0.0.1:7298
python -B game/qa/claylight_glaze.py compare
python -B game/qa/claylight_glaze.py verify
```

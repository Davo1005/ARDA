# Tideglass Works · Check seals

Private browser trial. Tuglight keeps the original middle flask.

| Camera | Tow complete | Check seals in Tuglight | Trial after Check seals |
|---|---|---|---|
| Desktop | [Float](../ferry/1120-arrived.png) | [Dark brass](../ferry/1120-safe.png) | [Lit brass](1120.png) |
| Touch | [Float](../ferry/320-arrived.png) | [Dark brass](../ferry/320-safe.png) | [Lit brass](320.png) |

The [public route](../ferry/README.md) uses a travel value of 1 both when the pair docks and when the player checks the seals. The two arrivals have bright gold drops. The drop on the original middle flask stays in shadow. The crew's plate above the gate shows three gold drops.

The [browser trial](../../../../qa/tuglight_seal.py) distinguishes the actual safe step and places wax and a reflection on the middle seal using the original die and gate scale. Only that tab receives two modified responses. The ready and docked PNGs still match the originals on both screens. At 2× the [change](study.json) covers 358 desktop pixels and 29 touch pixels. Of those, 322 and 18 respectively differ by at least 64 intensity levels in one channel. These counts alone cannot establish recognition.

For the next review, keep the middle flask dark until the check, even when reduced motion skips towing. Test both zooms, the original sling and seal edge, both renderers, postcards, replay and active matches. Check the cost, both teams and all original routes before release.

```powershell
python -B game/qa/tuglight_seal.py
python -B game/qa/tuglight_seal.py --url http://127.0.0.1:5081 --out .local-check/tuglight-seal
```

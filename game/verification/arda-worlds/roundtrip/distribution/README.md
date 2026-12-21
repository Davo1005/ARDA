# ARDA · Roundtrip on Windows

This [game commit](https://github.com/Davo1005/ARDA/commit/73da42a9c464a7933ef0f96e6d2851e69acedca0) passed a clean export, restore from local packs, .NET 10.0.302 publication, extraction and startup. [Archive record](verification.json) · [Restore rehearsal](upgrade.json) · [Outstanding public distribution checks](permissions.md)

| Local build | Result |
| --- | --- |
| ZIP | `ARDA-local-web-73da42a9c464.zip` · 84,114,072 bytes |
| SHA-256 | `f1d0a0ba6b1b89dd89268a6c422c0502e8f6a0ca66f0f792771349c070268764` |
| Files | 3,123 including 936 pairs of gzip and Brotli assets |
| HTTP | 1,243 originals identical to the source, 24 map revisions and five web mode listings |
| Required to run | Windows with ASP.NET Core Runtime 10 |

The .NET SDK emitted a workload verification notice. Restore and build succeeded. A fresh package can have a different hash. The ZIP uses the commit as SourceRevisionId and omits debug symbols. Its assembly digest is recorded separately from the development build. The web project has no conventional unit-test suite. See the [native and browser checks](../README.md).

Run `python -I -B game/qa/roundtrip_smoke.py --archive PATH/ARDA-local-web-73da42a9c464.zip` in the updated checkout to check the original ZIP. Omit the optional archive argument to compare the recorded checks with the checkout alone.

## Play or restore

Extract the entire ZIP into a new folder. Run **Start-ARDA.cmd**, leave the console open and use [the local lobby](http://127.0.0.1:5083/). Sign in again after changing versions. A new machine starts with an independent profile store. Use the local mailbox when registering. Never upload the local data or this internal ZIP to public hosting.

The launcher keeps data in `%LOCALAPPDATA%/ARDA/portable-web`. Stop the launcher before taking a backup. Preserve both versions separately. To roll back, stop the new launcher, set the new data aside and restore the complete previous backup alongside the previous installation. Newer progress remains with the newer data.

The [Windows rehearsal](../../../../qa/trigger_upgrade.py) used disposable data. One verified account survived the move from Trigger to Roundtrip. Two reconnects, including a reload interruption, passed. Restoring the previous profile and signing back in succeeded. The backup and both installation trees remained unchanged. No Linux or physical handset test was performed.

## Multiplayer on the extracted files

The [five 8v8 trials](zip-wire.json) on the extracted ZIP covered Casual and Gun Game on Coil Market, Zone Control on Opal Viaduct and Cinder Library and Relay Run on Opal Viaduct. Each trial had 15 compression-capable connections and one plain connection. All five delivered the same state sequence to all 16 seats in each room. All 240 requested shots arrived in order. Each team marker reached eight teammates. Separate [native tests](modes.md) covered scoring, winning and restarting objective modes. [Ranked 5v5](../ranked/README.md) was checked on the development build.

An earlier probe on a busy desktop counted 96 states on some seats and 97 on others. A pending periodic tick can be replaced by a newer one in [PlayerOutbox](../../../../work/full-game/PrismYard.Server/Player.cs). The cause of that single difference was not traced. The updated tool preserves the exact-stream result and the per-seat counts. It also checks each of the 48 shot transitions byte for byte, both boundary frames and ordered inclusion of every received frame in the longest stream. The clean rerun logged 94 or 95 shared states per room with no differences within a room. Continue to monitor under heavier load and on the host.

Use Python with Playwright, Chrome, psutil and websockets 15.0.1. The verification record must be adjacent to its original local ZIP.

```text
python -B game/qa/roundtrip_zip_wire.py PATH/verification.json zip-wire.json
```

## Internal film review

All three trailers remain in this private preview. The [isolated rehearsal](../../../../qa/roundtrip_no_film.py) exported the commit into a throwaway directory. Before compilation it excluded the MP4s, trailer script, stylesheet, opening dialog and replay control. [Results](no-film.json) show 1,238 served assets and 20 HTTP 404 responses for direct, versioned and precompressed URLs. Chrome registered a local profile, opened the lobby and reloaded with no trailer requests. The temporary build was discarded. This addresses only the opening. Resolve [the remaining evidence](permissions.md) and verify the final host including any cache before public delivery.

Run the following from a checkout containing the QA scripts with Chrome, Playwright and the .NET 10 SDK.

```text
python -B game/qa/roundtrip_no_film.py 73da42a9c464a7933ef0f96e6d2851e69acedca0 no-film.json
```

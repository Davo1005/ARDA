# ARDA · Public distribution evidence

**P0 open · 21 December 2026**. The repository records local testing and founder intent. This review found no public distribution decision tied to this build. This is an evidence inventory only. No external terms, services or credentials were checked.

All 1,243 original static files in the Roundtrip R2 build matched source by path and SHA-256. Below, server paths start at `game/work/full-game/PrismYard.Server/` and asset paths at its `wwwroot/assets/`. The [release plan](../../../../../tasks/engineering/release-dec24.md) assigns the decision to CO and Legal.

## Review the opening first

`arda/trailer.js` loads `arda/trailer/arda-last-hope.mp4`. Its SHA-256 begins `f700b6d02da7`, matching the **private viewing copy** in [Studio’s credits](../../../../../tasks/commercial/evidence/ARDA-TRAILER-NEW/last-hope-review/footage-and-sound.md). The edit uses *Tears of Steel*, John Owens/VOA railway footage, RDNE Stock project and Coverr. The [source review](../../../../../legal/design-references-review.md) records four missing external originals and an unresolved review of recognizable performers in promotion. The [voice ledger](../../../../../tasks/commercial/evidence/ARDA-TRAILER-NEW/yerevan-full-v1/voice-sources.json) identifies Piper, Kristin and John.

Studio and Legal should document intended markets, web playback and promotional uses separately, including performer permissions, voice terms, footage attribution and approved credits. All three MP4 hashes match [the trailer record](../../../../../tasks/commercial/ARDA-TRAILER-01.md). Include the older `arda-intro-v2.mp4` and `arda-yerevan-opening-v1.mp4` in the decision. If any cut stays private, exclude its bytes from the public build and test startup, replay and direct file URLs. `Program.cs` serves static files before authentication.

## Remaining checks

| Area | Repository evidence | Check before public delivery |
| --- | --- | --- |
| Title and names | [GAME-LEGAL-05](../../../../../tasks/company/GAME-LEGAL-05.md) covers local ARDA branding. `sector-profiles.js` lists the 24 public sectors. | Record target territories and the title, wordmark, map and product-name review, including names embedded in art. |
| Equipment and shop | `DeviceCatalog.cs`, `loadout/ui/device-tiles.js` and `arda/devices/catalog.js` preserve 17 firearms and four knives, including M4A4, AWP and AK-47 labels. `Economy/AuthoredFinishes.cs` lists 210 distinct finishes. `Economy/EconomyCatalog.cs` adds Ember, Tide and Aurora. | [GAME-LEGAL-03](../../../../../tasks/company/GAME-LEGAL-03.md) records internal source checks. Recover its missing `legal/evidence/arda-finish-source-inventory.md`. Match current models, finishes, icons, retained legacy devices and names to creator grants. Check account data and shop/Pass claims against production settings. [The economy review](../../../../../legal/economy-review.md) covers local trials. |
| Visuals and fonts | 320 image files plus scripted scenes. [City drafts](../../../../../context/city-drafts/manifest.json) and the source review document selected works. `wwwroot/yard.css` names local font stacks. No bundled fonts or font loaders were found. | Restore missing horizon originals referenced by the Yerevan and Rio source cards. Reconcile later sector art and model sources. Check lettering baked into the logo and film independently. |
| Sound | `audio/kiln-arcade/cues.json` and `audio/long-emitter/cues.json` match eight distinct WAVs. Five more sit under `worlds/`. | Recover the referenced `art/audio/render-kiln-cues.mjs` and `render-long-emitter-cues.mjs`. Confirm sources for the five world recordings, procedural cues and score. |
| Game and package | [Earlier provenance](../../../../../legal/next-playable-provenance.md) covers a 20-file internal build. No root game license or package-wide notice was found. | Identify the publishing entity, contributor permissions, third-party notices and player terms for web access and downloadable copies. Record the decision against the frozen commit, manifest and package digest. |

# ARDA · December 21 Windows preview

The [playable commit](https://github.com/Davo1005/ARDA/commit/c9571fc47b1c7fef0da65c798db52fdbbd99593e) was pushed to `origin/main`. The [verification record](verification.json) identifies the exact local archive tested. Its digest is specific to these build bytes. A fresh build can have a different digest.

* File **ARDA-local-web-c9571fc47b1c.zip**, 84,111,091 bytes
* SHA-256 `a7f61b6406bff58357e9988c8b695109f9492b0fdfd7f78478a5da600f84c647`
* Windows, .NET SDK 10.0.302, ASP.NET Core Runtime 10 required to play
* 3,123 packaged files, 936 pairs of gzip and Brotli assets, 1,243 original files checked over HTTP, 24 arena revisions and five advertised web modes
* The SDK reported a workload verification notice. Restore from local packs, compilation, packaging, extraction and play all succeeded. The web server project contains no standard unit-test suite. The [native game and browser checks](../README.md) supply the gameplay results.

## Play

Extract the entire archive to a new folder. Run **Start-ARDA.cmd** and leave its console open. Visit [the local game](http://127.0.0.1:5083/). The package uses its own account folder at `%LOCALAPPDATA%/ARDA/portable-web`. A new PC starts with its own local accounts. Use the local mailbox during registration. Never distribute the account directory.

**When switching versions, sign in again.** In the [upgrade and restore test](upgrade.json), the same verified test profile survived the move from Foldsignal to Trigger and the rollback. The session required a new sign-in in each direction. The updated package passed a pair of in-game reconnects, including an interrupted reload. Both installation trees and the backup remained byte-identical.

Stop the launcher before copying account data. To roll back, stop the new version, keep its data separately, restore the complete previous profile backup and use the previous folder. Any changes after the backup stay with the newer data. This rehearsal used disposable Windows data. Linux and the public hosting path remain unverified.

## Reproduce

Run the commands from the latest checkout. Each package verification writes an archive and a separate `verification.json` in a new directory. Use those two paths as the first two arguments to the Windows [upgrade test](../../../../qa/trigger_upgrade.py). It needs Chrome, Python Playwright, psutil and a free port 5083. Use only trusted packages produced locally from these commits.

```powershell
python -I -B game/qa/verify_web_package.py --commit 3cb10deecb0993e67f330b302c88f5c42e9f33cc --checkpoint foldsignal
python -I -B game/qa/verify_web_package.py --commit c9571fc47b1c7fef0da65c798db52fdbbd99593e --checkpoint trigger
python -B game/qa/trigger_upgrade.py $previousReport $currentReport .local-check/upgrade.json
```

The ZIP stays outside Git. The [release checklist](../../../../../tasks/engineering/release-dec24.md) records the external hosting and acceptance work. Do not deploy a launcher configured for loopback mail.

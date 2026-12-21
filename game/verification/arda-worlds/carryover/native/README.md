# Ranked replay and Pass recovery · 21 December 2026

[Results](results.json) · [Internal archive](../../dispatchcheck/package/verification.json) · [Runner](../../../../qa/carryover_native.py) · [Native checks](../../../../qa/CarryoverChecks/Program.cs)

Five separate .NET processes load the verified server assembly. Each opens the same temporary SQLite databases with ten synthetic Ranked seats and one unused reserve account. Exit codes 41 and 42 mark intentional stops between commits. The runner inspects both stores read-only after each process and checks SQLite integrity, match history and account balances.

| Process | Check | Result |
|---|---|---|
| Rating | Cyan wins. Stop after Ranked commits. | Five ratings of 1020 and five of 980. One pending delivery. Zero XP. |
| Credit | Replay the result. Stop after Pass commits, before acknowledging it. | One pending delivery. Each participant has 25 XP. |
| Replay | Recover the pending award. Race two completions and two delivery callbacks on an Amber win. | Two distinct results. All ten return to 1000 with 50 XP and no pending awards. |
| Reward | Complete a draw and a Cyan win. Race two claims per participant. | Each reaches 100 XP and gets one free item and one receipt. The reserve remains at 1000 with zero XP. |
| Restart | Retry the first match with a reordered roster, reject a replacement, repeat completion with a conflicting winner and claim again. | The original result holds. Four history rows, ten items and ten receipts remain. Latest ratings and Pass state are unchanged. |

Two independent runs produced identical reports. The offline verifier rejected 42 altered reports, including changes to both digests and each recorded field.

This exercises the native services and recovery callback on Windows. It uses simulated process interruptions, isolated storage and no network. It does not measure a host outage or the background timer.

Check the committed report offline with Python 3.10+.

~~~powershell
python -I -B game/qa/carryover_native.py
~~~

For a fresh run use the .NET 10 SDK and the trusted internal archive folder containing the ZIP and its original verification.json. The runner checks the manifest before launching any assembly and keeps the synthetic accounts and receipts in temporary storage.

~~~powershell
python -I -B game/qa/carryover_native.py --archive ../ARDA-Verified-6a44cd7/internal-server --report .local-check/carry-native/results.json
~~~

# ARDA

Local multiplayer web game. This snapshot includes the 66-second Last Hope opening, ten city maps, thirteen archive maps and the furnished Yerevan courtyard house.

## Run on Windows

Install the .NET 10 SDK. From the repository root, run the following command in PowerShell.

```powershell
dotnet run --project game/work/full-game/PrismYard.Server -- --urls http://127.0.0.1:5080
```

Open [the lobby](http://127.0.0.1:5080/). Local registration uses the test mailbox by default.

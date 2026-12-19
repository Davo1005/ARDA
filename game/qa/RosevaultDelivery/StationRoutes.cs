using PrismYard.Server;

if (args.Length != 3)
    throw new ArgumentException("Pass the publication, signed return report and deck track file.");
string publication = Path.GetFullPath(args[0]);
await RosevaultReturn.Write(publication, args[1]);
var rosevault = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("yerevan");
await OpeningRaces.WriteStepTracks(rosevault, args[2]);

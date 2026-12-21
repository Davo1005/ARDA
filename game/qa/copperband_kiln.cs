using PrismYard.Server;
using System.Text.Json;

internal static partial class OpeningRaces
{
    public static async Task MeasureFold(string before,string scratch)
    {
        string web=Path.Combine(before,"wwwroot");
        var original=new WorldCatalog(web).Get("kiln-arcade");
        var front=original.Frontline!;
        var deck=front.WalkSurfaces.Single(s=>s.StartY>0 && s.StartY==s.EndY);
        WorldSpawn[] Spawns(string team)=>Enumerable.Range(0,8).Select(i=>{
            var p=original.Spawn(team,i);
            return new WorldSpawn(p.X,p.Z,p.Yaw);
        }).ToArray();
        var sides=new[]{Spawns("cyan"),Spawns("amber")};
        var blocks=original.Blocks.Take(original.Blocks.Count-front.Cover.Count()).ToList();
        var surfaces=original.WalkSurfaces.Take(original.WalkSurfaces.Count-front.WalkSurfaces.Count()).ToList();
        var reference=new Dictionary<(int slot,bool a),List<BotPoint>>();
        var geometries=JsonSerializer.Deserialize<double[][]>(File.ReadAllBytes(Path.Combine(scratch,"grid.json")))!;
        using var output=new StreamWriter(Path.Combine(scratch,"sweep.jsonl"));
        foreach(var bounds in geometries)
        {
            var world=original;
            if(bounds.Length>0)
            {
                var (x,z,w,d)=(bounds[0],bounds[1],bounds[2],bounds[3]);
                world=new WorldDefinition(web,original.Key,original.Name,original.MapId,original.HalfSize,
                    [..blocks,new ArenaBlock(x,z,w,d,1.85)],sides[0],sides[1],null,surfaces,original.Rooms,front);
            }
            var mesh=await BotNavigationMesh.Load(world);
            var laps=new List<object>();
            foreach(int slot in (bounds.Length>0 && bounds[1]<-15 && bounds[1]>-18?new[]{4,7}:Enumerable.Range(0,16)))
            foreach(bool a in new[]{true,false})
            {
                var r=new Racer(world,deck,slot>=8?"amber":"cyan",slot%8,a);
                var positions=new List<BotPoint>();
                for(int tick=1;tick<=1700 && r.Entered==null;tick++)
                {
                    r.Move(world,mesh,deck,tick);
                    positions.Add(BotPoint.At(r.Body));
                }
                if(world==original) reference[(slot,a)]=positions;
                var old=reference[(slot,a)];
                int first=Enumerable.Range(0,Math.Min(old.Count,positions.Count)).Where(i=>old[i]!=positions[i]).Select(i=>i+1).FirstOrDefault();
                laps.Add(new{seat=slot+1,a,ticks=r.Entered,first,contacts=r.Body.WallContactSequence,
                    prev=first==0?null:(BotPoint?)old[first-1],now=first==0?null:(BotPoint?)positions[first-1]});
            }
            JsonElement? auxiliary=null;
            if(bounds.Length==0 || bounds[1]>-15 || bounds[1]<=-18)
            {
                string tmp=Path.Combine(scratch,"aux.json");
                await Opening.Access(before,tmp,world);
                auxiliary=JsonDocument.Parse(File.ReadAllBytes(tmp)).RootElement.GetProperty("runs").Clone();
            }
            output.WriteLine(JsonSerializer.Serialize(new{bounds,laps,auxiliary},new JsonSerializerOptions(JsonSerializerDefaults.Web)));
            output.Flush();
        }
    }
}

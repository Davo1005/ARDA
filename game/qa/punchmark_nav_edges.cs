using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if (args is not [var game,var file]) throw new ArgumentException("Expected game and output file");
var catalog=new WorldCatalog(Path.Combine(game,"wwwroot"));
var server=Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(Path.Combine(game,"PrismYard.Server.dll"))));
if(server!=Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(typeof(Arena).Assembly.Location))))
    throw new InvalidDataException("The sweep probe loaded the wrong server.");
var maps=new List<object>();
// Sample exact boundary doubles and their immediate neighbours on each side.
static double[] Crossings(double center,double half)
{
    double left=center-half,right=center+half;
    return [center,Math.BitDecrement(left),left,Math.BitIncrement(left),
                   Math.BitDecrement(right),right,Math.BitIncrement(right)];
}
foreach (var w in catalog.Worlds)
{
    using var ms=new MemoryStream();
    using var data=new BinaryWriter(ms);
    int height=0,ground=0,stop=0,drop=0,axis=0,clipped=0;
    foreach (bool x in new[]{false,true})
    {
        double Ground(double pos,double across) => x?w.GroundHeight(pos,across):w.GroundHeight(across,pos);
        void TryAxis(double start,double end,double across,double feet)
        {
            var result=Arena.SweepPlayerAxis(start,end,across,x,w,feet);
            data.Write(x);data.Write(start);data.Write(end);data.Write(across);data.Write(feet);data.Write(result);
            axis++;
            if(result!=end)clipped++;
        }
        foreach(var s in w.WalkSurfaces)
        {
            var mid=x?s.X:s.Z;
            var half=(x?s.Width:s.Depth)/2;
            foreach(var cross in Crossings(x?s.Z:s.X,(x?s.Depth:s.Width)/2))
            {
                foreach(var pos in Crossings(mid,half))
                {
                    data.Write(x);data.Write(pos);data.Write(cross);data.Write(Ground(pos,cross));
                    height++;
                }
                foreach(var side in new[]{-1,1})
                foreach(var travel in new[]{-1,1})
                {
                    var edge=mid+side*half;
                    var start=edge-.55*travel;
                    var feet=Ground(start,cross);
                    foreach(var end in new[]{start,edge-.2*travel,edge,edge+.2*travel})
                    {
                        var result=w.SweepGround(start,end,cross,x,feet,out var fell);
                        data.Write(result);data.Write(fell);
                        ground++;
                        if(result!=end)stop++;
                        if(fell)drop++;
                        TryAxis(start,end,cross,feet);
                    }
                }
            }
        }
        foreach(var b in w.Blocks)
        foreach(var side in new[]{-1,1})
        foreach(var cross in Crossings(x?b.Z:b.X,(x?b.D:b.W)/2+Arena.PlayerRadius))
        {
            double edge=(x?b.X:b.Z)+side*((x?b.W:b.D)/2+Arena.PlayerRadius);
            var start=edge+.15*side;
            foreach(var feet in new[]{Ground(start,cross),Math.BitDecrement(b.H),b.H})
                TryAxis(start,edge-.15*side,cross,feet);
        }
    }
    var digest=Convert.ToHexStringLower(SHA256.HashData(ms.GetBuffer().AsSpan(0,(int)ms.Length)));
    maps.Add(new{w.Key,w.MapRevision,surfaces=w.WalkSurfaces.Count,blocks=w.Blocks.Count,
        height,ground,stop,drop,axis,clipped,digest});
}
File.WriteAllText(file,JsonSerializer.Serialize(new{server,maps},new JsonSerializerOptions(JsonSerializerDefaults.Web)));

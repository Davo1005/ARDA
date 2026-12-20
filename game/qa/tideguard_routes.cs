// Additional cases use the same Trace and published room as the original probes.
// Grid poses are exact and legal. The room trials retain real movement error.
for(int i=-50;i<=6000;i++){
    double z=-24+i/1000d;
    Trace("west:"+i,new(-22.2,z),new(-19,z));
    if(world.CanOccupy(-16,z))Trace("east:"+i,new(-16,z),new(-19,z));
}
for(int i=1000;i<=4700;i++){
    double x=-14.2-i/1000d;
    Trace("market:"+i,new(-13.2,-7.1),new(x,-8.9));
}
Check(skipped.Count==0,"bad fine pose");
string[] characters=["fitter","signal","wayfinder"];
foreach(string c in characters)
foreach(string a in characters){
    cModel=c;aModel=a;
    Trace("quay-rail",new(-22.2,-23.4),new(-19,-23.4),true);
    Trace("market-rail",new(-13.2,-7.1),new(-16.8,-8.9),true);
    Trace("lane-window",new(-15.45,-13.55),new(-11.8,-13.55),true);
}
File.WriteAllText(args[1],JsonSerializer.Serialize(rays,opts));
Console.WriteLine($"Native grid / room controls: {rays.Count}");

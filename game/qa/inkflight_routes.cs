// Inserted into a scratch copy of Nutfall's room driver by inkflight_routes.py.
// Heights, rim positions and material depths remain unchanged from Nutfall.
ArenaBlock End(int index,int mm){
    var b=plates[index];
    var sign=index is 0 or 1 or 3?-1:1;
    return b with {W=mm/1000d,X=b.X+sign*(mm/1000d-b.W)/2};
}
ArenaBlock[] Six(int west111,int east108=349)=>[End(0,199),End(1,west111),End(2,199),End(3,49),End(4,east108),End(5,24)];
var fit=End(4,349);
var startMesh=await BotNavigationMesh.Load(original);
var masks=new Dictionary<int,int[]>();
var specs=new Dictionary<string,ArenaBlock[]>{
    ["base"]=[],["108-east-fit"]=[fit],["111-west"]=[plates[1]],["six-fit"]=Six(24),
    ["pair24"]=[fit,End(1,24)],["pair25"]=[fit,End(1,25)],["pair26"]=[fit,End(1,26)],
    ["pair120"]=[fit,plates[1]],["six25"]=Six(25),["six26"]=Six(26),["six120"]=Six(120),
    ["limit108"]=Six(24,350),["past108"]=Six(24,351),
    ["doubleLimit"]=Six(25,350),["doublePast"]=Six(26,351),
    ["fullEnds"]=[plates[0],plates[1],plates[2],plates[3],fit,plates[5]]
};
foreach(var (variant,add) in specs){
    var w=variant=="base"?original:Trial(add,false);
// END LAYOUTS

[UnsafeAccessor(UnsafeAccessorKind.Field,Name="edges")]
static extern ref byte[] Links(BotNavigationMesh m);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="narrow")]
static extern ref byte[] Slim(BotNavigationMesh m);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="width")]
static extern ref int Width(BotNavigationMesh m);

object Topology(BotNavigationMesh trial){
    int size=Width(startMesh);
    var old=Links(startMesh);var live=Links(trial);
    var before=Slim(startMesh);var after=Slim(trial);
    var edits=new Dictionary<int,int[]>();
    Check(size==Width(trial)&&old.Length==live.Length,"grid dimensions");
    for(int i=0;i<old.Length;i++){
        if(old[i]==live[i]&&before[i]==after[i])continue;
        masks[i]=[old[i],before[i]];
        edits[i]=[live[i],after[i]];
    }
    return new{size,edits};
}

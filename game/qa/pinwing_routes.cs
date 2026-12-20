// Insert into a private copy of the Nutfall driver. Keep both plate widths fixed.
// At each depth align with the south end, centre and north end of the parent cover.
var east=End(4,349);
var west=End(1,25);
var specs=new Dictionary<string,ArenaBlock[]>{
    ["base"]=[],["pair25"]=[east,west],["six25"]=Six(25)
};
ArenaBlock Slice(ArenaBlock plate,int parent,int depth,int alignment){
    var block=original.Blocks[parent];
    double d=depth/1000d;
    Check(d<=block.D && Math.Abs(plate.X-block.X)-(block.W+plate.W)/2 < 1e-9,"attached");
    return plate with{Z=block.Z+alignment*(block.D-d)/2,D=d};
}
var eastAll=Slice(east,108,750,0);
var westAll=Slice(west,111,650,0);
specs["full"]=[eastAll,westAll];
specs["fullSix"]=[End(0,199),westAll,End(2,199),End(3,49),eastAll,End(5,24)];
foreach(int id in new[]{111,108}){
    int cap=id==111?650:750;
    specs[$"{id}_full"]=id==111?[east,westAll]:[eastAll,west];
    foreach(int d in new[]{10,100,250,500,cap-1}){
        foreach(int side in new[]{-1,0,1}){
            if(d==100 && side==(id==111?1:-1))continue; // pair25
            var end=id==111?Slice(west,id,d,side):Slice(east,id,d,side);
            specs[$"{id}_{d}_{side}"]=id==111?[east,end]:[end,west];
        }
    }
}
var startMesh=await BotNavigationMesh.Load(original);
var masks=new Dictionary<int,int[]>();
foreach(var (variant,add) in specs){
    var w=variant=="base"?original:Trial(add,false);
    var rows=new Dictionary<string,object>();
    foreach(var name in tests.EnumerateObject().Select(e=>e.Name).Concat(["c8/a1","c8/a8"])){
        var pair=name.Split('/');
        bool recorded=tests.TryGetProperty(name,out var data);
        double yaw=recorded?data.GetProperty("edge/0").GetProperty("yaw").GetDouble():0;

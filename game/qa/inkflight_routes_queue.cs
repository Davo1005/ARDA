// Scratch only. Run four queue combinations on the same 48 linked starts.
var variant=Trial([fit,End(1,26)],false);
var trial=await BotNavigationMesh.Load(variant);
var before=Links(startMesh);var after=Links(trial);
var width=Width(startMesh);
Check(Width(trial)==width&&Slim(startMesh).SequenceEqual(Slim(trial)),"narrow unchanged");
var ends=new BotPoint[]{new(-3.5,-.625),new(-3.5,.625),new(48.75,-5.05)};
var result=new Dictionary<string,object>();
foreach(string team in new[]{"cyan","amber"})for(int slot=0;slot<8;slot++)
foreach(var goal in ends){
    var player=new Player("Rider",team,slot:slot);player.Respawn(original);
    var p=BotPoint.At(player);
    var orig=startMesh.Plan(p,goal,new HashSet<int>());
    var last=trial.Plan(p,goal,new HashSet<int>());
    Check(orig[0]==last[0]&&orig[^1]==last[^1],"anchors");
    var label=goal.X>0?"door":goal.Z<0?"a":"b";
    var id=Id(player)+"/"+label;
    var ol=Find(before,before);
    var re=Find(after,after);
    Check(ol.SequenceEqual(orig)&&re.SequenceEqual(last),"actual planner "+id);
    result[id]=new{basePath=ol,removedEdges=Find(after,before),neighbourCosts=Find(before,after),both=re};
    List<int> Find(byte[] edges, byte[] penalties){
        // Reproduce the published planner for these normal, unoccupied and unavoided starts.
        var offset=new[]{1,width,-1,-width};
        var slim=Slim(startMesh);
        int start=orig[0],finish=orig[^1];
        var cost=new int[edges.Length];var parent=new int[edges.Length];
        Array.Fill(cost,int.MaxValue);cost[start]=0;
        var queue=new PriorityQueue<int,int>();queue.Enqueue(start,0);
        while(queue.TryDequeue(out var cur,out _)){
            if(cur==finish){
                var path=new List<int>{finish};
                while(cur!=start){cur=parent[cur];path.Add(cur);}
                path.Reverse();
                return path;
            }
            for(int d=0;d<4;d++){
                if((edges[cur]&(1<<d))==0)continue;
                int next=cur+offset[d];
                int score=cost[cur]+10+(penalties[next]==15?0:3)+((slim[cur]&(1<<d))==0?0:26);
                if(score>=cost[next])continue;
                cost[next]=score;parent[next]=cur;
                int h=Math.Abs(next%width-finish%width)+Math.Abs(next/width-finish/width);
                queue.Enqueue(next,score+h*10);
            }
        }
        throw new InvalidDataException("missing path "+id);
    }
}
File.WriteAllText(args[1],JsonSerializer.Serialize(new{server,original.MapRevision,width,result},options));

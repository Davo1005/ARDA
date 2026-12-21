"""Probe Amber 3 offsets in disposable stationary rooms. Leave the published maps intact."""
from argparse import ArgumentParser
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

qa=Path(__file__).resolve().parent
p=qa/'BotNavigationChecks'
evidence=qa.parent/'verification/arda-worlds/raincurl/openings/offsets.json'


def write(path,text):
    path.write_text(text,encoding='utf8')


def prepare(t,new):

    cs=(p/'BotNavigationChecks.csproj').read_text(encoding='utf8').replace('<ProjectReference Include="../../work/full-game/PrismYard.Server/PrismYard.Server.csproj" />',f'<FrameworkReference Include="Microsoft.AspNetCore.App" /><Reference Include="PrismYard.Server"><HintPath>{(new/"PrismYard.Server.dll").resolve()}</HintPath></Reference>')
    write(t/'BotNavigationChecks.csproj',cs);shutil.copyfile(p/'RoomDamageReplay.cs',t/'RoomDamageReplay.cs')
    s=(p/'RosevaultRoomDamage.cs').read_text(encoding='utf8')
    s=s.replace("private static string Capture(string publication)","private static string Capture(string publication,double delta)").replace("var actor = room[pose.Source];","""if(delta>0){
                var seat=room["a3"];
                seat.MoveByDevice(Math.PI/2,delta,world);
                if(!seat.Grounded || !world.CanOccupy(seat.X,seat.Z) || Math.Abs(seat.X-(-1.5+delta))>1e-7 || Math.Abs(seat.Z-12)>1e-7)throw new Exception("position");
            }
            var actor = room[pose.Source];""").replace('blocker.MoveByDevice(Math.PI / 2, 1.0, world);','blocker.MoveByDevice(Math.PI / 2, 1.0-delta, world);').replace('x + 1)', 'x + 1-delta)')
    s=s.rstrip()[:-1]+"""
    public static void Main(string[] argv) {
        Hit[]? original=null;
        var rows=new List<object>();
        foreach(var mm in new int[]{0,350,380,390,395,397,398,400,410,425,450,500,600}){
            var e=JsonSerializer.Deserialize<Edition>(Capture(argv[0],mm/1000.0))!;
            var d=e.Damage;
            original??=d;
            var r=new {mm,centre=d.Count(h=>Offsets[h.AimIndex]==0 && h.Pose.InterceptorState=="uniform"),focal=e.Intercepts.Count(h=>h.ActualVictim!=null),total=d.Length,added=d.Except(original).Count(),sample=d.Except(original).Take(2)};
            rows.Add(r);
            Console.WriteLine($"{mm} mm, {r.centre} uniform centre hits, {r.focal} focal hits, {r.added} additional or transferred outcomes");
        }
        File.WriteAllText(argv[1],JsonSerializer.Serialize(rows,Format));
    }
}
"""
    assert s.count('if(delta>0)')==2 and '1.0-delta' in s and 'x + 1-delta' in s
    write(t/'RosevaultRoomDamage.cs',s)
    subprocess.run(['dotnet','run','--project',str(t),'-c','Release','--',str(new.resolve()),str((t/'results.json').resolve())],check=True)

if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('publication',type=Path)
    args=ap.parse_args()
    with TemporaryDirectory() as path:
        folder=Path(path)
        prepare(folder,args.publication.resolve())
        actual=json.loads((folder/'results.json').read_bytes())
        if actual!=json.loads(evidence.read_bytes()):
            raise SystemExit('Rosevault offset outcomes changed. Review against the recorded build.')
        print('Reproduced all 13 configurations.')

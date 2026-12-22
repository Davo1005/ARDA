"""Compare the packaged Melbourne movement integrator with a sparse 92 ms contact sample."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import ceil, cos, hypot, sin, sqrt
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lightpass_brake as light

OLD = 'db2c95b49d92d2157580ed929c55f5ff50e84c88fce747871e9a98aa94262bd4'
COLUMNS = ['elapsedUs','xUm','zUm','contactSequence','touchingWall','vxUmPerSec','vzUmPerSec']
PROJECT = """<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <OutputType>Exe</OutputType>
    <AssemblyName>BotNavigationChecks</AssemblyName>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>
  <ItemGroup>
    <Reference Include="PrismYard.Server"><HintPath>$(GameDir)/PrismYard.Server.dll</HintPath></Reference>
    <FrameworkReference Include="Microsoft.AspNetCore.App"/>
  </ItemGroup>
</Project>"""

# These are direct calls on a fresh server Player, including actual sweeps,
# velocity, stance and wall contact. No replacement world or test colliders.
NATIVE = r"""
using System.Text.Json;
using PrismYard.Server;
using System.Globalization;
CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
var world=new WorldCatalog(args[0]).Get("melbourne");
var prefix=JsonSerializer.Deserialize<double[]>(args[1])!;
int um(double n)=>(int)Math.Round(n*1e6);
var bounds=world.Blocks.Select(b=>new int[]{
    um(b.X-b.W/2-Arena.PlayerRadius), um(b.X+b.W/2+Arena.PlayerRadius),
    um(b.Z-b.D/2-Arena.PlayerRadius), um(b.Z+b.D/2+Arena.PlayerRadius)
}).Single(b=>b[0]==7350000 && b[2]==-22935000);

int[] capture(Player p, double elapsed){
    if(!p.Grounded||!p.Sprinting||p.Loadout.ActiveSlot!=35||p.Loadout.MoveScale!=1.18||
       !world.CanOccupy(p.X,p.Z))throw new Exception("Unexpected movement state");
    return [um(elapsed),um(p.X),um(p.Z),p.WallContactSequence,
        Arena.TouchesWall(p.X,p.Z,world,feetY:p.Y)?1:0,
        um(p.WalkVelocity.X),um(p.WalkVelocity.Z)];
}
Player fresh(List<int[]> history=null){
    var p=new Player("Runner","cyan",slot:6);
    p.Respawn(world);
    p.Loadout.Equip(35);
    p.SetMovementInput(1,0,p.Yaw,false,true);
    if(p.X!=8||p.Z!=-24||p.Yaw!=-.47||p.WallContactSequence!=0)throw new Exception("Wrong seat");
    double previous=0;
    foreach(var t in prefix){
        if(t<=previous||t-previous>.1)throw new Exception("Invalid starting interval");
        p.Move(t-previous,world);
        history?.Add(capture(p,t));
        previous=t;
    }
    return p;
}

object replay(int durationUs, int hz){
    var p=fresh();
    var rows=new List<int[]>{capture(p,0)};
    var elapsed=0d;
    var total=durationUs/1e6;
    while(total-elapsed>1e-12){
        var dt=Math.Min(total-elapsed,1d/hz);
        p.Move(dt,world);
        elapsed+=dt;
        rows.Add(capture(p,elapsed));
    }
    return new {durationUs,hz,rows};
}
var lead=new List<int[]>();
var single=fresh(lead);
single.Move(.092,world);
var direct=capture(single,.092);
var matrix=new List<object>();
foreach(var duration in new[]{91001,92000,92999}){
    foreach(var hz in new[]{60,120,1000})matrix.Add(replay(duration,hz));
}
Console.WriteLine(JsonSerializer.Serialize(new {revision=world.MapRevision,bounds,lead,direct,matrix}));
"""


def native(game, old):
    # The four positions preceding the gap are on the unconstrained sprint
    # ramp. Their elapsed times are estimates, not recovered server logs.
    prefix = [sqrt(hypot(f[4]-8000000,f[5]+24000000)/1e6/light.brake.RAMP)
              for f in old['frames'][2:6]]
    with TemporaryDirectory() as scratch:
        work = Path(scratch)
        (work/'Replay.csproj').write_text(PROJECT,encoding='utf8')
        (work/'Program.cs').write_text(NATIVE,encoding='utf8')
        subprocess.run(['dotnet','build','Replay.csproj','-c','Release','-o','out',
                        '-v:q',f'-p:GameDir={game}'],check=True,cwd=work)
        dll = 'PrismYard.Server.dll'
        assert (work/'out'/dll).read_bytes()==(game/dll).read_bytes()
        result = subprocess.check_output(['dotnet','out/BotNavigationChecks.dll',
                                          game/'wwwroot',json.dumps(prefix)],cwd=work)
    sample = json.loads(result)
    print('Native bounds',sample['bounds'],'lead',sample['lead'],'direct',sample['direct'],flush=True)
    for item in sample['matrix']:
        rows = item['rows']
        print(item['durationUs'],item['hz'],next((r for r in rows if r[3]),None),rows[-1],flush=True)
    return sample


def run(game, receipt):
    old = json.loads((light.brake.course.ROOT/'lightpass/brake-loaded.json').read_bytes())['rows'][11]
    assert sha256((game/'PrismYard.Server.dll').read_bytes()).hexdigest()==receipt['serverSha256']
    replay = native(game, old)
    data = light.run(game,receipt)
    data.update(history=old,native=replay,nativeColumns=COLUMNS)
    return data


def check_history(old):
    key = sha256(json.dumps(old,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    assert key == OLD and old['mode']=='confirmed'
    # The historical exact-position assertion must still fail. The sampled
    # coordinate is not rewritten or used as a substitute for the collision.
    try:
        light.brake.check_row(old,old['revision'])
    except AssertionError:
        pass
    else:
        raise AssertionError('Historical miss is no longer detected')
    points = old['frames']
    before, after = points[5:7]
    assert before[0] == 274 and after[0] == 366 and before[6:8] == [0,1] and after[6:8] == [1,1]
    assert before[4:6] == [7690176,-23390070] and after[4:6] == [7335483,-22934623]
    assert all(not (7350000<f[4]<9400000 and -22935000<f[5]<-21315000) for f in points)
    return before, after


def check_path(item, lead, bounds):
    left, right, plane, back = bounds
    duration,hz,rows = item['durationUs'],item['hz'],item['rows']
    assert len(rows) == 1+ceil(duration*hz/1e6)
    assert rows[0] == [0,*lead[-1][1:]]
    first = None
    for i,r in enumerate(rows):
        elapsed,x,z,count,wall,vx,vz = r
        assert elapsed == min(duration,round(i*1e6/hz))
        assert not (left < x < right and plane < z < back)
        assert wall == int(left<=x<=right and z==plane)
        if wall:
            assert count == 1
        if count and first is None:
            assert wall == 1 and left<x<right and vz==0
            first = r
        assert count == int(first is not None)
        if not i:
            continue
        _,px,pz,_,_,pvx,pvz = rows[i-1]
        dt = min(i/hz,duration/1e6)-(i-1)/hz
        assert x < px and z >= pz
        # Sweep X then Z. A later sample can pass the front plane only
        # outside the left edge, after the counter has already advanced.
        if z > plane:
            assert x < left and count == 1
        # On this path the wall takes only the Z component. Velocity is
        # reported before the knife's 1.18 movement multiplier.
        assert abs(x-px-(pvx+vx)*.59*dt) < 2
        if not wall:
            assert abs(z-pz-(pvz+vz)*.59*dt) < 2
        else:
            assert vz==0 and pz<=plane
    assert first and rows[-1][3:5] == [1,0]
    assert rows[-1][1] < left and rows[-1][2] > plane
    return first


def verify(data,folder):
    """Recheck real deliveries and the native reference independently, offline."""
    if not __debug__:
        raise RuntimeError('Enable assertions')
    current = light.verify(data,folder)
    old,native = data['history'],data['native']
    before, after = check_history(old)
    assert data['nativeColumns'] == COLUMNS and native['revision'] == data['revision']
    assert native['bounds'] == [7350000,9400000,-22935000,-21315000]
    lead = native['lead']
    assert len(lead)==4
    starts = []
    for row, frame in zip(lead,old['frames'][2:6]):
        t = sqrt(light.brake.travel(frame)/1e6/light.brake.RAMP)
        assert row[:5] == [round(t*1e6),*frame[4:6],0,0]
        starts.append(frame[0]-1000*t)
        assert row[5:] == [round(30*t*1e6*f(-.47)) for f in (sin,cos)]
    # All four positions must support one acceleration start between
    # the last still and first sprint samples at millisecond resolution.
    assert max(starts)-min(starts) < 1
    assert old['frames'][1][0] < min(starts) <= max(starts) < old['frames'][2][0]
    matrix = native['matrix']
    assert [(m['durationUs'],m['hz']) for m in matrix] == [
        (n,h) for n in (91001,92000,92999) for h in (60,120,1000)]
    contacts = [check_path(m,lead,native['bounds']) for m in matrix]
    assert [row[0] for row in contacts] == [66667,66667,64000]*3
    assert matrix[3]['rows'][-1] == native['direct']
    # This is a reconstruction, not a recovered packet. The two real
    # millisecond timestamps do not give all intervening simulation steps.
    direct = native['direct']
    error = round(hypot(direct[1]-after[4],direct[2]-after[5]))
    assert error <= 2000
    return dict(live=current,gapMs=after[0]-before[0],recordedBeyondEndUm=7350000-after[4],
                recordedPastPlaneUm=after[5]+22935000,nativeRuns=len(matrix),
                nativeContactUs=contacts[3][0],contactUm=contacts[3][1:3],
                fineContactUs=contacts[5][0],replayErrorUm=error,
                nativeSamples=sum(len(m['rows']) for m in matrix))



if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    for arg in ('game','receipt','out'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use a new directory outside the game with assertions enabled.')
    args.out.mkdir(parents=True)
    data = run(args.game.resolve(), json.loads(args.receipt.read_bytes()))
    (args.out/'summary.json').write_bytes((json.dumps(data, separators=(',',':'))+'\n').encode())

    print(verify(data,args.out))

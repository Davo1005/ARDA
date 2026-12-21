"""Reproduce early Rosevault occupancy and pursuit on three published builds."""
from argparse import ArgumentParser
import collections
from hashlib import sha256
import json
import math
from pathlib import Path
import shutil
import subprocess


QA = Path(__file__).resolve().parent
ROOT = QA.parents[1]
ARCHIVE = ROOT / 'game/verification/arda-worlds'
VERIFIED = ARCHIVE / 'goldrim/rose'
BOT = QA / 'BotNavigationChecks'


def check(condition,message):
    if not condition:
        raise ValueError(message)


def run(*args):
    subprocess.run(args,cwd=ROOT,check=True)


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def capture(folder,pub,prior=None):
    folder.mkdir(exist_ok=True,parents=True)
    project = folder / 'rose.csproj'
    project.write_text((QA/'RosevaultStep/Step.csproj').read_text(encoding='utf8'),encoding='utf8')
    (folder/'Rose.cs').write_text(PROBE,encoding='utf8')
    shutil.copyfile(QA/'SwitchyardStep/DeckTracks.cs',folder/'DeckTracks.cs')
    for driver in ('RoomDamageReplay.cs','OpeningRaces.cs'):
        shutil.copyfile(BOT/driver,folder/driver)
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj','-o',folder/'bin',
        f'-p:GameDir={pub}','-v:q')
    run('dotnet',folder/'bin/BotNavigationChecks.dll',pub,folder,*([prior/'movement.json'] if prior else []))


PROBE = r"""
using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

string web = Path.Combine(args[0],"wwwroot");
string server = RoomDamageReplay.ServerHash(args[0]);
var world = new WorldCatalog(web).Get("yerevan");
var mesh = await BotNavigationMesh.Load(world);
var output = args[1];
var cfg = new JsonSerializerOptions(JsonSerializerDefaults.Web);
var starts = OpeningRaces.Steps(world,mesh);
await OpeningRaces.WriteStepTracks(world,Path.Combine(output,"tracks.json"));
var pursuit = new Dictionary<string, object>();
var cross = new Dictionary<string, object>();
var earlier = args.Length > 2 ? JsonDocument.Parse(File.ReadAllBytes(args[2])) : null;
var reported = new Dictionary<string, object>();
var empty = new HashSet<int>();
var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY == s.EndY);
var centre = new BotPoint(deck.X,deck.Z);
foreach(int slot in new[]{2,6})
foreach(int policy in earlier == null ? new[]{0} : new[]{0,1,2})
{
    var key = $"c{slot+1}";
    var prior = earlier?.RootElement.GetProperty("pursuit").GetProperty(key);
    var runner = new Player("Runner","amber",slot:slot);
    var chase = new Player("Pursuit","cyan",slot:slot);
    runner.Respawn(world);
    chase.Respawn(world);
    var route = new BotRoute();
    var pursuitPath = new BotRoute();
    var frames = new List<object>();
    double[] Point(Player p) => [p.X,p.Y,p.Z];
    int oldRunnerSeen=-1, oldChaserSeen=-1;
    for(int tick=0;tick<(policy==0 ? 3600 : 400);tick++)
    {
        var now = TimeSpan.FromSeconds(tick/60d);
        object? Step(Player actor,BotRoute path,BotPoint goal)
        {
            object? plan=null;
            bool need=path.NeedsPlan(now,goal);
            if(actor==chase && policy!=0 && (policy==2 || tick<=52))
                need=tick<prior!.Value.GetArrayLength() && prior.Value[tick].GetProperty("chasePlan").ValueKind!=JsonValueKind.Null;
            if(need)
            {
                path.Plan(mesh,BotPoint.At(actor),goal,empty,now);
                plan = new {goal,cells=path.Cells.ToArray(),route=path.Cells.Select(k=>mesh.Point(k)).ToArray()};
            }
            path.Steer(actor,mesh,now,null);
            actor.Move(1d/60,world);
            if(!actor.Grounded || !world.CanOccupy(actor.X,actor.Z)) throw new InvalidDataException("Invalid footing.");
            return plan;
        }
        var runPlan = Step(runner,route,centre);
        var chasePlan = Step(chase,pursuitPath,BotPoint.At(runner));
        var sees = mesh.Visible(BotPoint.At(chase),BotPoint.At(runner));
        if(policy==0 && prior.HasValue && tick<prior.Value.GetArrayLength()){
            var row=prior.Value[tick];
            BotPoint Get(string p)=>new(row.GetProperty(p)[0].GetDouble(),row.GetProperty(p)[2].GetDouble());
            if(oldRunnerSeen<0 && mesh.Visible(BotPoint.At(chase),Get("run"))) oldRunnerSeen=tick;
            if(oldChaserSeen<0 && mesh.Visible(Get("hunt"),BotPoint.At(runner))) oldChaserSeen=tick;
        }
        frames.Add(new{tick,run=Point(runner),hunt=Point(chase),runPlan,chasePlan,sees});
        if(route.Arrived && pursuitPath.Arrived && !pursuitPath.NeedsPlan(now,BotPoint.At(runner))) break;
    }
    if(policy==0) {
        pursuit.Add(key,frames);
        if(earlier!=null) cross.Add(key,new{oldRunnerSeen,oldChaserSeen});
    }
    else reported.Add(key+"-"+policy,frames);
}
File.WriteAllText(Path.Combine(output,"movement.json"),JsonSerializer.Serialize(new{server,world.MapRevision,starts,pursuit,cross,reported},cfg));

internal static partial class OpeningRaces
{
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="forward")] private static extern ref double Forward(Player p);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="strafe")] private static extern ref double Strafe(Player p);

    internal static Dictionary<string,object> Steps(WorldDefinition world,BotNavigationMesh mesh)
    {
        var deck = world.Frontline!.WalkSurfaces.Single(s=>s.StartY>0 && s.StartY==s.EndY);
        var result = new Dictionary<string,object>();
        foreach (string source in new[]{"c1","c5"})
        foreach (bool cyanA in new[]{true,false})
        {
            string[] ids = [source,"a3","a7"];
            var racers = ids.Select(id=>new Racer(world,deck,id[0]=='c'?"cyan":"amber",id[1]-'1',
                                                 id[0]=='c'?cyanA:!cyanA)).ToArray();
            var tape = new List<double[][]>();
            var rows = new List<object>();
            for(int tick=0;tick<=60;tick++)
            {
                if(tick>0)
                {
                    foreach(var p in racers) p.Move(world,mesh,deck,tick);
                    tape.Add(racers.Select(p=>new[]{Forward(p.Body),Strafe(p.Body),p.Body.Yaw}).ToArray());
                }
                var fixtures = new List<object>();
                for(int mask=0;mask<8;mask++)
                {
                    var room = new StationaryDamageRoom(world,_=>"fitter");
                    for(int i=0;i<3;i++)
                    {
                        if((mask&(1<<i))==0) continue;
                        var body = room[ids[i]];
                        foreach(var commands in tape)
                        {
                            var move = commands[i];
                            body.SetInput(move[0],move[1],move[2]);
                            body.Move(1d/60,world);
                        }
                        if(BotPoint.At(body)!=BotPoint.At(racers[i].Body) || body.Y!=racers[i].Body.Y)
                            throw new InvalidDataException("Room and racer diverged.");
                    }
                    var c=room[source]; var a=room["a7"]; var by=room["a3"];
                    var yaw=Math.Atan2(a.X-c.X,a.Z-c.Z);
                    var marginMm=1000*(c.X+(a.X-c.X)*(10.525-c.Z)/(a.Z-c.Z)+1.548);
                    var fwd=room.FireAt(c,yaw,false);
                    var rev=room.FireAt(a,Math.Atan2(c.X-a.X,c.Z-a.Z),false);
                    var aim3=room.FireAt(c,Math.Atan2(by.X-c.X,by.Z-c.Z),false);
                    fixtures.Add(new{fwd,rev,aim3,marginMm});
                }
                rows.Add(new{tick,positions=racers.Select(p=>new[]{p.Body.X,p.Body.Y,p.Body.Z}).ToArray(),fixtures});
            }
            result.Add(source+(cyanA?"-A":"-B"),rows);
        }
        return result;
    }
}
"""


def preview(pub,trial,shape):
    # Copy only native map inputs into the non-served trial directory.
    assets = trial/'wwwroot/assets'
    trial.mkdir(parents=True)
    shutil.copyfile(pub/'PrismYard.Server.dll',trial/'PrismYard.Server.dll')
    shutil.copytree(pub/'wwwroot',trial/'wwwroot',ignore=shutil.ignore_patterns('*.br','*.gz'))
    path = assets/'frontlines.json'
    data = read(path)
    panel = next(p for p in data['yerevan']['cover'] if p['x']==.601 and p['z']==10.2)
    if shape=='seat':
        path = assets/'maps/yerevan.json'
        data = read(path)
        data['spawns']['amber'][6]['x'] = -1.455
    elif shape=='cap':
        # Same extreme x and z as the full-width control. The extra box
        # abuts the existing panel along the west 119 mm of the back face.
        data['yerevan']['cover'].append(dict(x=-1.489,z=10.555,w=.120,d=.060,h=panel['h']))
    else:
        panel.update(x=.6005,w=4.299,z=10.230,d=.710)
    path.write_bytes((json.dumps(data)+'\n').encode())


def dense(root,pub,trial):
    dest = root/'dense'
    dest.mkdir()
    (dest/'sites.json').write_text('{}',encoding='utf8')
    run('dotnet','build',QA/'claywing_checks.csproj','-c','Release','--artifacts-path',dest/'obj',
        '-o',dest/'bin', f'-p:Publication={pub}', '-v:q')
    for name,edition in [('original',pub),('trial',trial)]:
        run('dotnet',dest/'bin/BotNavigationChecks.dll',edition,dest/'sites.json',dest/(name+'.json'))


def checker(folder,pub):
    folder.mkdir()
    project = folder/'BotNavigationChecks.csproj'
    shutil.copyfile(QA/'RosevaultStep/Step.csproj',project)
    for path in BOT.glob('*.cs'):
        shutil.copyfile(path,folder/path.name)
    run('dotnet','build',project,'-c','Release','--artifacts-path',folder/'obj','-o',folder/'bin',
        f'-p:GameDir={pub}','-v:q')
    return folder/'bin/BotNavigationChecks.dll'


def native(root,raincurl,amberfold,goldrim):
    root.mkdir(parents=True)
    before = checker(root/'before-bot',amberfold)
    after = checker(root/'after-bot',goldrim)
    capture(root/'raincurl',raincurl)
    capture(root/'amberfold',amberfold,root/'raincurl')
    capture(root/'goldrim',goldrim,root/'raincurl')
    run('dotnet',before,'--openings',amberfold,root/'before.json')
    run('dotnet',after,'--openings',root/'before.json',root/'paired.json',goldrim)
    run('dotnet',after,'--rosevault-room-damage',amberfold,goldrim,root/'paired-room.json')
    run('dotnet',before,'--rosevault-return',amberfold,root/'amberfold-return.json')
    for tag,shape in [('trial','shield'),('cap','cap'),('seat','seat')]:
        directory = root/shape
        preview(amberfold,directory,shape)
        run('dotnet',root/'amberfold/bin/BotNavigationChecks.dll',directory,directory)
        run('dotnet',before,'--openings',root/'before.json',root/(tag+'-races.json'),directory)
        if shape == 'shield':
            dense(root,amberfold,directory)
        else:
            run('dotnet',root/'dense/bin/BotNavigationChecks.dll',directory,root/'dense/sites.json',
                root/'dense'/(tag+'.json'))
        if shape != 'seat':
            run('dotnet',before,'--rosevault-room-damage',amberfold,directory,root/(tag+'-room.json'))
            result = subprocess.run(['dotnet',before,'--rosevault-return',directory,root/(tag+'-return.json')],
                                    cwd=ROOT,text=True,capture_output=True)
            if shape == 'cap':
                check(result.returncode and 'Blocked at BotPoint' in result.stderr and '9.955' in result.stderr,
                      'Expected a blocked cap inspection. Review changes.')
                (root/'cap-rejected.txt').write_text('Blocked at the approach to (-1.489,9.955).')
            else:
                check(result.returncode==0,'Panel trial return failed')


def outcome(rows):
    first = lambda field: next((r['tick'] for r in rows if r[field]),None)
    return dict(firstSightIndex=first('sees'), arrivalIndex=len(rows)-1,
                sightToggles=[i for i,row in enumerate(rows) if i and row['sees']!=rows[i-1]['sees']],
                replannedAt=[i for i,row in enumerate(rows) if row['chasePlan']],
                targetMetresAt50=round(math.dist(rows[50]['run'],rows[0]['run']),6))


def pursuit(old,new):
    results = {}
    for key,prior in old['pursuit'].items():
        current = new['pursuit'][key]
        seen = next(i for i,row in enumerate(current) if row['sees'])
        first = next(i for i,(a,b) in enumerate(zip(prior,current)) if a['hunt']!=b['hunt'])
        dif = math.dist(prior[seen]['hunt'],current[seen]['hunt'])
        def override(mode):
            rows = new['reported'][f'{key}-{mode}']
            return next(row['tick'] for row in rows if row['sees'])
        results[key] = dict(raincurl=outcome(prior),amberfold=outcome(current), firstPursuerDelta=first,
                            pursuerSeparationAtAmberfoldFirstSightM=round(dif,6),
                            newPursuerOldRunner=new['cross'][key]['oldRunnerSeen'],
                            oldPursuerNewRunner=new['cross'][key]['oldChaserSeen'],
                            newActorsOldPursuitScheduleThrough52=override(1),
                            newActorsOldPursuitScheduleThrough399=override(2))
    return results


def hit_ranges(rows,mask,field):
    spans = []
    for row in rows:
        tick = row['tick']
        hit = row['fixtures'][mask][field]
        if hit is None:
            continue
        if spans and spans[-1][0]==hit and spans[-1][2]==tick-1:
            spans[-1][2] = tick
        else:
            spans.append([hit,tick,tick])
    return spans


def steps(data):
    results = {}
    for seat in ('c1','c5'):
        rows = data['starts'][seat+'-A']
        check(len(rows)==61 and rows==data['starts'][seat+'-B'],'A/B step traces diverged')
        keys = ['none',seat,'a3',seat+'+a3','a7',seat+'+a7','a3+a7','all']
        results[seat] = dict(aimAtA7ByMovingActors={name:hit_ranges(rows,i,'fwd') for i,name in enumerate(keys)},
                             allMovingAimAtA3=hit_ranges(rows,7,'aim3'), allMovingReturn=hit_ranges(rows,7,'rev'),
                             firstFourBoardMarginsMm=[round(row['fixtures'][7]['marginMm'],4) for row in rows[:4]])
    return results


def damage(path):
    report = read(path)
    a,b = [report[name] for name in ('before','after')]
    check(report['comparison']['passed'] and report['comparison']['remainingCentreHits']==0
          and report['comparison']['newOrTransferredSamples']==0, 'Starting room regression')
    check(a['acceptedShots']==b['acceptedShots']==32976, 'Missing shots')
    check(all(not c['actualVictim'] for c in b['centreTrials']), 'Focal hit')
    return dict(shots=b['acceptedShots'],before=sum(len(r['aimIndices']) for r in a['damage']),
                after=sum(len(r['aimIndices']) for r in b['damage']),newOrTransferred=0,centres=0)


def alternative(root,tag,source,tracks):
    stem = 'trial' if tag=='shield' else tag
    data = read(root/tag/'movement.json')
    experiment = read(root/tag/'tracks.json')
    a,b = [read(root/'dense'/(s+'.json')) for s in ('original',stem)]
    check(a['offsets']==b['offsets'] and a['spawn'].keys()==b['spawn'].keys(), 'Dense grid differs')
    group = collections.Counter()
    for pose,old in a['spawn'].items():
        for i,(x,y) in enumerate(zip(old,b['spawn'][pose],strict=True)):
            if x!=y:
                _,shooter,target,_ = pose.split('/')
                group[f"{shooter}>{target} {a['offsets'][i]:+.3f} {x}>{y}"]+=1
    dense_shots = sum(len(seq) for seq in b['spawn'].values())
    check(dense_shots==167424 and all(v[8]=='.' for v in b['spawn'].values()), 'Dense centre changed')
    race = read(root/(stem+'-races.json'))
    changes = []
    previous,current = [race[stage]['sectors'][0] for stage in ('baseline','candidate')]
    for old,new in zip(previous['legs'],current['legs'],strict=True):
        for i,(left,right) in enumerate(zip(old['contactTicksByStartingSeat'],new['contactTicksByStartingSeat'],strict=True),1):
            for j,(x,y) in enumerate(zip(left,right,strict=True),1):
                if x!=y:
                    changes.append([old['cyanMark'],i,j,x,y])
    fields = ('fwd','aim3','rev')
    movement = collections.Counter((field,str(a[field]),str(b[field])) for k,v in source['starts'].items()
                                   for old,new in zip(v,data['starts'][k],strict=True)
                                   for a,b in zip(old['fixtures'],new['fixtures'],strict=True)
                                   for field in fields if a[field]!=b[field])
    result = dict(firstHitOnA3=[hit_ranges(data['starts'][k+'-A'],7,'fwd')[0][1] for k in ('c1','c5')],
                  movementChanges={' '.join(k):n for k,n in movement.items()},
                  changedContactTicks=changes, changedTracks=[k for k,t in tracks.items() if t!=experiment[k]],
                  changedArrivals=[k for k,t in tracks.items() if len(t)!=len(experiment[k])],
                  pursuitMatches=data['pursuit']==source['pursuit'], denseShots=dense_shots,
                  denseChanges=dict(group), remainingDenseHits=sum(c!='.' for v in b['spawn'].values() for c in v))
    if tag!='seat':
        result['room'] = damage(root/(stem+'-room.json'))
        check(not result['changedTracks'] and result['pursuitMatches'],'Board motion changed')
    if tag=='cap':
        result['inspection']=(root/'cap-rejected.txt').read_text()
    if tag=='shield':
        a,b=[read(root/(name+'-return.json')) for name in ('amberfold','trial')]
        check({k for k in a if a[k]!=b[k]}=={'revision','trips'}, 'Signed walk changed')
        result['signedTrips']=[]
        for x,y in zip(a['trips'],b['trips'],strict=True):
            check({k for k in x if x[k]!=y[k]}=={'sight','totalTicks','totalMetres'}, 'Circuit changed')
            result['signedTrips'].append(dict(team=y['team'],crouch=y['crouch'], extraTicks=y['totalTicks']-x['totalTicks'],
                                              extraMetres=round(y['totalMetres']-x['totalMetres'],4)))
    return result


def compare(root):
    rain,amber,new = [read(root/k/'movement.json') for k in ('raincurl','amberfold','goldrim')]
    tracks = read(root/'amberfold/tracks.json')
    paired = read(root/'paired.json')
    old,latest = paired['baseline'],paired['candidate']
    check(old==read(ARCHIVE/'amberfold/starts/races.json')['candidate'],'Amberfold race mismatch')
    check(amber['server']==old['serverSha256'] and new['server']==latest['serverSha256'],'Server mismatch')
    check(old['sectors']==latest['sectors'] and old['geometrySha256']==latest['geometrySha256'],'Race mismatch')
    check({k for k in new if new[k]!=amber[k]} <= {'server'} and tracks==read(root/'goldrim/tracks.json'),
          'Goldrim trajectory mismatch')
    damage_report = read(root/'paired-room.json')
    for k in ('damage','positionsXZ','centreTrials'):
        check(damage_report['before'][k]==damage_report['after'][k], 'Stationary comparison changed')
    sealed = read(ARCHIVE/'amberfold/opening/approaches.json')['routes']
    check(digest(tracks)==sealed['candidateXYZSha256'], 'Unrecognised Amberfold track')
    return dict(world='Rosevault', revision=new['mapRevision'], amberfoldServer=amber['server'], goldrimServer=new['server'],
                races=latest['sectors'][0]['summary'], pairedSectorRacesSHA256=digest(latest['sectors']),
                deckTrajectorySHA256=digest(tracks), room=damage(root/'paired-room.json'),
                stepShotsPerEdition=4*61*8*3, amberfoldAndGoldrimStepSHA256=digest(new['starts']),
                raincurl=steps(rain), amberfoldAndGoldrim=steps(amber), pursuit=pursuit(rain,amber),
                private={tag:alternative(root,tag,amber,tracks) for tag in ('shield','cap','seat')})


def main():
    parser = ArgumentParser(description=__doc__)
    for opt in ('raincurl','amberfold','goldrim','scratch'):
        parser.add_argument(opt,type=Path)
    args = parser.parse_args()
    editions = [getattr(args,key).resolve() for key in ('raincurl','amberfold','goldrim')]
    root = args.scratch.resolve()
    check(not any(root.is_relative_to(pub) for pub in editions),'Keep scratch outside the publications')
    native(root,*editions)
    report = compare(root)
    (root/'steps.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    check(report==read(VERIFIED/'steps.json'),'Unexpected outcomes. Inspect the fresh report.')
    print('Rosevault starting shots, motion, pursuit and cover trials reproduced.')


if __name__=='__main__':
    main()

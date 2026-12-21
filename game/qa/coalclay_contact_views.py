"""Reproduce paired Coalclay push contacts on the Threshold internal-server archive.

Pass the verified extraction and a separate output directory. The native probe
runs the same room fixture, with read-only checks at accepted shots. It also
compares complete scenarios with Crossing's retained native room results.

Run at repository root with the .NET 10 SDK, Python, Playwright and Chrome.
python -B game/qa/coalclay_contact_views.py EXTRACTED_THRESHOLD_INTERNAL_SERVER OUTPUT_DIR
"""
import argparse
from base64 import b64decode
import gzip
import json
from pathlib import Path
from subprocess import run
import tempfile

from coalclay_approach_views import ROOT, WORLD, digest, read, verify_package, pane
from frontline_render_check import OPEN
from prismline_art import LOAD
from verify_web_package import local_game, environment

PROBE = r"""
            if (a.Target is {} target && tick <= (hz == 60 ? 282 : 84) && target.Life == target.P.SpawnSequence) {
                var q = target.P;
                var profile = FirearmProfile.For(p.Loadout.ActiveSlot);
                var yaw = profile.ShotYaw(p);
                var (ux, uz) = Math.SinCos(yaw);
                if (!Arena.TryTargetDistance(p, q, ux, uz, out var range, out var centre))
                    throw new InvalidDataException("Shot missed target silhouette");
                var slope = (q.TorsoY-p.TorsoY)/centre;
                var wall = world.TracePulse(p.X,p.TorsoY,p.Z,ux,uz,slope,range);
                int index = -1;
                for (int k=0;k<world.Blocks.Count;k++) {
                    if (wall is {} hitWall &&
                        Arena.PulseBlockEntry(p.X,p.Z,ux,uz,range,world.Blocks[k]) is {} dist &&
                        Math.Abs(hitWall.Distance-dist)<1e-8) index=k;
                }
                double[]? bounds = null;
                if (index >= 0) {
                    var b=world.Blocks[index];
                    bounds=[b.X,b.Z,b.W,b.D,b.H];
                }
                var snapshotUse = Room.Public(room, clock.Elapsed).Select(o=>JsonSerializer.SerializeToElement(o, format))
                    .Single(o=>o.GetProperty("id").GetString()==p.Id).GetProperty("lastLongUse");
                var endpoint = new[]{"x","y","z"}.Select(axis=>snapshotUse.GetProperty(axis).GetDouble()).ToArray();
                var hitId = snapshotUse.GetProperty("targetId").GetString();
                var lost=target.Health-q.Loadout.Armor-q.Loadout.Hp;
                var victim=a.Opponents.SingleOrDefault(b=>b.Health>b.P.Loadout.Hp+b.P.Loadout.Armor);
                if (victim != null && !world.PulseReaches(p,victim.P,yaw))
                    throw new InvalidDataException("Shot cannot reach recorded recipient");
                if (hitId!=victim?.P.Id) throw new InvalidDataException("Hit identity mismatch");
                if (hitId==null && (wall is null || Math.Abs(endpoint[0]-p.X-ux*wall.Value.Distance)>1e-8 ||
                                Math.Abs(endpoint[2]-p.Z-uz*wall.Value.Distance)>1e-8))
                    throw new InvalidDataException("Miss endpoint mismatch");
                var clear=world.PulseReaches(p,q);
                var passes=world.PulseReaches(p,q,yaw);
                var mirrored=world.PulseReaches(p,q,2*p.Yaw-yaw);
                shots.Add(new {tick,source=a.Seat,target=target.Seat,seq=p.Loadout.PulseSequence,
                    hp=q.Loadout.Hp,armor=q.Loadout.Armor,victim=victim?.Seat,torsoY=q.TorsoY,lost,aim=p.Yaw,yaw,accuracy=FirearmProfile.Accuracy(p),
                    clear,passes,mirrored,range,block=index,bounds,distance=wall?.Distance,
                    endpoint,visible=a.Visible(mesh,target),reverseVisible=target.Visible(mesh,a)});
            }
"""


def probe(package, out):
    source = ROOT/'qa/CoalclayOpenings'
    tmp = out/'work'
    tmp.mkdir(parents=True, exist_ok=True)
    code = (source/'Program.cs').read_text(encoding='utf8')
    edits = [
        ('    var film = !mixed && hz == 60 && size == 8 && cyanA && cyanLead;',
         '''    if (mixed || !cyanA || !cyanLead || tactic != "push") continue;
    var film = true;
    var shots = new List<object>();
    var sight = new List<object>();'''),
        ('        // All controllers choose from the same post-movement positions.', '''        if (hz==60 && (tick==265 || tick==266)) {
            var cyan=actors.Single(a=>a.Seat==(size==5?"C5":"C8"));
            var amber=actors.Single(a=>a.Seat=="A1");
            sight.Add(new {tick,cyanVisible=amber.Visible(mesh,cyan),amberVisible=cyan.Visible(mesh,amber),
                cyanCenter=world.PulseReaches(cyan.P,amber.P,cyan.Face(amber)),
                amberCenter=world.PulseReaches(amber.P,cyan.P,amber.Face(cyan))});
        }
        // All controllers choose from the same post-movement positions.'''),
        ('internal static class Room\n{', '''internal static class Room
{
    [UnsafeAccessor(UnsafeAccessorKind.Method, Name = "SnapshotPlayers")]
    internal static extern object[] Public(GameRoom room, TimeSpan elapsed);'''),
        ('            a.Shots++;', '            a.Shots++;'+PROBE),
        ('tactic == "guard" ? "camera.json" : tactic + ".json"', 'scenario+".json"'),
        ('        var tape = new { hz,', '        var tape = new { shots, sight, hz,')
    ]
    for before, after in edits:
        assert code.count(before) == 1, before
        code = code.replace(before, after)
    (tmp/'Program.cs').write_text(code, encoding='utf8')
    proj = 'CoalclayOpenings.csproj'
    (tmp/proj).write_bytes((source/proj).read_bytes())
    run(['dotnet','build',tmp/proj,'-c','Release','--artifacts-path',tmp/'obj',
         '-o',tmp/'bin','-p:GameDir='+str(package),'-v:q'],check=True)
    run(['dotnet',tmp/'bin/BotNavigationChecks.dll',package,tmp],check=True)
    rows = read(tmp/'rooms.json')
    archived = json.loads(gzip.decompress((ROOT/'verification/arda-worlds/crossing/rooms.json.gz').read_bytes()))
    scenarios = {}
    for row in rows['results']:
        key = row['scenario']
        assert row in archived['results'], key
        tape = read(tmp/(key+'.json'))
        assert tape['serverSha256'] == rows['serverSha256'] == digest(package/'PrismYard.Server.dll')
        assert tape['world'] == WORLD and tape['mapRevision'] == rows['mapRevision']
        assert tape['scenario'] == key and tape['hz'] == row['hz']
        assert len(tape['actors']) == 2*row['size']
        assert len(tape['frames']) == row['tick']+1
        assert all(f['tick'] == i and len(f['players']) == len(tape['actors'])
                   for i,f in enumerate(tape['frames']))
        scenarios[(row['size'], row['hz'])] = (row,tape)
    assert len(scenarios) == 4
    return scenarios


# The only masking is a second render omitting one actor for a visibility test.
# Keep all images on the sheet from the full frame, with no reticle or hit effects.
VISIBILITY = """async ({frame,other,engine,width,offset,torsoY,capture,still})=>{
  const player=frame.players.find(a=>a.id===frame.seat);
  const target=frame.players.find(a=>a.id===other);
  const peers=frame.players.filter(a=>a!==player);
  const height=width*9/16,now=frame.tick*1000/60;
  view.canvas.style.cssText='width:'+width+'px;height:'+height+'px;display:block';
  function render(group) {
    view.movement.reset();view.heldDevice.observe(null,now-1);
    view.heldDevice.observe(player,now);view.longEmitterFeedback.reset();view.scoped=false;
    if(view.depot)view.depot.lastView=null;
    view.render(player,group,player.yaw,now,true,[],[],[],null);
    if(!!view.software!==(engine==='canvas')||view.depot?.gl.getError()||
       view.canvas.width!==width||view.canvas.height!==height)throw Error('rendering mode');
    return new Uint32Array(view.ctx.getImageData(0,0,width,height).data.buffer);
  }
  const full=render(peers);
  if(capture){
    const draw=document.createElement('canvas');
    draw.width=width;draw.height=height;
    draw.getContext('2d').drawImage(view.canvas,0,0);
    window.shots[capture]=draw;
  }
  if(still)return;
  const masked=render(peers.filter(a=>a!==target));
  const restore=render(peers);
  if(full.some((v,i)=>v!==restore[i]))throw Error('unstable frame');
  const f=Math.min(.77*width,1.25*height);
  const dx=target.x-player.x,dz=target.z-player.z;
  const d=dx*Math.sin(player.yaw)+dz*Math.cos(player.yaw);
  const cx=width/2,cy=height/2,ray=cx+f*Math.tan(offset);
  if(d<=0||target.y!==player.y)throw Error('Expected flat opposing lanes');
  const aimY=cy-f*(torsoY-player.y-1.33)/d;
  const mark=(x,y)=>Math.floor(y)*width+Math.floor(x);
  const visible=(x,y)=>full[mark(x,y)]!==masked[mark(x,y)];
  let pixels=0,lo=width,hi=-1;
  for(let i=0;i<full.length;i++)if(full[i]!==masked[i]){
    pixels++;
    if(Math.floor(i/width)===Math.floor(aimY)){
      lo=Math.min(lo,i%width);hi=Math.max(hi,i%width);
    }
  }
  const round=x=>Math.round(x*1000)/1000;
  return {pixels,centre:visible(cx,cy),aim:visible(cx,aimY),shot:visible(ray,aimY),
          row:Math.floor(aimY),shotX:round(ray),targetSpan:hi<0?null:[lo,hi]};
}"""


def contact(row, tape, surfaces, engine, page, width, store=False):
    tick = row['amber']['firstDamage']['tick']
    assert tick == 266
    target = row['amber']['firstDamage']['target']
    views = {}
    for seat,other in ((target,'A1'),('A1',target)):
        shot, = [a for a in tape['shots'] if a['tick']==tick and a['source']==seat]
        assert shot['target'] == other and shot['seq'] == 2
        pos = pane(tape, surfaces, seat, tick)
        actor, = [a for a in pos['players'] if a['id'] == seat]
        assert abs(actor['yaw'] - shot['aim']) < 1e-9
        views[seat] = page.evaluate(VISIBILITY,dict(frame=pos,other=other,engine=engine,
            width=width,offset=shot['yaw']-shot['aim'],torsoY=shot['torsoY'],
            capture=f"{row['size']}-{seat}-{tick}" if store else None))
    return views


def assess(package, out, scenes):
    from playwright.sync_api import sync_playwright
    surfaces = read(package/'wwwroot/assets/frontlines.json')[WORLD]['walkSurfaces']
    checks = {}
    with tempfile.TemporaryDirectory() as d, sync_playwright() as pw:
        root = Path(d)
        with local_game(root, package, environment(root)) as conn, pw.chromium.launch(
                channel='chrome', args=['--mute-audio','--disable-background-networking']) as browser:
            version = browser.version
            errors = []
            page = browser.new_page(viewport=dict(width=1280,height=720))
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(f'http://127.0.0.1:{conn.port}/health')
            page.evaluate(OPEN)
            assert page.evaluate(LOAD, WORLD)==scenes[8,60][1]['mapRevision']
            page.evaluate('window.shots={}')
            for engine in ('webgl','canvas'):
                if engine == 'canvas':
                    page.evaluate('window.previousRenderer=view.depot;view.depot=null')
                for size in (5,8):
                    row,tape=scenes[size,60]
                    for width in (640,800,1280,1440):
                        tag=f'{size}v{size}-{engine}-{width}'
                        checks[tag]=contact(row,tape,surfaces,engine,page,width,engine=='webgl' and width==1280)
                        for seat, result in checks[tag].items():
                            assert result['pixels'] and result['centre'] and result['aim'], (tag,seat,result)
                            assert result['shot'] == (seat=='A1'), (tag,seat,result)
                if engine == 'webgl':
                    photos = sheets(page,surfaces,scenes,out,checks)
            assert not errors, errors
    return version, checks, photos


SHEET = """({title,caption,detail,items,foot})=>{
  const gap=20,pad=32,w=768,h=432,line=detail?108:63;
  const out=document.createElement('canvas');
  const W=out.width=2*pad+gap+2*w,H=out.height=128+2*(h+line)+55;
  const g=out.getContext('2d');
  const fill=(x,y,b,c,colour)=>{g.fillStyle=colour;g.fillRect(x,y,b,c)};
  const label=(s,x,y,size,weight=500,colour='#f6f3ef',right=false)=>{
    g.fillStyle=colour;g.font=weight+' '+size+'px "Segoe UI", Arial, sans-serif';
    g.textAlign=right?'right':'left';g.fillText(s,x,y);
  };
  fill(0,0,W,H,'#111922');
  label('ARDA   /   COALCLAY     +     FIRST CONTACT',pad,33,17,700,'#d3dae2');
  label('60 Hz     /     Push drill     /     Cyan A',W-pad,33,17,600,'#b3c2d0',true);
  label(title,pad,76,34,700);
  label(caption,pad,111,21,400,'#d3dae2');
  for(const [i,item] of items.entries()){
    const j=i%2,x=pad+j*(w+gap),y=128+Math.floor(i/2)*(h+line),col=j?'#ffb861':'#61d8ea';
    fill(x,y,w,2,col);
    label((j?'AMBER':'CYAN')+'   /   '+item.seat,x,y+35,21,700,col);
    label(item.note,x+w,y+35,20,500,'#ecf1f6',true);
    const source=window.shots[item.key];
    if(!source||source.width!==1280||source.height!==720)throw Error('Missing view');
    if(detail){
      g.imageSmoothingEnabled=false;
      const scale=8;
      const x0=640-w/(2*scale),y0=360-h/(2*scale);
      g.drawImage(source,x0,y0,w/scale,h/scale,x,y+48,w,h);
      const X=x+w/2,S=x+(item.result.shotX-x0)*scale,Y=y+48+h;
      const local=y+48+(item.result.row-y0+.5)*scale;
      fill(x-7,local-2,7,4,'#f1e7cb');fill(x+w,local-2,7,4,'#f1e7cb');
      fill(X-1,Y,2,15,'#f5f3ef');fill(S-1,Y,2,15,'#e9c570');
      label('Shot',S,Y+34,17,600,'#e9c570',true);
      label('Aim',X,Y+34,17,600,'#f5f3ef');
      label(item.result.shot?'Shot hits opponent':'Shot hits wall',x,Y+34,17,700,col);
      label('8× detail',x+w,Y+34,17,600,'#afc0cf',true);
    }else g.drawImage(source,x,y+48,w,h);
  }
  label(foot,pad,H-22,18,500,'#b5c4d2');
  label('971f76aab44f',W-pad,H-22,16,600,'#93a7b9',true);
  return out.toDataURL('image/jpeg',.955).split(',')[1];
}"""


def sheets(page, surfaces, scenes, out, checks):
    photos = {}
    details, returns = [], []
    def save(file, title, caption, items, detail=False):
        foot = ('Margin ticks mark torso height, aim and shot direction. Original pixels enlarged from 1280 × 720. No hit effects added.'
                if detail else 'Recorded positions and aim   ·   Scripted first-person replay   ·   Static poses without hit effects or HUD')
        data = page.evaluate(SHEET, dict(title=title, caption=caption, items=items, detail=detail, foot=foot))
        (out/file).write_bytes(b64decode(data))
        photos[file] = digest(out/file)

    for size in (5, 8):
        row, tape = scenes[size,60]
        group = f'{size}v{size}'
        cyan = row['amber']['firstDamage']['target']
        counter = row['cyan']['firstDamage']
        opening = []
        for tick, shooters in [(265, (cyan,'A1')), (266, (cyan,'A1')), (counter['tick'], (counter['source'],'A1'))]:
            for seat in shooters:
                key = f'{size}-{seat}-{tick}'
                frame = pane(tape, surfaces, seat, tick)
                actor, = [p for p in frame['players'] if p['id'] == seat]
                status = f"{actor['hp']} HP   ·   {actor['armor']} armor"
                note = f"{status}     /     {tick/60:.3f} s     /     tick {tick}"
                if tick == 266:
                    check = checks[group+'-webgl-1280'][seat]
                    other = cyan if seat == 'A1' else 'A1'
                    details.append(dict(key=key, seat=seat, result=check, note=f'{group}     /     facing {other}     /     tick 266'))
                else:
                    if tick > 266:
                        note = f'{group}     /     '+note
                    # These extra frames are only for the unaltered first-person sheets.
                    page.evaluate(VISIBILITY, dict(frame=frame,capture=key,still=True,
                                                  engine='webgl',width=1280))
                (opening if tick <= 266 else returns).append(dict(key=key,seat=seat,note=note))
        save(group+'.jpg', f'{group}    /    The first exchange costs {cyan} 50 armor',
             f'Both players turn and fire at tick 266. {cyan} hits the wall beside A1. A1 hits {cyan}. The top row shows their aim one tick earlier.',
             opening)
    save('edge.jpg','The same spread puts one shot behind cover',
         'Both second shots shift 5.35 pixels left. Cyan faces the edge of a wall. Amber has room to hit the visible torso.',
         details, True)
    save('reply.jpg','Cyan lands its first hits on the next volley',
         'C2 and C4 hit A1 in 5v5. C7 and C8 hit A1 in 8v8. Each row shows the first Cyan shooter and A1 at the end of the same tick.',
         returns)
    return photos


def opening(size, scenes):
    row, tape = scenes[size,60]
    control, slow = scenes[size,20]
    cyan = 'C5' if size == 5 else 'C8'
    reply = row['cyan']['firstDamage']['tick']
    assert row['amber']['firstDamage'] == dict(tick=266, source='A1', target=cyan, lost=50)
    assert reply == (282 if size == 5 else 281)
    for sample in tape['sight']:
        assert all(flag == (sample['tick']==266) for k,flag in sample.items() if k != 'tick')
    assert [e['tick'] for e in tape['sight']] == [265,266]
    assert {control[k]['firstDamage']['tick'] for k in ('cyan','amber')} == {84}
    assert {(s['source'],s['victim']) for s in slow['shots'] if s['victim']} == {('A3','C5'),('C5','A1')}
    # Use accepted shots, not animation state or the controller's candidate target.
    outcomes = {}
    for seat in (cyan, 'A1'):
        s, = [r for r in tape['shots'] if r['tick']==266 and r['source']==seat]
        assert s['visible'] and s['reverseVisible'] and s['clear'] and s['mirrored']
        assert s['accuracy']=='moving' and s['seq']==2 and abs(s['yaw']-s['aim']+.00594)<1e-10
        if seat == 'A1':
            assert s['passes'] and s['victim']==cyan and (s['lost'],s['hp'],s['armor'])==(50,100,0)
        else:
            assert not s['passes'] and s['victim'] is None and s['block']==(25 if size==5 else 27)
        outcomes[seat] = dict(target=s['target'], victim=s['victim'], centreClear=s['clear'],
            reflectedSpreadClear=s['mirrored'], shotClear=s['passes'], blockIndex=s['block'],
            wallDistanceM=round(s['distance'],5) if s['distance'] is not None else None,
            publicEndpoint=[round(n,5) for n in s['endpoint']])
    blocked = [s for s in tape['shots'] if s['source'].startswith('C') and s['tick']<=267]
    assert len(blocked)==(4 if size==5 else 7)
    assert all(s['victim'] is None and s['block'] in (25,27) and s['clear'] for s in blocked)
    hit = [s['source'] for s in tape['shots'] if s['tick']==reply and s['victim']=='A1']
    assert hit == (['C2','C4'] if size==5 else ['C7','C8'])
    return dict(tick266=outcomes, blockedCyanShotsThrough267=len(blocked),
                firstCyanDamageTick=reply, sameTickHitsOnA1=hit)


def visibility_table(checks):
    table = {}
    for n in (5, 8):
        for engine in ('webgl', 'canvas'):
            group = f'{n}v{n}-{engine}'
            table[group] = []
            for width in (640, 800, 1280, 1440):
                pair = checks[f'{group}-{width}']
                c, a = pair['C5' if n==5 else 'C8'], pair['A1']
                assert c['row'] == a['row'] and c['shotX'] == a['shotX']
                table[group].append([width, c['row'], c['shotX'], c['targetSpan'][0], a['targetSpan'][0]])
    return table


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('package', type=Path)
    args.add_argument('out', type=Path)
    opts = args.parse_args()
    if not __debug__:
        args.error("Enable Python assertions.")
    package, out = opts.package.resolve(), opts.out.resolve()
    assert not out.is_relative_to(package) and not package.is_relative_to(out/'work')
    receipt = verify_package(package)
    scenes = probe(package, out)
    assert all(t['mapRevision']==receipt['worlds'][WORLD] for _,t in scenes.values())
    report = {k:receipt[k] for k in ('commit','archive','sha256','serverSha256')}
    report.update(mapRevision=receipt['worlds'][WORLD], matchedCrossingRooms=4,
        scope='Scripted equal-cadence push, Cyan A and first command order. Replays use recorded positions and yaw, static poses and no hit effects. No network timing or human balance inference.',
        observation='At 60 Hz both centre lines are blocked at tick 265 and clear at 266. Each moving second shot shifts left by 0.00594 radians. The Cyan ray reaches a wall, while Amber removes 50 armor. Reflected spread is a geometric check only.',
        control='At 20 Hz both sides damage on tick 84. A3 hits C5. C5 aims at A3 but hits A1.',
        native={f'{n}v{n}':opening(n, scenes) for n in (5,8)})
    chrome, checks, photos = assess(package, out, scenes)
    assert len(checks)==16 and len(photos)==4
    report.update(chrome=chrome, checkedViews=2*len(checks),
        method='Toggle only the opponent and check exact frame restoration. At tick 266 both views show the opponent at screen centre and on the central torso ray. Only Amber sees the opponent at the spread column on that row.',
        columns=['width','torsoRow','spreadX','firstCyanViewTargetX','firstAmberViewTargetX'],
        visibility=visibility_table(checks), images=photos)
    (out/'work/pixels.json').write_text(json.dumps(checks,indent=2)+'\n',encoding='utf-8')
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('PASS 4 Crossing rooms, 32 sight checks, 4 matched sheets', out)


if __name__ == '__main__':
    main()

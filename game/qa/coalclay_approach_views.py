"""Reconstruct fixed Coalclay opening frames using the Threshold internal server.

Give the extracted internal server, CoalclayOpenings camera.json and an output
directory. Supply --wave with wave.json from the same run for the extra sheet.
The native trace may be generated with the player build as long as the server
and world revisions agree. The game and the browser use temporary profiles.
"""
import argparse
from base64 import b64decode
from hashlib import sha256
import json
import math
from pathlib import Path
import tempfile

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN
from prismline_art import LOAD
from verify_web_package import environment, local_game

WORLD = 'gyumri'
TEAMS = ('cyan', 'amber')
ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / 'verification/arda-worlds/threshold/internal-server.json'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def location(p, surfaces):
    x, y, z = p[:3]
    for label, surf in zip(('West ramp', 'Deck', 'East ramp'), surfaces, strict=True):
        if abs(x-surf['x']) <= surf['width']/2 and abs(z-surf['z']) <= surf['depth']/2:
            u = (x-surf['x'])/surf['width'] + .5
            h = surf['startY'] + (surf['endY']-surf['startY'])*u
            if abs(y-h) < 1e-6:
                return label
    assert abs(y) < 1e-6, p
    return 'Ground'


def verify_package(package):
    rec = read(RECORD)
    assert digest(package/'PrismYard.Server.dll') == rec['serverSha256']
    assert digest(package/'SHA256SUMS') == rec['inventorySha256']
    for row in (package/'SHA256SUMS').read_text().splitlines():
        h, name = row.split('  ', 1)
        assert (package/name).resolve().is_relative_to(package) and digest(package/name) == h, name
    return rec


def prepare(package, tape, rec):
    assert rec['serverSha256'] == tape['serverSha256']
    assert rec['worlds'][WORLD] == tape['mapRevision'] and tape['world'] == WORLD and tape['hz'] == 60
    surfaces = read(package/'wwwroot/assets/frontlines.json')[WORLD]['walkSurfaces']
    assert len(surfaces) == 3 and surfaces[1]['startY'] == surfaces[1]['endY'] == 1.4
    actors = tape['actors']
    frames = tape['frames']
    assert len(actors) == 16 and {a['seat'] for a in actors} == {s+str(i) for s in 'CA' for i in range(1, 9)}
    assert all(a['slot'] == 19 and a['team'] in TEAMS and a['seat'][0] == a['team'][0].upper() for a in actors)
    first = {'cyan': [], 'amber': []}
    initial = {a['seat']: p[4] for a, p in zip(actors, frames[0]['players'], strict=True)}
    seen = set()
    for tick, frame in enumerate(frames):
        assert frame['tick'] == tick
        for a, p in zip(actors, frame['players'], strict=True):
            assert len(p) == 8 and all(map(math.isfinite, p))
            if (location(p, surfaces) == 'Deck' and a['seat'] not in seen
                    and p[4] == initial[a['seat']]):
                first[a['team']].append([a['seat'], tick])
                seen.add(a['seat'])
    return surfaces, first


def close_pairs(tape, surfaces):
    """Count frames where two waiting teammates can look like a single figure."""
    ids = {a['seat']: i for i, a in enumerate(tape['actors'])}
    report = {}
    for ca, cb in [('C3', 'C5'), ('A1', 'A3')]:
        ticks = []
        for frame in tape['frames']:
            a, b = (frame['players'][ids[seat]] for seat in (ca, cb))
            if location(a, surfaces) == location(b, surfaces) == 'Deck' and math.dist(a[:3], b[:3]) < .1:
                ticks.append(frame['tick'])
        assert ticks and ticks == list(range(ticks[0], ticks[-1]+1))
        report[ca+'/'+cb] = [ticks[0], ticks[-1]]
    return report


def pane(tape, surfaces, seat, tick):
    frame = tape['frames'][tick]
    actors = []
    for a, p in zip(tape['actors'], frame['players'], strict=True):
        x, y, z, yaw, spawn, pulse, hp, armor = p
        actors.append(dict(id=a['seat'], team=a['team'], modelId=a['model'], activeSlot=a['slot'],
                           deviceKey='m4a4', x=x, y=y, z=z, yaw=yaw, spawnSequence=spawn,
                           pulseSequence=pulse, hp=hp, armor=armor, grounded=True, isBot=True))
    me, = [a for a in actors if a['id'] == seat]
    surface = location([me[k] for k in ('x', 'y', 'z')], surfaces)
    return dict(seat=seat, tick=tick, seconds=round(tick/tape['hz'], 3), surface=surface, players=actors)


# Render each view at native size. Only the elevated replay adds an actor
# marker. First-person frames keep all labels outside the play area.
SHEET = """async ({rows,title,caption,sub,footer})=>{
  const w=800,h=450,pad=30,gutter=18,W=2*(pad+w)+gutter,H=128+2*(h+60)+56;
  const out=document.createElement('canvas');
  out.width=W;out.height=H;
  const g=out.getContext('2d');
  const fill=(x,y,b,c,colour)=>{g.fillStyle=colour;g.fillRect(x,y,b,c)};
  const label=(s,x,y,size,weight=500,colour='#f6f3ef',right=false)=>{
    g.fillStyle=colour;g.font=weight+' '+size+'px "Segoe UI", Arial, sans-serif';
    g.textAlign=right?'right':'left';g.fillText(s,x,y);
  };
  fill(0,0,W,H,'#111922');
  label('ARDA   /   COALCLAY     +     8v8',pad,33,17,700,'#d3dae2');
  label('60 Hz     /     '+sub,W-pad,33,17,600,'#b3c2d0',true);
  label(title,pad,76,34,700);
  label(caption,pad,111,21,400,'#d3dae2');
  view.canvas.style.cssText='width:'+w+'px;height:'+h+'px;display:block';
  for(const [r,pair] of rows.entries()){
    for(const [j,f] of pair.entries()){
      const player=f.camera || f.players.find(a=>a.id===f.seat);
      const peers=f.players.filter(a=>a.id!==player.id);
      const now=1000*f.tick/60;
      view.movement.reset();view.heldDevice.observe(null,now-1);
      if(!f.camera)view.heldDevice.observe(player,now);view.longEmitterFeedback.reset();view.scoped=false;
      view.depot.lastView=null;
      view.render(player,peers,player.yaw,now,!f.camera,[],[],[],null);
      if(view.software||view.depot.gl.getError()||view.canvas.width!==w||view.canvas.height!==h)
        throw Error('Expected active WebGL at native size');
      const x=pad+j*(w+gutter),y=128+r*(h+60);
      const col=f.seat[0]==='A'?'#ffb861':'#61d8ea';
      fill(x,y,w,2,col);
      label(f.camera?f.focus:(j?'AMBER':'CYAN')+'   /   '+f.seat,x,y+35,21,700,col);
      label(f.surface+'     ·     '+f.seconds.toFixed(3)+' s     /     tick '+f.tick,x+w,y+35,20,500,'#ecf1f6',true);
      g.drawImage(view.canvas,x,y+48);
      if(f.camera){
        // Project the recorded seat using ArenaView's standard focal length and standing eye.
        const a=f.players.find(p=>p.id===f.seat);
        const dx=a.x-player.x,dz=a.z-player.z,s=Math.sin(player.yaw),c=Math.cos(player.yaw);
        const focal=Math.min(w*.77,h*1.25),depth=dx*s+dz*c;
        const X=x+w/2+focal*(dx*c-dz*s)/depth;
        const Y=y+48+h/2-focal*(a.y+1.95-player.y-1.33)/depth;
        if(depth<=0||X<x+30||X>x+w-30||Y<y+120||Y>y+h)throw Error('Seat offscreen');
        fill(X-1,Y-30,2,30,col);
        fill(X-23,Y-59,46,29,col);
        label(a.id,X-12,Y-38,18,700,'#131d27');
        g.beginPath();g.arc(X,Y,4,0,2*Math.PI);g.fillStyle=col;g.fill();
      }
    }
  }
  label(footer,pad,H-22,18,500,'#b5c4d2');
  label('971f76aab44f',W-pad,H-22,16,600,'#93a7b9',true);
  return out.toDataURL('image/jpeg',.955).split(',')[1];
}"""


def boards(first, wave):
    if wave:
        assert len(first['amber']) == 5 and first['amber'][4] == ['A5', 736] and len(first['cyan']) == 2
        yield ('fifth', 'Five Amber players reach the deck in a separate drill',
               'Each team holds fire after its opening shot until five players arrive. Teammates overlap at the waiting point, so the count comes from positions.',
               [('C1', 'A5', 545), ('C1', 'A5', 736)])
        return
    yield ('approach', 'Two routes to the west ramp',
           'A1 steps onto the ramp at tick 597, C3 at 622. The climb takes A1 63 ticks and C3 only 27.',
           [('C3', 'A1', 540), ('C3', 'A1', 610)])
    yield ('arrival', 'Cyan reaches the deck 11 ticks earlier',
           'C3 reaches the flat deck at 10.817 s. A1 follows at 11.000 s. Each row shows both players at the same tick.',
           [('C3', 'A1', 649), ('C3', 'A1', 660)])
    yield ('later', 'Amber brings a third player to the deck',
           'A2 is the third Amber arrival. At the same tick, C1 is still on the west ramp and two Cyan players have reached the deck.',
           [('C1', 'A2', 610), ('C1', 'A2', 722)])
    yield ('fourth', 'A4 reaches the deck as C4 approaches the turn',
           'By tick 729, four Amber players and two Cyan players have reached the deck. This includes players who have already left.',
           [('C4', 'A4', 650), ('C4', 'A4', 729)])
    yield ('overview', 'The order changes on the climb',
           'A1 starts up the ramp first. C3 reaches the flat deck first. By 12.033 s, three Amber players and two Cyan players have reached it.',
           [('A1', 'Approach', 610), ('C3', 'First arrival', 649),
            ('A1', 'First Amber arrival', 660), ('A2', 'Third Amber arrival', 722)])


CAMERA = dict(id='overview', x=11.4, y=1.43, z=-30.5, yaw=.5)


def render(page, tape, surfaces, first, wave, out):
    views = {}
    for stem, title, caption, pairs in boards(first, wave):
        if stem == 'overview':
            panels = []
            for seat, focus, tick in pairs:
                f = pane(tape, surfaces, seat, tick)
                f.update(camera=CAMERA, focus=focus+'   /   '+seat)
                panels.append(f)
            rows = [panels[:2], panels[2:]]
            footer = 'Elevated replay camera outside the yard   ·   Seat labels added for review   ·   Static poses at recorded positions'
        else:
            rows = [[pane(tape, surfaces, seat, tick) for seat in (left, right)] for left, right, tick in pairs]
            footer = 'Recorded positions and aim   ·   First-person replay   ·   Static poses without shot effects   ·   One scripted opening'
        for pair in rows:
            if stem != 'overview':
                assert pair[0]['tick'] == pair[1]['tick']
        jpeg = page.evaluate(SHEET, dict(rows=rows, title=title, caption=caption,
            sub=('Wave' if wave else 'Guard')+' drill     /     Cyan A', footer=footer))
        output = out/(stem+'.jpg')
        output.write_bytes(b64decode(jpeg))
        views[output.name] = dict(sha256=digest(output),
            samples=[[p['seat'],p['tick'],p['surface']] for pair in rows for p in pair])
    return views


def run(package, trace, out, wave_path):
    tape = read(trace)
    rec = verify_package(package)
    surfaces, first = prepare(package, tape, rec)
    assert tape['scenario'] == '8v8-60-guard-A-first'
    assert first == {'cyan': [['C3', 649], ['C5', 664]], 'amber': [['A1', 660], ['A3', 661], ['A2', 722], ['A4', 729]]}
    assert tape['frames'][-1]['tick'] == 729
    assert pane(tape, surfaces, 'C1', 722)['surface'] == 'West ramp'
    ramps = {a['seat']: next((f['tick'] for f in tape['frames']
             if location(f['players'][i], surfaces) == 'West ramp'), None) for i,a in enumerate(tape['actors'])}
    assert [ramps['A1'], ramps['C3']] == [597, 622]
    out.mkdir(parents=True, exist_ok=True)
    report = dict(commit=rec['commit'], archive=rec['archive'], sha256=rec['sha256'],
                  serverSha256=tape['serverSha256'], mapRevision=tape['mapRevision'],
                  tapeSha256=digest(trace), scenario=tape['scenario'], hz=tape['hz'],
                  finalTick=tape['frames'][-1]['tick'], firstDeckBySeat=first,
                  method='One scripted 8v8 guard opening, with the wave drill reported separately if supplied. Recorded actor positions and yaw through ArenaView in Chrome WebGL. Static poses without shot traces or HUD. No ranking inference beyond the sampled interval.',
                  firstWestRamp={k: ramps[k] for k in ('A1','C3','A2','C1')},
                  overviewCamera=CAMERA, views={})
    with tempfile.TemporaryDirectory() as work, sync_playwright() as pw:
        with local_game(Path(work), package, environment(Path(work))) as conn, pw.chromium.launch(
                channel='chrome', args=['--mute-audio', '--disable-background-networking']) as browser:
            page = browser.new_page(viewport={'width': 800, 'height': 450})
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(f'http://127.0.0.1:{conn.port}/health')
            page.evaluate(OPEN)
            assert page.evaluate(LOAD, WORLD) == tape['mapRevision']
            report['chrome'] = browser.version
            report['views'] = render(page, tape, surfaces, first, False, out)
            if wave_path:
                wave = read(wave_path)
                assert wave['scenario'] == '8v8-60-wave-A-first'
                _, sequence = prepare(package, wave, rec)
                report['separateDrill'] = dict(scenario=wave['scenario'], tapeSha256=digest(wave_path),
                    finalTick=wave['frames'][-1]['tick'], firstDeckBySeat=sequence,
                    onDeckUnder10cmInclusiveTicks=close_pairs(wave, surfaces),
                    views=render(page, wave, surfaces, sequence, True, out))
            assert not errors, errors
    # Keep each section easy to compare with the native tape and image hashes.
    lines = ['  '+json.dumps(k)+': '+json.dumps(v) for k,v in report.items()]
    (out/'summary.json').write_text('{\n'+',\n'.join(lines)+'\n}\n', encoding='utf-8')
    print(report['scenario'], first, list(report['views']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('package', 'trace', 'out'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--wave', type=Path)
    args = parser.parse_args()
    run(args.package.resolve(), args.trace.resolve(), args.out.resolve(), args.wave)

"""Check sidearm sleeve clearance in two extracted players, including moving reloads."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import filament_edges as filament


PRIOR = Path(__file__).resolve().parents[1]/'verification/arda-worlds/filament/edges'
PLATES = ('18-cyan-960', '31-amber-960', '18-amber-640', '31-cyan-640')
SIZES = ((960, 540), (640, 360), (1280, 540))
PROFILES = {slot: filament.PROFILES[slot-18] for slot in (18, 31)}


SWEEP = """async ({sizes,teams,profiles})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles}=await import('/assets/loadout/ui/device-tiles.js');
  const c=document.createElement('canvas'),ctx=c.getContext('2d',{willReadFrequently:true});
  const draw=ctx.drawImage.bind(ctx),rows=[],surfaces=new WeakMap();
  let layer,draws;
  ctx.drawImage=(surface,x,y,w,h)=>{
    layer={surface,x,y,w,h,matrix:ctx.getTransform()};draws++;
    draw(surface,x,y,w,h);
  };
  function edges(surface){
    if(surfaces.has(surface))return surfaces.get(surface);
    const {width:w,height:h}=surface,reader=surface.getContext('2d'),points=[];
    for(const [x,y,sx,sy] of [[0,0,w,1],[0,h-1,w,1],[0,0,1,h],[w-1,0,1,h]]){
      const pixels=reader.getImageData(x,y,sx,sy).data;
      for(let k=0;k<sx*sy;k++)if(pixels[4*k+3]>=96)points.push([x+k%sx,y+Math.floor(k/sx)]);
    }
    surfaces.set(surface,points);
    return points;
  }
  for(const [w,h] of sizes){
    c.width=w;c.height=h;
    for(const {slot,key} of playableTiles.filter(t=>profiles[t.slot])){
      const [capacity,duration]=profiles[slot];
      for(const team of teams)for(const sprinting of [false,true]){
        const view=new HeldDeviceView();
        const ammo={capacity,loaded:6,reserve:2*capacity,reloading:false,
          reloadDurationMs:duration,reloadRemainingMs:0};
        const gun={id:'C1',team,modelId:'fitter',spawnSequence:1,x:-15,y:0,z:-8,
          yaw:Math.PI/2,pulseSequence:0,landingSequence:0,grounded:true,lastLongUse:null,
          activeSlot:slot,deviceKey:key,longAmmo:ammo};
        const row={slot,team,w,sprinting,duration,samples:0,minArea:w*h,minClear:w,edgeContact:0,
          clipped:[],hashes:[]};
        view.observe(gun,0);
        view.observe({...gun,sprinting,x:gun.x+.05},100);
        for(let i=0;i<=64;i++){
          const ms=Math.round(duration*i/64),time=400+ms;
          const longAmmo={...ammo,reloading:true,reloadStartedSequence:1,reloadRemainingMs:duration-ms};
          const p={...gun,x:gun.x+.25+ms*(sprinting ? .005 : .003),sprinting,longAmmo};
          const kick=view.observe(p,time),frame=view.frame(ctx,p,time,1,kick);
          ctx.clearRect(0,0,w,h);draws=0;
          view.draw(ctx,p,time,1,kick,frame);
          if(draws!==1||layer.surface!==frame.sprite.surface||!ctx.getTransform().isIdentity)
            throw Error('Unexpected sidearm draw '+slot);
          let cuts=0;
          for(const [a,b] of edges(layer.surface)){
            const {x,y}=layer.matrix.transformPoint({x:layer.x+a*layer.w/layer.surface.width,
              y:layer.y+b*layer.h/layer.surface.height});
            if(x>=2&&y>=2&&x<w-2&&y<h-2)cuts++;
          }
          if(cuts)row.clipped.push([i,cuts]);
          const pix=ctx.getImageData(0,0,w,h).data;
          let area=0,dist=Infinity,contact=false,hash=2166136261;
          for(let k=0;k<w*h;k++){
            if(pix[4*k+3]<96)continue;
            const x=k%w,y=Math.floor(k/w);
            area++;
            if(x===w-1||y===h-1)contact=true;
            dist=Math.min(dist,(x-w/2)**2+(y-h/2)**2);
            hash=Math.imul(hash^k^pix[4*k]^(pix[4*k+1]<<8)^(pix[4*k+2]<<16),16777619);
          }
          row.hashes.push(hash>>>0);row.samples++;
          if(contact)row.edgeContact++;
          row.minArea=Math.min(row.minArea,area);
          row.minClear=Math.min(row.minClear,+Math.sqrt(dist).toFixed(2));
        }
        rows.push(row);
      }
    }
  }
  return rows;
}"""


def verify_images(report, folder):
    names = {k+'.png' for k in PLATES}
    names.add('gallery.webp')
    if not report['reference']:
        names.add('comparison.png')
    assert set(report['images']) == names
    for name, digest in report['images'].items():
        assert filament.digest((Path(folder)/name).read_bytes()) == digest, name


def verify_sweeps(report):
    rows = report['sweeps']
    assert len(rows) == 24
    assert {(r['slot'], r['team'], r['w'], r['sprinting']) for r in rows} == {
        (s, t, w, run) for s in PROFILES for t in filament.TEAMS for w, _ in SIZES for run in (False, True)}
    for r in rows:
        slot, w = r['slot'], r['w']
        assert r['duration'] == PROFILES[slot][1]
        assert r['samples'] == len(r['hashes']) == r['edgeContact'] == 65
        assert len(set(r['hashes'])) > 50
        assert r['minArea'] > w*dict(SIZES)[w]*.02 and r['minClear'] >= 60
        clipped = r['clipped']
        assert len({i for i, _ in clipped}) == len(clipped)
        assert all(0 <= i < 65 and n > 0 for i, n in clipped)
        expected = (0, 0)
        if report['reference'] and r['sprinting']:
            if slot == 18:
                expected = (5, 26) if w == 640 else (8, 61)
            else:
                expected = (4, 13) if w == 640 else (10, 42)
        assert (len(clipped), sum(n for _, n in clipped)) == expected, (slot, w, clipped)


def verify(report, before=None):
    """Verify the exact Filament control and the limited change in the new player."""
    reference = report['reference']
    assert type(reference) is bool
    filament.verify_views(report, original_cuffs=reference)
    verify_sweeps(report)
    if reference:
        assert before is None
        saved = json.loads((PRIOR/'summary.json').read_bytes())
        filament.verify(saved)
        filament.verify_images(saved, PRIOR)
        for key in ('commit', 'archiveSha256', 'server', 'modules', 'mapRevision', 'scopes', 'records'):
            assert report[key] == saved[key], key
        assert report['images']['gallery.webp'] == saved['images']['gallery.webp']
        return
    assert before is not None and before['reference']
    verify(before)
    assert report['commit'] != before['commit'] and report['archiveSha256'] != before['archiveSha256']
    assert report['scopes'] == before['scopes'] and report['mapRevision'] == before['mapRevision']
    assert report['modules'].keys() == before['modules'].keys()
    assert {k for k,v in report['modules'].items() if v != before['modules'][k]} == {'long-emitter-view.js'}
    assert report['images']['gallery.webp'] == before['images']['gallery.webp']
    assert all(report['images'][k+'.png'] != before['images'][k+'.png'] for k in PLATES)
    for a,b in zip(before['records'], report['records'], strict=True):
        assert {k:v for k,v in a.items() if k!='poses'} == {k:v for k,v in b.items() if k!='poses'}
        for tag, pose in a['poses'].items():
            changed = a['slot'] in PROFILES and tag.isdigit()
            new = b['poses'][tag]
            if changed:
                assert new['rgba'] != pose['rgba'] and new['alpha'] != pose['alpha']
                assert abs(new['area'] - pose['area']) < .06 * pose['area']
            else:
                assert new == pose, (a['slot'], a['w'], tag)
    for a,b in zip(before['sweeps'], report['sweeps'], strict=True):
        assert all(a[k] == b[k] for k in ('slot','team','w','sprinting'))
        assert a['hashes'][0] == b['hashes'][0] and a['hashes'][-1] == b['hashes'][-1]
        assert a['hashes'][28] != b['hashes'][28]
        assert b['minArea'] >= a['minArea']*.95


def comparison(page, folder, before, plates):
    """Draw matching insets around the actual Filament cut, including clean pixels after the fix."""
    rows = []
    for key in PLATES:
        slot, team, w = key.split('-')
        sample, = (r for r in before['records'] if r['slot'] == int(slot) and
                   r['team'] == team and r['w'] == int(w))
        prior = b64encode((folder/(key+'.png')).read_bytes()).decode()
        rows.append(dict(name='Five-SeveN' if slot == '18' else 'P250', team=team, w=int(w),
                         clip=sample['poses']['44']['clip'],
                         pictures=['data:image/png;base64,'+prior,plates[key]]))
    return page.evaluate("""async rows=>{
      const c=document.createElement('canvas'),ink=c.getContext('2d');
      c.width=1536;c.height=1286;
      const fill=(x,y,w,h,color)=>{ink.fillStyle=color;ink.fillRect(x,y,w,h)};
      const text=(x,y,size,color,s)=>{
        ink.fillStyle=color;ink.font='600 '+size+'px Segoe UI';ink.fillText(s,x,y);
      };
      fill(0,0,c.width,c.height,'#101922');
      text(24,39,23,'#f4dfb5','ARDA');
      text(115,39,23,'#f1f6fa','Sidearm reloads on the move');
      text(1175,38,16,'#aeccdb','COALCLAY    /    44% THROUGH RELOAD');
      for(const [col,label] of ['Filament    ·    Before','Selvedge    ·    After'].entries()){
        const x=24+col*758;
        fill(x,62,730,2,col?'#7dcebf':'#ccac83');
        text(x,93,19,col?'#a6e7d6':'#f6cea4',label);
        text(x+494,92,14,'#a3b8c8','SAME REGION   /   5×');
      }
      for(const [i,row] of rows.entries()){
        const h=row.w*9/16;
        for(const [col,src] of row.pictures.entries()){
          const image=new Image();image.src=src;await image.decode();
          const x=24+col*758,y=144+i*285;
          const [x0,y0,x1,y1]=row.clip;
          const cx=(x0+x1)/2-row.w+image.width,cy=(y0+y1)/2-h+image.height;
          const left=Math.max(0,Math.min(image.width-48,Math.round(cx)-24));
          const top=Math.max(0,Math.min(image.height-44,Math.round(cy)-22));
          text(x,y-11,16,row.team==='cyan'?'#ace2f3':'#f8cd91',
            row.name+'    ·    '+row.team+'    ·    '+row.w+' × '+h);
          ink.imageSmoothingEnabled=true;
          ink.drawImage(image,x,y,480,225);
          ink.strokeStyle='#f9db8f';ink.lineWidth=1.5;
          ink.strokeRect(x+480*left/image.width,y+225*top/image.height,480*48/image.width,225*44/image.height);
          ink.imageSmoothingEnabled=false;
          ink.drawImage(image,left,top,48,44,x+490,y,240,220);
          const marker=x+490+(cx-left)*5;
          fill(marker-1,y+161,2,22,'#ffdc8d');
          ink.fillStyle='#ffdc8d';ink.beginPath();
          ink.moveTo(marker-6,y+182);ink.lineTo(marker+6,y+182);ink.lineTo(marker,y+189);ink.fill();
        }
      }
      return c.toDataURL();
    }""", rows)


def capture(game, out, receipt, compare):
    previous = json.loads((compare/'summary.json').read_bytes()) if compare else None
    if previous:
        verify(previous)
        verify_images(previous, compare)

    def study(page, result):
        result['sweeps'] = page.evaluate(SWEEP, dict(sizes=SIZES,teams=filament.TEAMS,profiles=PROFILES))
        if previous:
            result['comparison'] = comparison(page, compare, previous, result['plates'])

    report, result = filament.run_browser(game, out, receipt, compare, study=study)
    images = {k+'.png': v for k,v in result.pop('plates').items()}
    images['gallery.webp'] = result.pop('gallery')
    result.pop('contact')
    if previous:
        images['comparison.png'] = result.pop('comparison')
    files = {k:b64decode(v.split(',')[1]) for k,v in images.items()}
    report.update(result, images={k:filament.digest(v) for k,v in files.items()})
    verify(report, previous)
    for name,data in files.items():
        (out/name).write_bytes(data)
    verify_images(report, out)
    (out/'summary.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    n = sum(len(r['clipped']) for r in report['sweeps'])
    print(f'Checked 1,068 poses, four scoped views and 1,560 moving reload samples. {n} moving frames clipped.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--compare', type=Path, help='Directory with the newly sampled Filament control')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions')
    capture(args.game, args.out, args.receipt, args.compare)

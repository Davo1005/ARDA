"""Inspect isolated ARDA draw, turn and landing poses from a checked player package."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from filament_edges import PROFILES, TEAMS, SPLIT

SIZES = ((320, 568), (568, 320), (1280, 540))
MOTION = ('no-preference', 'reduce')

REPLAY = """async ({sizes,teams,profiles})=>{
  const {HeldDeviceView}=await import('/loadout-view.js');
  const {playableTiles,isFirearm}=await import('/assets/loadout/ui/device-tiles.js');
  const c=document.createElement('canvas'),ctx=c.getContext('2d',{willReadFrequently:true});
  const draw=ctx.drawImage.bind(ctx),rows=[],surfaces=new WeakMap();
  const sheet=document.createElement('canvas'),ink=sheet.getContext('2d');
  sheet.width=1080;sheet.height=sizes.length*2*156;
  ink.fillStyle='#42535c';ink.fillRect(0,0,sheet.width,sheet.height);
  ink.font='14px sans-serif';ink.fillStyle='#ffffff';
  let layers=[];
  ctx.drawImage=(...args)=>{layers.push({args,matrix:ctx.getTransform()});draw(...args)};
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
  const guns=playableTiles.filter(t=>isFirearm(t.slot));
  function equip(tile){
    const {slot,key}=tile,[capacity,duration]=profiles[slot-18];
    return {activeSlot:slot,deviceKey:key,activeSkinId:key+'-base',longAmmo:{capacity,loaded:4,
      reserve:capacity*2,reloading:false,reloadDurationMs:duration,reloadRemainingMs:0,
      reloadStartedSequence:0,reloadCompletedSequence:0}};
  }
  for(const [size,[w,h]] of sizes.entries()){
    c.width=w;c.height=h;
    // The empty frame around the mask keeps the flood fill from wrapping between rows.
    const stride=w+2,mask=new Uint8Array(stride*(h+2)),queue=new Int32Array(w*h);
    const neighbors=[-1,1,-stride,stride,-stride-1,-stride+1,stride-1,stride+1];
    // Verify contact between the independently transformed glove and magazine.
    const probe=document.createElement('canvas');
    probe.width=w;probe.height=h;
    const sampler=probe.getContext('2d',{willReadFrequently:true});
    function raster({args,matrix}){
      sampler.resetTransform();sampler.clearRect(0,0,w,h);
      sampler.setTransform(matrix);sampler.drawImage(...args);
      return sampler.getImageData(0,0,w,h).data;
    }
    function contact(){
      if(layers.length===1)return [0,0,0];
      const mag=raster(layers[0]),palm=raster(layers[2]);
      let m=0,p=0,n=0;
      for(let k=3;k<mag.length;k+=4){
        if(mag[k]>=96)m++;
        if(palm[k]>=96)p++;
        if(mag[k]>=96&&palm[k]>=96)n++;
      }
      return [m,p,n];
    }
    function measure(){
      const pix=ctx.getImageData(0,0,w,h).data;
      let clear=Infinity,area=0,bottom=0,right=0;
      for(let j=0;j<h;j++)for(let i=0;i<w;i++){
        if(pix[4*(j*w+i)+3]<96)continue;
        mask[(j+1)*stride+i+1]=1;
        clear=Math.min(clear,(i-w/2)**2+(j-h/2)**2);
        area++;if(i===w-1)right++;if(j===h-1)bottom++;
      }
      let biggest=0,second=0,floating=0;
      for(let i=0;i<mask.length;i++){
        if(!mask[i])continue;
        let n=1,anchored=false;
        queue[0]=i;mask[i]=0;
        for(let j=0;j<n;j++){
          const p=queue[j];
          if(p>=h*stride||p%stride===w)anchored=true;
          for(let k=0;k<8;k++){
            const adj=p+neighbors[k];
            if(mask[adj]){queue[n++]=adj;mask[adj]=0}
          }
        }
        if(n>biggest){second=biggest;biggest=n}else second=Math.max(second,n);
        if(!anchored)floating=Math.max(floating,n);
      }
      return {area,clear:+Math.sqrt(clear).toFixed(2),bottom,right,second,floating};
    }
    for(const [i,team] of teams.entries())for(const [index,tile] of guns.entries()){
      const {slot}=tile;
      const base={id:'C1',team,modelId:'fitter',spawnSequence:1,x:-15,y:0,z:-8,grounded:true,
        yaw:Math.PI/2,pulseSequence:0,landingSequence:0,lastLongUse:null,...equip(tile)};
      const held=new HeldDeviceView(),poses={};
      let cold;
      function paint(tag,p,t){
        const kick=held.observe(p,t),frame=held.frame(ctx,p,t,1,kick);
        ctx.clearRect(0,0,w,h);layers=[];held.draw(ctx,p,t,1,kick,frame);
        if(!frame?.sprite.gun||!ctx.getTransform().isIdentity||![1,3].includes(layers.length))
          throw Error('unexpected frame '+slot+'/'+tag);
        if(!tag)return;
        if(!cold)cold=frame.sprite;
        if((p.activeSlot===slot)!==(cold===frame.sprite))throw Error('stale hand '+slot+'/'+tag);
        let cuts=0;
        for(const {args:[layer,u,v,sx,sy],matrix} of layers)for(const [a,b] of edges(layer)){
          const {x,y}=matrix.transformPoint({x:u+a*sx/layer.width,y:v+b*sy/layer.height});
          if(x>=2&&y>=2&&x<w-2&&y<h-2)cuts++;
        }
        const sprite=frame.sprite,[mx,my]=sprite.longTip;
        const point=layers[0].matrix.transformPoint({x:frame.x+mx*frame.unit/sprite.scale,
          y:frame.y+my*frame.unit/sprite.scale});
        const tip=+Math.min(point.x,point.y,w-point.x,h-point.y).toFixed(2);
        poses[tag]={cuts,layers:layers.length,tip,...measure(),contact:contact()};
        const col=['cold','redraw','run31','run62'].indexOf(tag);
        if(col>=0&&slot===[[18,19],[31,25],[26,27]][size][i]){
          const x=270*col,y=(size*2+i)*156;
          ink.fillText([team,w+'x'+h,slot,tag].join(' / '),x+8,y+18);
          const ratio=155/frame.unit;
          ink.drawImage(c,x+265-w*ratio,y+150-h*ratio,w*ratio,h*ratio);
        }
      }
      paint('cold',base,1000);
      const running={...base,x:-14.8,sprinting:true};
      paint('',running,1050);
      paint('sprint',{...running,x:-14.1,yaw:3.03},1210);
      const other=equip(guns[(index+1)%guns.length]);
      paint('',{...running,...other,x:-13.9,yaw:-3.08},1260);
      paint('switch',{...running,x:-13.7,yaw:-1.95},1310);
      const air={...base,grounded:false,x:-13.4,y:.45,yaw:-.81};
      paint('air',air,1370);
      const land={...base,landingSequence:1,x:-13,yaw:.24};
      paint('',land,1610);
      paint('impact',{...land,x:-12.7,yaw:1.44},1682);
      const brace={...land,crouching:true,x:-12.6,yaw:2.63};
      paint('',brace,1750);
      paint('brace',{...brace,x:-12.2,yaw:-2.27},1930);
      paint('',{...brace,...other,x:-12.1},1960);
      paint('draw',{...brace,x:-12,yaw:-1.1},2000);
      const ammo=base.longAmmo;
      const reload={...brace,longAmmo:{...ammo,reloading:true,reloadStartedSequence:1,
        reloadRemainingMs:Math.round(ammo.reloadDurationMs*.56)}};
      paint('check',reload,2000+Math.round(ammo.reloadDurationMs*.44));
      const fresh={...base,spawnSequence:2};
      paint('reset',fresh,3000);
      const run={...fresh,sprinting:true,x:-14.8};
      paint('',run,3050);
      const jump={...run,x:-14,y:.77,grounded:false,yaw:-2.04};
      paint('',jump,3230);
      paint('apex',{...jump,x:-12.5,y:1.2,yaw:.22},3550);
      const touchdown={...run,x:-11.4,landingSequence:1,yaw:-2.82};
      paint('',touchdown,3690);
      paint('',{...touchdown,...other,x:-11.16},3710);
      paint('redraw',{...touchdown,x:-10.95,yaw:2.63},3762);
      for(const [i,prog] of [.31,.44,.62,.73].entries()){
        const p={...touchdown,x:-10.6+i*.8,yaw:i-1,
          longAmmo:{...ammo,reloading:true,reloadStartedSequence:1,
          reloadRemainingMs:Math.round(ammo.reloadDurationMs*(1-prog))}};
        paint('run'+Math.round(prog*100),p,3875+Math.round((prog-.31)*ammo.reloadDurationMs));
      }
      paint('cancel',{...touchdown,...other,x:-7,yaw:3.12},4700);
      paint('return',{...touchdown,x:-6.73,yaw:-2.23},4740);
      rows.push({w,team,slot,poses});
    }
  }
  return {rows,image:sheet.toDataURL('image/webp',.94)};
}"""


def digest(raw):
    return sha256(raw).hexdigest()


POSES = ('cold', 'sprint', 'switch', 'air', 'impact', 'brace', 'draw', 'check', 'reset', 'apex',
         'redraw', 'run31', 'run44', 'run62', 'run73', 'cancel', 'return')
FIELDS = ('cuts', 'layers', 'tip', 'area', 'clear', 'bottom', 'right', 'second', 'floating', 'contact')
RELOAD = {'check', 'run31', 'run44', 'run62', 'run73'}


def compact(report):
    report.update(sizes=SIZES, poses=POSES, fields=FIELDS)
    for rows in report['frames'].values():
        for row in rows:
            samples = row['poses']
            assert set(samples) == set(POSES)
            row['poses'] = [[samples[tag][field] for field in FIELDS] for tag in POSES]


def verify(data, folder):
    """Validate exported silhouettes and contact measurements without a browser."""
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    assert tuple(data['fields']) == FIELDS and tuple(data['poses']) == POSES
    assert tuple(map(tuple, data['sizes'])) == SIZES
    assert set(data['images']) == {motion+'.webp' for motion in MOTION}
    assert set(data['frames']) == set(MOTION)
    for key, length in [('commit', 40), ('archiveSha256', 64), ('serverSha256', 64)]:
        assert len(data[key]) == length and all(c in '0123456789abcdef' for c in data[key])
    expected = {(w, team, slot) for w, _ in SIZES for team in TEAMS for slot in range(18, 35)}
    for motion, rows in data['frames'].items():
        name = motion+'.webp'
        assert digest((Path(folder)/name).read_bytes()) == data['images'][name]
        assert len(rows) == len(expected)
        assert {(r['w'], r['team'], r['slot']) for r in rows} == expected
        for row in rows:
            w, slot = row['w'], row['slot']
            h = dict(SIZES)[w]
            moving = motion == 'no-preference'
            assert len(row['poses']) == len(POSES)
            cold_tip = row['poses'][0][FIELDS.index('tip')]
            for tag, sample in zip(POSES, row['poses']):
                key = motion, w, row['team'], slot, tag
                cuts, layers, tip, area, clear, bottom, right, second, floating, contact = sample
                assert cuts == floating == 0, key
                assert 0 <= second < area/2 and 0 < bottom <= w and 0 <= right <= h, key
                assert 1000 < area < w*h and 10 < clear <= max(w,h) and 10 < tip <= min(w,h)/2, key
                if tag == 'reset' or (not moving and tag != 'cancel'):
                    assert tip == cold_tip, key
                if moving and tag in {'switch', 'redraw', 'return'}:
                    assert tip != cold_tip, key
                split = moving and slot in SPLIT and tag in RELOAD
                assert layers == (3 if split else 1), key
                if not split:
                    assert contact == [0, 0, 0], key
                    continue
                magazine, palm, overlap = contact
                assert 0 <= overlap <= min(magazine, palm) <= max(magazine, palm) <= w*h, key
                # At full withdrawal most support hands travel below the canvas.
                if slot != 25 and tag in {'check', 'run44'}:
                    assert max(magazine, palm) <= 8, key
                else:
                    assert overlap >= 100, key


def save(data, folder):
    compact(data)
    verify(data, folder)
    (folder/'summary.json').write_bytes((json.dumps(data, separators=(',', ':'))+'\n').encode())
    print('Checked', sum(len(rows) for rows in data['frames'].values())*len(POSES), 'poses.')


def capture(game, receipt, out):
    from playwright.sync_api import sync_playwright
    import verify_web_package as package
    game, out = game.resolve(), out.resolve()
    record = json.loads(receipt.read_bytes())
    inventory = (game/'SHA256SUMS').read_bytes()
    assert digest(inventory) == record['inventorySha256']
    expected = {line[66:]:line[:64] for line in inventory.decode().splitlines()}
    expected['SHA256SUMS'] = digest(inventory)
    assert package.hashes(game) == expected and expected[package.DLL] == record['serverSha256']
    report = dict(commit=record['commit'], archiveSha256=record['sha256'],
                  serverSha256=record['serverSha256'], frames={}, images={})
    out.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=out) as tmp, sync_playwright() as pw:
        work = Path(tmp)
        with package.local_game(work, game, package.environment(work)) as server, pw.chromium.launch(
                channel='chrome', args=['--mute-audio', '--disable-background-networking']) as browser:
            report['chrome'] = browser.version
            errors = []
            for motion in MOTION:
                page = browser.new_page(reduced_motion=motion)
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.goto(f'http://127.0.0.1:{server.port}/health')
                result = page.evaluate(REPLAY, dict(sizes=SIZES, teams=TEAMS, profiles=PROFILES))
                page.close()
                report['frames'][motion] = result['rows']
                raw = b64decode(result['image'].split(',')[1])
                name = motion+'.webp'
                report['images'][name] = digest(raw)
                (out/name).write_bytes(raw)
                print(motion, len(result['rows']))
            assert not errors, errors
    save(report, out)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--receipt', required=True, type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable Python assertions')
    capture(args.game, args.receipt, args.out)

"""Replay Loomlight Tideworks sights and signed Skiff movement on the published WebGL renderer."""
import argparse
import base64
import hashlib
import io
import math
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from afterrain_visibility import isolate
from lampline_check import OPEN, load
from rainfold_visibility import character, write

LOOM = Path(__file__).resolve().parents[1] / "verification/arda-worlds/loomlight"

# The same projection and destination compositor used in the Loomlight masks.
# Draw peers first, leave their depth in place, clear only the colour attachment.
# Ordinary RGB measurements never clear the attachments mid-draw.
INSTALL = """()=>{
 const r=view.depot, rig=r.mechanics, gl=r.gl;
 const cv=document.createElement('canvas');cv.width=360;cv.height=204;
 const ctx=cv.getContext('2d',{willReadFrequently:true});
 window.measure=({q,smooth,snap})=>{
   const {actors,camera,target,timeMs}=q;
   const others=actors.filter(a=>a.id!==target),peer=actors.find(a=>a.id===target);
   if(others.length!==14||!peer)throw Error('Expected a full room');
   r.smoothSmallScreens=smooth;r.environmentDetail=1;
   const frame=roster=>{
     r.lastView=null;r.stillReady=false;
     ctx.clearRect(0,0,360,204);
     if (!r.draw(ctx,camera,roster,camera.yaw,timeMs,255,boardingEyeHeight(camera),[],view.floorAt.heightAt)
       || gl.getError() || r.surface.width!==360 || r.surface.height!==(smooth?408:204))
        throw Error('Wrong backing resolution or WebGL failure');
     return ctx.getImageData(0,0,360,204).data;
   };
   const draw=rig.draw;
   function alpha(bare){
     window.omitProp=bare?target:null;
     let called=0;
     try{
       rig.draw=function(eye,roster,now,heightAt){
         if(!roster.some(a=>a.id===target))throw Error('Actor culled');
         called++;draw.call(this,eye,roster.filter(a=>a.id!==target),now,heightAt);
         gl.clear(gl.COLOR_BUFFER_BIT);
         draw.call(this,eye,[peer],now,heightAt);return [];
       };
       const image=frame([...others,peer]);
       if(called!==1)throw Error('Missing rig');
       return image;
     }finally{rig.draw=draw;window.omitProp=null}
   }
   const full=alpha(false), body=alpha(true);
   const empty=frame(others), shot=frame([...others,peer]);
   let n=0,sum=0,b=0,rgb=0,peak=0,luma=0,strong=0;
   const pixels=[];
   for(let i=0;i<full.length;i+=4){
     if(body[i+3])b++;
     if(!full[i+3])continue;
     n++;sum+=full[i+3];
     const d=[0,1,2].map(k=>shot[i+k]-empty[i+k]);
     const max=Math.max(...d.map(Math.abs));
     if(max)rgb++;
     if(max>=6)strong++;
     peak=Math.max(max,peak);
     luma=Math.max(luma,Math.abs(.2126*d[0]+.7152*d[1]+.0722*d[2]));
     pixels.push([i/4,full[i+3],body[i+3],...d]);
   }
   const row={n,b,sum,rgb,peak,strong,luma:+luma.toFixed(2),pixels};
   if(snap)row.pic=cv.toDataURL().split(',')[1];
   return row;
 };
}"""


def static_cases(seats=None):
    depth = load(LOOM/'saffron-depth.json')
    references = load(LOOM/'colour-cases.json')['cases']
    blocked = load(LOOM/'saffron-controls.json')['all44BlockedA4ToC3']
    if seats is None:
        seats = depth['poses']
        keys = [*references, *blocked]
    else:
        # Same standing, occupied, 324 mm tangent offset as Loomlight Library.
        keys = ['a7>c5/SS/14']
    poses, groups = {}, {}
    for key in keys:
        pair, stance, i = key.split('/')
        source, target = pair.split('>')
        aim = depth['aims'][int(i)]
        dx,dz = (seats[target][a]-seats[source][a] for a in ('x','z'))
        distance = math.hypot(dx,dz)
        yaw = math.atan2(dx,dz)+(math.asin(aim['offset']/distance) if aim['chord']
                                 else math.atan2(aim['offset'],distance))
        if key in references:
            row = references[key]
            assert row['actualRecipient']==target and abs(row['yawRadians']-yaw)<1e-12
            yaw = row['yawRadians']
            group = 'C8' if source=='c8' else ('gain' if row['at360']['smooth'][0][0] else 'miss')
        elif key in blocked:
            group = 'blocked'
        else:
            group = 'library'
            assert abs(yaw+2.5138104630922684)<1e-12
        roster = {k:character(k,walkPhase=0,walkAmount=0,**p) for k,p in seats.items()}
        camera = roster.pop(source)
        camera.update(yaw=yaw,crouching=stance[0]=='C')
        roster[target]['crouching'] = stance[1]=='C'
        poses[key] = dict(camera=camera,actors=list(roster.values()),target=target,timeMs=4500)
        groups[key] = group
    return poses,groups


def sample(page, poses, keys, photos):
    result = {}
    for smooth, label in ((False,'off'),(True,'on')):
        result[label] = rows = {}
        ids = list(poses)
        for start in range(0,len(ids),10):
            batch = ids[start:start+10]
            answers = page.evaluate('xs=>xs.map(measure)',
                [dict(q=poses[k],smooth=smooth,snap=k in keys) for k in batch])
            for k,r in zip(batch, answers,strict=True):
                if 'pic' in r:
                    photos[k,label] = (Image.open(io.BytesIO(base64.b64decode(r.pop('pic')))).convert('RGB'),r)
                rows[k] = r
    return result


def summary(rows, groups):
    return {label:{g:dict(n=len(ks),mask=sum(readings[k]['n']>0 for k in ks),
                            body=sum(readings[k]['b']>0 for k in ks),
                            colour=sum(readings[k]['rgb']>0 for k in ks),
                            strong=sum(readings[k]['strong']>0 for k in ks))
                   for g in sorted(set(groups.values())) if (ks:=[k for k in groups if groups[k]==g])}
            for label,readings in rows.items()}


def scene(browser,url,world,partial=False):
    p=browser.new_page(viewport=dict(width=360,height=204))
    p.route('**/world-renderer.js*',isolate)
    p.goto(url.rstrip('/')+'/health')
    revision = p.evaluate(OPEN.replace('gyumri',world))
    p.evaluate(INSTALL.replace('others.length!==14||','') if partial else INSTALL)
    return p,revision


def occlusion(args):
    """Keep the same geometry and native shot. Hide selected teammates in the browser only."""
    data=load(args.native)
    probes={}
    for k,q in data['poses'].items():
        if not k.startswith('a7>c5/SS/') or data['labels'][k]['offsetMm'] not in (0,300,350,400):
            continue
        assert data['labels'][k]['victim']=='c5' and len(q['actors'])==15
        for omit in ('full','a3','a5','duel'):
            actors=[a for a in q['actors'] if (a['id']=='c5' if omit=='duel' else a['id']!=omit)]
            probes[k+'/'+omit]={**q,'actors':actors}
    assert len(probes)==80
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p,revision=scene(browser,args.url,'saffron-tideworks',partial=True)
        assert revision==data['revision']
        rows=sample(p,probes,[],{})
    result={mode:{k:[v['b'],v['n'],v['rgb'],v['peak']] for k,v in measurements.items()}
            for mode,measurements in rows.items()}
    if args.compare:
        assert result==load(args.compare/'occlusion.json')['rows']
    write(args.output/'occlusion.json',dict(revision=revision,
          method='Full roster, hide A3, hide A5, or show C5 alone. Browser only. Same room pulse.',
          columns=['body','withGear','colour','peakRGB'],rows=result))
    print('350 mm', {k:v for k,v in result['on'].items() if '/350/' in k})


def timeline(rows, labels):
    data = {}
    for key in sorted({k.rsplit('/',1)[0] for k in labels}):
        ids = sorted((k for k in labels if k.startswith(key+'/')),key=lambda k:labels[k]['tick'])
        assert [labels[k]['offsetMm'] for k in ids]==list(range(-550,551,50))
        def offsets(test):
            return [labels[k]['offsetMm'] for k in ids if test(k)]
        data[key] = dict(hit=offsets(lambda k:labels[k]['victim']=='c5'))
        for mode, result in rows.items():
            data[key][mode] = {metric:offsets(lambda k:result[k][metric]>0)
                               for metric in ('n','b','rgb','strong')}
    return data


def sheet(folder, photos, keys, labels):
    img = Image.new('RGB', (1120, 116 + len(keys)*173), '#122531')
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype('segoeui.ttf', 16)
        bold = ImageFont.truetype('segoeuib.ttf', 18)
    except OSError:
        bold = font = ImageFont.load_default()
    draw.text((18, 10), 'TIDEWORKS   /   A7 looking at C5   /   Both standing   /   Aim 15',
              font=bold, fill='#f8d598')
    draw.text((18, 38), 'The middle 46 x 20 pixels at 8x. Each step is 50 mm. RGB is the strongest change in one channel.',
              font=font, fill='#c5dde6')
    for j, title in enumerate(('Smoothing off', 'Smoothing on')):
        draw.text((18+546*j, 72), title, font=bold, fill='#f8d598')
    for i, k in enumerate(keys):
        y = 110 + i*173
        hit = labels[k]['victim']=='c5'
        mm = labels[k]['offsetMm']
        for j, m in enumerate(('off','on')):
            scene, row = photos[k,m]
            x = 18 + 546*j
            crop = scene.crop((157,92,203,112)).resize((368,160), Image.Resampling.NEAREST)
            img.paste(crop, (x,y))
            draw.text((x+380, y+7), f'{mm:+} mm', font=bold, fill='#effaff')
            draw.text((x+380, y+37), 'C5 hit' if hit else 'Blocked', font=font,
                      fill='#98f2c0' if hit else '#f8d598')
            draw.multiline_text((x+380,y+70), f"Body {row['b']} px\nWith gear {row['n']} px\nRGB {row['peak']} / 255",
                                font=font, fill='#c5dde6', spacing=5)
    img.save(folder/'samples.png')

def run(args):
    base,groups=static_cases()
    assert Counter(groups.values())==dict(C8=34,blocked=44,miss=10,gain=25)
    ledger=load(args.native)
    poses,labels=ledger['poses'],ledger['labels']
    assert len(poses)==len(labels)==230
    photos={}
    keys=['a7>c5/SS/15/'+str(mm) for mm in range(-50,451,50)]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page,revision=scene(browser,args.url,'saffron-tideworks')
        assert revision==ledger['revision']
        still=sample(page,base,[],photos)
        profile=summary(still,groups)
        print('Static',profile,flush=True)
        motion=sample(page,poses,keys,photos)
        moving=summary(motion,{k:'hit' if v['victim']=='c5' else 'noDamage' for k,v in labels.items()})
        print('Motion',moving,flush=True)
        delayed = {k:{**q, 'actors':[q['presented'] if a['id']==q['target'] else a
                                      for a in q['actors']]} for k,q in poses.items()}
        presented = sample(page,delayed,[],photos)
        presented_summary = summary(presented,{k:'hit' if v['victim']=='c5' else 'noDamage'
                                                 for k,v in labels.items()})
        print('Presented',presented_summary,flush=True)
        page.close()
        page,library=scene(browser,args.url,'cinder-library')
        spawns=page.evaluate("async()=> (await (await fetch('/assets/maps/cinder-library.json')).json()).spawns")
        seats={team[0]+str(i):p for team,items in spawns.items() for i,p in enumerate(items,1)}
        controls,_=static_cases(seats)
        cinder=sample(page,controls,[],photos)
        print('Library',summary(cinder,{'a7>c5/SS/14':'control'}),flush=True)
        record=dict(chrome=browser.version,revision=revision,library=library,
                    nativeSha256=hashlib.sha256(args.native.read_bytes()).hexdigest(),
                    method=('High, 360x204 Chrome WebGL. Off uses a native buffer, on uses 360x408. '
                            'Same terrain and occupied peer depth. n counts target alpha pixels, b removes only '
                            'attached equipment at fixed joints. RGB counts ordinary world layer pixels that change '
                            'with the target at alpha-covered positions. strong counts pixels changing by at least '
                            'six in one channel, the low end of historical recoveries, not a recognition threshold. '
                            'Pixels store linear index, full alpha, body alpha and signed RGB differences. '
                            'Timeline lists lateral millimetres in movement order, hit uses native victims. '
                            'Motion uses authority XYZ with sampled gait. Presented replaces only target XYZ '
                            'with the rendered remote pose. Desktop replay, no physical handset.'),
                    staticSummary=profile,movingSummary=moving,groups=groups,
                    static=still,motion=motion,timeline=timeline(motion,labels),cinder=cinder,
                    presented=presented,presentedTimeline=timeline(presented,labels),
                    presentedSummary=presented_summary)
        if args.compare:
            old=load(args.compare/'readability.json')
            for key in ('static','motion','timeline','presented','presentedTimeline','cinder'):
                assert old[key]==record[key], f'{key} changed'
            record['matched']=old['revision']
        write(args.output/'readability.json',record)
        sheet(args.output,photos,keys,labels)
        assert all(profile[m]['C8']['colour']==34 and not profile[m]['blocked']['mask'] for m in profile)
        assert profile['on']['gain']['colour']==25


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('native',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--compare',type=Path)
    parser.add_argument('--occlusion', action='store_true', help='Run the separate A5 omission probe')
    options=parser.parse_args()
    (occlusion if options.occlusion else run)(options)

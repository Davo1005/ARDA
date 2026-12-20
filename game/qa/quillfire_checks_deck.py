"""Look from the kiln story deck along live approaches, and back through the same cover."""
import gzip
import json
from math import atan2, pi
from pathlib import Path
from sys import argv

from goldspoke_checks_masks import ACTOR, SOFTWARE, OPEN, STRIDE, write, sync_playwright


def capture(url,root,stage):
    def native(kind):
        name=root/'native/sealed'/f'{stage}-east-{kind}.json.gz'
        return json.loads(gzip.decompress(name.read_bytes()))
    tracks=native('tracks')
    angles=native('yaw')
    yaw={p['id']:p['yaw'] for p in angles['paths'] if p['mode']=='east'}
    visits=json.loads((root/f'{stage}-story/rekindle.json').read_bytes())[0]['visits']
    cameras={v['step']:v['camera'] for v in visits if v['step'] in ('doors','left','right')}
    assert len(cameras)==3 and all((v['x'],v['y'],v['z'])==(16.78,1.4,-23) for v in cameras.values())
    anchor=dict(x=16.78,y=1.4,z=-23)
    rows={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        revision=page.evaluate("""async()=>{
          window.cornerEye=(await import('/movement-stance.js')).eyeHeight;
          window.GateMotion=(await import('/rival-motion.js')).RivalMotion;
          const map=await (await fetch('/api/arena?world=gyumri')).json();
          await view.setArena(map);
          const poses=[[16.78,-23],[20,-10.45],[24.72,-10.45]];
          if(!poses.every(([x,z])=>map.blocks.every(b=>Math.max(
             Math.abs(x-b.x)-b.w/2,Math.abs(z-b.z)-b.d/2)>.45)))
             throw Error('Observer or control lies in cover');
          return map.mapRevision;
        }""")
        assert revision==tracks['mapRevision']==angles['mapRevision']
        page.evaluate(SOFTWARE.replace('montreal','gyumri'))

        def inspect(key,eye,bearing,rival,team,heading,gait=(0,0)):
            cfg=dict(camera=dict(**eye,id='observer',yaw=bearing),
                     targets=[dict(x=rival['x'],z=rival['z'],crouching=c) for c in (False,True)],
                     model='fitter',base=rival['y'],slot=19,targetTeam=team,heading=heading,
                     amount=gait[0],phase=gait[1])
            gpu=page.evaluate(ACTOR,cfg)['samples']
            cpu=page.evaluate('config=>frostActor(config)',cfg)
            assert len(gpu)==6 and len(cpu)==2 and key not in rows
            rows[key]=dict(pose=cfg,webgl=gpu,canvas=cpu)

        for path in tracks['paths']:
            key=path['id']
            if path['mode']!='east' or key[:2] not in ('c1','a1'):
                continue
            gait=page.evaluate(STRIDE,path['samples'])
            low,high=path['rampTick'],path['deckTick']
            for tick in (low-14,low+1,(low+high)//2,high-4,high+2):
                t,x,y,z,surface=path['samples'][tick][:5]
                assert t==tick
                point=dict(x=x,y=y,z=z)
                for name,cam in cameras.items():
                    inspect(f'{key}/{tick}/{surface}/{name}',anchor,cam['yaw'],point,
                            path['team'],yaw[key][tick],gait[tick])
                angle=atan2(anchor['x']-x,anchor['z']-z)
                inspect(f'{key}/{tick}/{surface}/reverse',point,angle,anchor,
                        'cyan' if path['team']=='amber' else 'amber',angle+pi)
        for x in (20,24.72):
            point=dict(x=x,y=0,z=-10.45)
            for team,a,b in [('amber',anchor,point),('cyan',point,anchor)]:
                angle=atan2(b['x']-a['x'],b['z']-a['z'])
                inspect(f'cover/{x}/{team}',a,angle,b,team,angle+pi)
    assert len(rows)==84
    assert all(not s['visible'] for k,r in rows.items() if k.startswith('cover/') for s in r['webgl']+r['canvas'])
    write(root/f'{stage}-deck.json',dict(revision=revision,rows=rows))
    print('Deck, incline, ground and house controls',len(rows))


if __name__=='__main__':
    capture(argv[1],Path(argv[2]),argv[3])

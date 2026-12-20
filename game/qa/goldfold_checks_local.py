"""Check market and yard actors plus the two courier assignments in WebGL and software."""
from math import atan2, pi
from pathlib import Path
from sys import argv
from playwright.sync_api import sync_playwright

from goldspoke_checks_masks import ACTOR, SETUP, SOFTWARE, OPEN, STRIDE, fields, write
from lampline_check import load

# Use the archived street cameras, then straddle door frames, rails and counters.
GROUPS={
    'fish': [((39,-12.05),(x,-4.4)) for x in (37.85,39,40.1)]
          + [((39,-4.4),(x,2.6)) for x in (36.3,39,41.7)]
          + [((39,2.6),(48.75,2.6))],
    'curtain': [((x,2.6),(48.75,-5.05)) for x in (45.4,46.9,48.75,51.5,52.6)],
    'counter': [((x,-5.05),(x,-8.09)) for x in (47.85,48.3,48.75,49.55,50.78,51.2)]
             + [((x,-2.6),(48.75,-8.09)) for x in (47.12,48.75,50.55)],
    'lane': [((48.75,z),(53.075,z)) for z in (-5.05,-4.76,-4.69,-3.66,-2.66,-2.58)]
          + [((48.75,-5.05),(53.075,-3.66)),((53.075,-3.66),(53.075,-11.36))],
    'turn': [((53.075,z),(48.75,-11.36)) for z in (-8.48,-9.48,-9.92,-10.24,-10.54)],
    'lantern': [((53.075,z),(48.75,-11.36)) for z in (-12.94,-12.68,-12.42,-12,-11.36,-10.87,-10.45)]
             + [((53.075,-11.36),(x,-11.92)) for x in (46.73,47.15,48.75,49.56,50.28,51.18)],
    'yard': [((46.05,-11.36),(51.45,z)) for z in (-11.92,-11.36,-10.58)]
          + [((48.75,-11.36),(x,-10.51)) for x in (46.02,47.15,50.28,51.48)]
          + [((48.75,-11.36),(48.75,-5.05))],
    'return': [((44.71,z),(48.75,-11.36)) for z in (-12.98,-12.62,-12.4,-11.99,-11.36,-10.58,-10.24,-9.87)]
            + [((44.71,-11.36),(x,-11.92)) for x in (46.76,47.15,48.75,50.28)]
            + [((39,-12.05),(44.71,-11.36))],
}
PAIRS={f'{site}/{n}':pair for site,group in GROUPS.items() for n,pair in enumerate(group)}
TICKS=(34,35,36,37,38,119,120,235,236,255,256,257,258,260,261,302,303,305,338,339,340,341,371,372,484)


def capture(page,path,stage):
    points=sorted({p for pair in PAIRS.values() for p in pair})
    result=page.evaluate(SETUP.replace('montreal','tokyo'),points)
    page.evaluate(SOFTWARE.replace('montreal','tokyo'))
    page.evaluate("async()=>{window.GateMotion=(await import('/rival-motion.js')).RivalMotion}")
    rows=result['results']={}

    def examine(key,a,b,team,low,walk=None):
        yaw=atan2(b['x']-a['x'],b['z']-a['z'])
        camera=dict(**fields(a,'x','y','z'),yaw=yaw,crouching=low,id='observer')
        amount,phase=walk or (0,0)
        config=dict(camera=camera,targets=[dict(**fields(b,'x','z'),crouching=c) for c in (False,True)],
                    model='fitter' if walk else 'wayfinder',base=b['y'],slot=19,targetTeam=team,
                    amount=amount,phase=phase,heading=b.get('yaw',yaw+pi))
        webgl=page.evaluate(ACTOR,config)['samples']
        canvas=page.evaluate('config=>frostActor(config)',config)
        assert key not in rows and len(webgl)==6 and len(canvas)==2
        assert all(s['silhouette']>0 and s['visible']<=s['silhouette'] for s in webgl),key
        rows[key]=dict(config=config,webgl=webgl,canvas=canvas)

    for name,pair in PAIRS.items():
        a,b=[dict(x=x,y=0,z=z) for x,z in pair]
        for team,p,q in [('amber',a,b),('cyan',b,a)]:
            for stance in 'SC':
                examine(f'{name}/{team}/{stance}',p,q,team,stance=='C')
    for policy in ('contact','parked'):
        feed=load(path/f'{stage}-coil-{policy}.json')
        assert result['revision']==feed['mapRevision']
        for r in feed['assignments']:
            frames=r['samples']
            if (frames[0]['cyan']['id'],frames[0]['amber']['id'])!=('c2','a2'):
                continue
            for side,enemy in [('cyan','amber'),('amber','cyan')]:
                seq=[[f['tick'],*(f[enemy][k] for k in ('x','y','z'))] for f in frames]
                gait=page.evaluate(STRIDE,seq)
                for t in TICKS:
                    f=frames[t]
                    assert f['tick']==t and (f['cyan']['id'],f['amber']['id'])==('c2','a2')
                    examine(f"{policy}/{r['cyanMark']}/{side}/{t}",f[side],f[enemy],enemy,False,gait[t])
    assert len(rows)==4*len(PAIRS)+8*len(TICKS)
    return result


if __name__=='__main__':
    if argv[1]=='fixtures':
        write(Path(argv[2]),PAIRS)
    else:
        with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
            page=chrome.new_page()
            page.goto(argv[1].rstrip('/')+'/health')
            page.evaluate(OPEN)
            write(Path(argv[2]),capture(page,Path(argv[3]),argv[4]))

"""Check how far an actor travels before facing the new walking direction."""
from math import atan2, sin, cos, degrees, hypot
from waypane_delivery import DELAYS, angle
from towline_burst import clock

CAPS=(None,1080,1800,2160,2400,2700)


def departures(frames):
    for i in range(2,len(frames)):
        for j in range(1,4):
            first,rest,target=(f['samples'][j]['peer'] for f in frames[i-2:i+1])
            if not all(p['isBot'] and not p['snapYaw'] for p in (first,rest,target)):
                continue
            if first['spawnSequence']!=rest['spawnSequence'] or rest['spawnSequence']!=target['spawnSequence']:
                continue
            if first['walkYaw'] or rest['walkYaw'] or not target['walkYaw']:
                continue
            if first['x']!=rest['x'] or first['z']!=rest['z']:
                continue
            dx,dz=target['x']-rest['x'],target['z']-rest['z']
            if not hypot(dx,dz):
                continue
            yield i,j,atan2(dx,dz)


def profile(frames,delays,i,j,cap):
    arrivals={k:tick//3 for tick,k,arrived in clock([f['ms']for f in frames],delays,60)if arrived}
    ms=arrivals[i]
    prev=frames[i-1]['samples'][j]['peer']
    source=prev['yaw']
    origin=target=source
    at=move_at=0
    x=u=prev['x']
    z=v=prev['z']
    span=50
    arc=0
    k=i
    reverse=0
    walk=[]
    for dt in range(0,201):
        blend=min(1,(dt-at)/span)
        yaw=target if blend==1 else origin+arc*blend
        progress=min(1,(dt-move_at)/50)
        a=x+(u-x)*progress
        b=z+(v-z)*progress
        if k<len(frames) and arrivals[k]==ms+dt:
            actor=frames[k]['samples'][j]['peer']
            assert actor['walkYaw']
            if (actor['x'],actor['z'])!=(u,v):
                move_at=dt
                x,z,u,v=a,b,actor['x'],actor['z']
            same=cap and span>50 and dt<at+span and at==0 and abs(actor['yaw']-target)<1e-10
            if actor['yaw']!=target and not same:
                origin,target=yaw,actor['yaw']
                arc=atan2(sin(target-origin),cos(target-origin))
                at=dt
                span=50 if k==i and not cap else max(50,abs(degrees(arc))*1000/(cap if k==i else 1080))
            k+=1
        if dt:
            dx,dz=a-walk[-1][1],b-walk[-1][2]
            if dx*sin(yaw)+dz*cos(yaw)<0:
                reverse+=hypot(dx,dz)*1000
        walk.append((yaw,a,b,angle(yaw,target)))
    return dict(reverseMm=round(reverse,3),alignMs=next(n for n,r in enumerate(walk) if r[-1]<=5),
                peakPerMs=round(max(angle(x[0],y[0])for x,y in zip(walk,walk[1:])),6),
                error50=round(walk[50][3],5))


def trial(tables):
    results=[]
    for b,t in enumerate(tables):
        frames=t['frames']
        for i,j,direction in departures(frames):
            assert angle(direction,frames[i]['samples'][j]['peer']['yaw'])<.00001
            for label,delays in DELAYS.items():
                cases=[profile(frames,delays,i,j,c)for c in CAPS]
                results.append(dict(room=b,index=i,slot=j,schedule=label,cases=cases))
    assert len(results)==21
    return results

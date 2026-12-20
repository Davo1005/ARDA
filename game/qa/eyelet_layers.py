"""Verify every edge exposed by the market sign cutouts and draw the actual game faces."""
import argparse
from collections import Counter
from gzip import decompress
from hashlib import sha256
import json
from math import atan2, degrees, dist, isclose
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]/'verification/arda-worlds/eyelet'
CENTRES = dict(eye=-15.59, boat=-16.825, drop=-18.06)


def load(tag):
    return json.loads(decompress((HERE/'views'/(tag+'.json.gz')).read_bytes()))['audit']['print']


def signs(art):
    groups = art['groups']
    images = {name:[] for name in CENTRES}
    other = []
    for i,f in enumerate(art['faces']):
        vertices = [art['vertices'][j] for j in f['indices']]
        material = f['material']
        if groups['bench']<=i<groups['market']:
            match = [name for name,x in CENTRES.items() if all(abs(v[0]-x)<.531 for v in vertices)]
            if match:
                name, = match
                images[name].append((material,vertices))
                continue
        other.append((material,vertices))
    return images,other


def edges(points):
    return list(zip(points,points[1:]+points[:1]))


def area(points):
    return sum(x*v-y*u for (x,y),(u,v) in edges(points))/2


def clearance(a,b,p):
    return ((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]))/dist(a,b)


def outline(face,centre):
    return [(round((p[0]-centre)*1000,6),round((p[1]-1.405-(-14.2-centre)/3)*1000,6))
            for p in face[1]]


def ring(filled,panels,front,centre):
    outer = outline(filled,centre)
    assert area(outer)>0
    z, = {v[2] for v in filled[1]}
    face_z, = {v[2] for v in front[1]}
    assert face_z>z
    lines = Counter()
    remaining = 0
    for panel in panels:
        assert panel[0]==filled[0] and all(v[2]==z for v in panel[1])
        points = outline(panel,centre)
        # Every fan triangle must be front-facing. No diagonal crosses a cutout.
        assert len(points)==5
        for a,b in edges(points):
            assert all(clearance(a,b,p)>0 for p in points if p not in (a,b))
        lines.update(edges(points))
        remaining += area(points)
    boundary = lines - Counter({(b,a):n for (a,b),n in lines.items()})
    assert len(boundary)==12 and all(n==1 for n in boundary.values())
    for edge in edges(outer):
        assert boundary.pop(edge)==1
    opening = [(-417,-315),(-417,315),(417,315),(417,-315)]
    assert boundary==Counter(edges(opening))
    assert isclose(area(outer)-remaining, -area(opening))
    # Bound parallax to the solid front plate in every in-plane direction.
    inset = min(clearance(a,b,p) for a,b in edges(outline(front,centre)) for p in opening)
    gap = round(1000*(face_z-z),6)
    assert inset>34 and gap<=1.95
    return dict(beforeMm2=area(outer),afterMm2=remaining,removedMm2=-area(opening),
                overlapMm=round(inset,6),gapMm=gap,angleDegrees=round(degrees(atan2(inset,gap)),5))


def diagram(faces,x,palette,front):
    result=[]
    for i,face in enumerate(faces):
        points = outline(face,x)
        # The camera faces negative Z, so positive X is to the viewer's left.
        result.append([min(i*3//front,3) if i<=front else 4,palette[face[0]],
                       ' '.join(f'{-a:g},{-b:g}' for a,b in points)])
    return result


def build():
    old,new = load('before'),load('after')
    assert old['palette']==new['palette']
    original,rest = signs(old)
    changed,kept = signs(new)
    assert kept==rest
    art={}
    reports={}
    for name,x in CENTRES.items():
        a,b = original[name],changed[name]
        assert a[3:]==b[12:] and a[3][0]=='scInk'
        reports[name] = [ring(a[i],b[4*i:4*i+4],b[12],x) for i in range(3)]
        art[name] = {'before':diagram(a,x,old['palette'],3),'after':diagram(b,x,new['palette'],12)}
    measures = [row for layers in reports.values() for row in layers]
    before = sum(row['beforeMm2'] for row in measures)
    after = sum(row['afterMm2'] for row in measures)
    assert before-after==9*834*630
    counts = [sum(len(f['indices'])-2 for f in mesh['faces']) for mesh in (old,new)]
    assert counts==[555,609]
    js = ('window.eyeletArt='+json.dumps(art,separators=(',',':'))+';\n').encode()
    result = dict(layers=reports, triangles=counts, beforeMm2=before, afterMm2=after,
                  removedMm2=before-after, removedPercent=round((1-after/before)*100,3),
                  minimumAngle=min(r['angleDegrees'] for r in measures), unchangedOtherFaces=len(rest),
                  jsSha256=sha256(js).hexdigest())
    return result,js


def verify():
    result,js = build()
    assert json.loads((HERE/'layers.json').read_bytes())==result
    assert (HERE/'layers.js').read_bytes()==js
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--write',action='store_true')
    if cli.parse_args().write:
        summary,script=build()
        (HERE/'layers.json').write_bytes((json.dumps(summary,indent=2)+'\n').encode())
        (HERE/'layers.js').write_bytes(script)
    print({k:v for k,v in verify().items() if k!='layers'})

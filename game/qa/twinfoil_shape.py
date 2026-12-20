"""Check both stamps as built, including coplanarity, holes and edge contacts."""
from itertools import combinations
from math import hypot

EPS=1e-9


def edges(poly):
    return zip(poly,poly[1:]+poly[:1])


def gap(a,b):
    for poly in (a,b):
        for (x,y),(u,v) in edges(poly):
            nx,ny=y-v,u-x
            first,second=([nx*i+ny*j for i,j in shape] for shape in (a,b))
            overlap=min(max(first),max(second))-max(min(first),min(second))
            if overlap<=EPS*hypot(nx,ny):
                return True
    return False


def split(board):
    rest,sides=[],{-6.3982:[],-5.6018:[]}
    assert board['decoration'] and board['id']=='waypost-cues'
    for face in board['faces']:
        pts=[board['vertices'][idx] for idx in face['indices']]
        z=pts[0][2]
        if z not in sides or not all(abs(x-.9)<.25 and 1.25<y<1.64 for x,y,_ in pts):
            rest.append((face['material'],pts))
            continue
        assert all(k==z for _,_,k in pts)
        sides[z].append((face['material'],[(round(x-.9,10),round(y-1.447,10)) for x,y,_ in pts]))
    return rest,sides


def validate(tiles,wide):
    assert len(tiles)==(51 if wide else 49)
    area=0
    polygons=[p for _,p in tiles]
    for poly in polygons:
        for (x,y),(u,v) in edges(poly):
            assert abs(x)<=.206 and abs(y)<=.1925
            assert all((u-x)*(j-y)-(v-y)*(i-x)<-EPS for i,j in poly if (i,j) not in [(x,y),(u,v)])
            area+=(y*u-x*v)/2
    assert abs(area-.412*.385)<EPS and all(gap(a,b) for a,b in combinations(polygons,2))
    holes=[p for mat,p in tiles if mat=='wpInk' and len(p)==16]
    assert len(holes)==2
    for center in (-.117,.117):
        assert sum(all(abs(hypot(x-center,y)-.059)<EPS for x,y in p) for p in holes)==1
    if wide:
        for height,width in [(.078,.039),(.1325,.062),(.1765,.062)]:
            for sign in (-1,1):
                for side in (-1,1):
                    pt=(side*width,sign*height)
                    assert {'wpInk','wpAmber' if height<.1325 else 'wpLight'}<={m for m,p in tiles if pt in p}
    else:
        assert any(m=='wpInk' and all(abs(x)==.039 and abs(y)==.1925 for x,y in p) for m,p in tiles)
    return [(m,p) for m,p in tiles if all(abs(y)<=.078 for _,y in p) and max(abs(x) for x,_ in p)>.039]


def inspect(data):
    a,b=[data[k]['board'] for k in ('before','after')]
    assert [len(k['faces']) for k in (a,b)]==[425,429]
    assert [data[k]['fixed']['art']['stampFaces'] for k in ('before','after')]==[119,123]
    original,left=split(a)
    revised,right=split(b)
    assert original==revised
    for key in left:
        rings=validate(left[key],False)
        assert len(rings)==34 and rings==validate(right[key],True)
    return dict(planes=list(left),widthMm=412,heightMm=385,dividerMm=[78,124,124],
                holesPerPlane=2,radiusMm=59,overlaps=0,unchangedFacesOutside=len(original))

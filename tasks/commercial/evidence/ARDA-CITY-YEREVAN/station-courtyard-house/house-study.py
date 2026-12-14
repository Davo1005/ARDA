"""Studio / ARDA-CITY-YEREVAN. Editable geometry, furnishings, lighting and cameras.
Build with Python, NumPy and Pillow: python house-study.py. Capture the saved cameras with capture-views.cjs.
The GLB packs editable meshes, original material maps and the study cameras.
"""
from collections import defaultdict
from pathlib import Path
from io import BytesIO
import json
import math
import struct

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "tasks/engineering/arda-city-yerevan.md").is_file())
ASSETS = ROOT / "game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/yerevan"
PARTS = defaultdict(list)
GROUP = "Architecture"
MATERIALS = {}
CAMERAS = {}
SIZE = (1280, 800)


def material(name, color, repeat=1, grain=None, roughness=.83):
    MATERIALS[name] = dict(color=color, repeat=repeat, grain=grain, roughness=roughness)


def group(name):
    global GROUP
    GROUP = name


def polygon(points, mat, uv=None):
    pts = np.array(points, dtype=float)
    normal = np.cross(pts[1] - pts[0], pts[2] - pts[0])
    if np.linalg.norm(normal) < 1e-9:
        return
    if uv is None:
        axis = int(np.argmax(abs(normal)))
        axes = [(2, 1), (0, 2), (0, 1)][axis]
        if mat.startswith("plank") and axis == 1:
            axes = (2, 0)
        uv = pts[:, axes] / MATERIALS[mat]["repeat"]
    for i in range(1, len(pts) - 1):
        ids = [0, i, i+1]
        PARTS[GROUP, mat].append((pts[ids], np.asarray(uv)[ids]))


def box(x0, y0, z0, x1, y1, z1, mat):
    if min(x1-x0, y1-y0, z1-z0) < .0001:
        return
    p = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
         (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    for ids in [(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(3,7,6,2),(0,1,5,4)]:
        polygon([p[i] for i in ids], mat)


def lathe(x, y, z, profile, mat, segments=24):
    rings = [[(x+r*math.cos(i*math.tau/segments), y+h, z+r*math.sin(i*math.tau/segments))
              for i in range(segments)] for h,r in profile]
    for lo, hi in zip(rings,rings[1:]):
        for i in range(segments):
            j=(i+1)%segments
            polygon([lo[i],hi[i],hi[j],lo[j]],mat)
    if profile[-1][1] > .001:
        polygon(rings[-1][::-1],mat)


def strut(a,b,r,mat,sides=8):
    a,b=np.array(a),np.array(b)
    axis=b-a
    axis=axis/np.linalg.norm(axis)
    v=np.cross(axis, [0,1,0] if abs(axis[1])<.90 else [1,0,0])
    v=v/np.linalg.norm(v)
    w=np.cross(axis,v)
    offsets=[r*(math.cos(i*math.tau/sides)*v+math.sin(i*math.tau/sides)*w) for i in range(sides)]
    for i in range(sides):
        d,e=offsets[i],offsets[(i+1)%sides]
        polygon([a+d,a+e,b+e,b+d],mat)


def slab_with_openings(x0,x1,y0,y1,z0,z1,openings,mat):
    cuts=sorted(set([x0,x1]+[v for a,b,_,_ in openings for v in (a,b) if x0<v<x1]))
    for a,b in zip(cuts,cuts[1:]):
        holes=sorted((bottom,top) for left,right,bottom,top in openings if left<(a+b)/2<right)
        tail=y0
        for bottom,top in holes:
            box(a,tail,z0,b,min(bottom,y1),z1,mat)
            tail=max(tail,top)
        box(a,tail,z0,b,y1,z1,mat)


def material_images():
    size=768
    y,x=np.mgrid[:size,:size]
    rng=np.random.default_rng(912)
    def cloud(n):
        small=Image.fromarray(rng.integers(0,256,(n,n),dtype=np.uint8))
        return np.asarray(small.resize((size,size),Image.Resampling.BICUBIC)).astype(float)/255-.5
    raw=cloud(19)*.16+cloud(65)*.09+cloud(150)*.09+rng.normal(0,.025,(size,size))
    images={}
    for name, spec in MATERIALS.items():
        kind=spec["grain"]
        if kind is None:
            continue
        if kind=="kilim":
            images[name]=Image.open(ASSETS/"courtyard-kilim.jpg").convert("RGB").resize((768,512),Image.Resampling.LANCZOS)
            continue
        tex=1+raw.copy()
        if kind in ("tuff","pave"):
            rows=6 if kind=="tuff" else 4
            cols=3 if kind=="tuff" else 4
            h=size//rows
            w=size//cols
            row=y//h
            stagger=(row%2)*(w//2)
            mortar=np.minimum.reduce([(x+stagger)%w,w-1-(x+stagger)%w,y%h,h-1-y%h])
            tex+=.12*np.sin(7.3*row+6.2*((x+stagger)//w)**2+.7*((x+stagger)//w))
            tex=np.where(mortar<2, .57+raw*.3,tex)
            tex+=np.where((mortar>=2)&(mortar<5),.06,0)
            if kind=="tuff":
                pits=rng.random((size,size))>.977
                tex[pits]*=.68
        elif kind=="wood":
            tex+=.08*np.sin(y*.23+np.sin(x*.013+np.sin(y*.023))*2.8)+.06*np.sin(y*.77+np.sin(x*.019+y*.014))
            tex*=np.where(y%96<2,.70,1.0)
        elif kind=="linen":
            tex+=.04*np.cos(x*math.pi)+.04*np.sin(y*1.7)
        else:
            tex=1+raw*.58
        color=np.asarray(spec["color"],float)
        images[name]=Image.fromarray(np.uint8(np.clip(tex[...,None]*color,0,255)))
    return images


def export_glb(images):
    blob=bytearray()
    doc={"asset":{"version":"2.0","generator":"Studio · ARDA architectural study"},
         "scene":0,"scenes":[{"nodes":[]}],"nodes":[],"meshes":[],"materials":[],"cameras":[],
         "accessors":[],"bufferViews":[],"images":[],"textures":[],"samplers":[{"wrapS":10497,"wrapT":10497}]}
    def view(data):
        blob.extend(b"\0"*((-len(blob))%4))
        idx=len(doc["bufferViews"])
        doc["bufferViews"].append(dict(buffer=0,byteOffset=len(blob),byteLength=len(data)))
        blob.extend(data)
        return idx
    def accessor(data,typ):
        data=np.ascontiguousarray(data,dtype="<f4")
        a={"bufferView":view(data.tobytes()),"componentType":5126,"count":len(data),"type":typ}
        if typ=="VEC3":
            a.update(min=data.min(axis=0).astype(float).tolist(),max=data.max(axis=0).astype(float).tolist())
        doc["accessors"].append(a)
        return len(doc["accessors"])-1
    mat_index={}
    for name,spec in MATERIALS.items():
        mat_index[name]=len(doc["materials"])
        pbr=dict(metallicFactor=0,roughnessFactor=spec["roughness"])
        if name in images:
            output=BytesIO()
            images[name].save(output,"JPEG",quality=91)
            img=len(doc["images"])
            doc["images"].append(dict(name=name,bufferView=view(output.getvalue()),mimeType="image/jpeg"))
            doc["textures"].append(dict(source=img,sampler=0))
            pbr["baseColorTexture"]={"index":len(doc["textures"])-1}
        else:
            vals=(np.array(spec["color"])/255)**2.2
            pbr["baseColorFactor"]=[*vals.tolist(),1]
        doc["materials"].append(dict(name=name,pbrMetallicRoughness=pbr,doubleSided=True))
    def node(obj):
        idx=len(doc["nodes"])
        doc["nodes"].append(obj)
        doc["scenes"][0]["nodes"].append(idx)
    for label in dict.fromkeys(k[0] for k in PARTS):
        prim=[]
        for (key,mat),triangles in PARTS.items():
            if key!=label:continue
            p=np.array([v for v,_ in triangles])
            uv=np.array([u for _,u in triangles]).reshape(-1,2)
            n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            n/=np.maximum(1e-10,np.linalg.norm(n,axis=1,keepdims=True))
            prim.append(dict(attributes=dict(POSITION=accessor(p.reshape(-1,3),"VEC3"),NORMAL=accessor(np.repeat(n,3,axis=0),"VEC3"),
                         TEXCOORD_0=accessor(uv,"VEC2")),material=mat_index[mat]))
        node(dict(name=label,mesh=len(doc["meshes"])))
        doc["meshes"].append(dict(name=label,primitives=prim))
    for name,(eye,target,fov) in CAMERAS.items():
        up=np.array([0.,1,0])
        back=np.array(eye)-target
        back/=np.linalg.norm(back)
        right=np.cross(up,back)
        right/=np.linalg.norm(right)
        matrix=np.eye(4)
        matrix[:3,:3]=np.column_stack([right,np.cross(back,right),back])
        matrix[:3,3]=eye
        node(dict(name=name,camera=len(doc["cameras"]),matrix=matrix.T.flatten().tolist()))
        doc["cameras"].append(dict(name=name,type="perspective",perspective=dict(yfov=2*math.atan(math.tan(math.radians(fov/2))*SIZE[1]/SIZE[0]),aspectRatio=SIZE[0]/SIZE[1],znear=.04,zfar=200)))
    lights=[dict(name="Courtyard side sun",type="directional",color=[1,.90,.74],intensity=3.9)]
    back=-np.array(SUN,dtype=float)
    back/=np.linalg.norm(back)
    right=np.cross([0,1,0],back)
    right/=np.linalg.norm(right)
    matrix=np.eye(4)
    matrix[:3,:3]=np.column_stack([right,np.cross(back,right),back])
    node(dict(name="Courtyard side sun",matrix=matrix.T.flatten().tolist(),
              extensions={"KHR_lights_punctual":{"light":0}}))
    for x,z in DAYLIGHT_FILL:
        label="Court bounce "+str(len(lights))
        node(dict(name=label,translation=[x,2.53,z],extensions={"KHR_lights_punctual":{"light":len(lights)}}))
        lights.append(dict(name=label,type="point",color=[.93,.96,1.],intensity=27.4))
    doc["extensionsUsed"]=["KHR_lights_punctual"]
    doc["extensions"]={"KHR_lights_punctual":{"lights":lights}}
    doc["buffers"]=[dict(byteLength=len(blob))]
    jb=json.dumps(doc,ensure_ascii=False,separators=(",",":")).encode()
    jb+=b" "*((-len(jb))%4)
    blob.extend(b"\0"*((-len(blob))%4))
    out=struct.pack("<4sII",b"glTF",2,28+len(jb)+len(blob))+struct.pack("<I4s",len(jb),b"JSON")+jb+struct.pack("<I4s",len(blob),b"BIN\0")+blob
    (HERE/"courtyard-house.glb").write_bytes(out)


def chair(x,z,direction=1):
    box(x-.25,.43,z-.23,x+.25,.49,z+.23,"walnut")
    for dx in [-.19,.19]:
        for dz in [-.17,.17]:
            box(x+dx-.028,0,z+dz-.028,x+dx+.028,.45,z+dz+.028,"walnut")
        back=z+.19*direction
        box(x+dx-.035,.48,back-.034,x+dx+.035,.91,back+.034,"walnut")
    for h in [.64,.82]:
        box(x-.22,h,back-.025,x+.22,h+.07,back+.025,"walnut")


def table(x,z,w,d,h=.78):
    box(x-w/2,h-.065,z-d/2,x+w/2,h,z+d/2,"walnut")
    for dx in [-w/2+.12,w/2-.12]:
        for dz in [-d/2+.1,d/2-.1]:
            box(x+dx-.047,0,z+dz-.047,x+dx+.047,h-.05,z+dz+.047,"walnut")


def jug(x,h,z,scale=1,mat="terracotta"):
    profile=[(0,.075),(.025,.105),(.075,.145),(.155,.162),(.21,.13),(.255,.072),(.30,.062),(.32,.078),(.332,.074)]
    lathe(x,h,z,[(a*scale,b*scale) for a,b in profile],mat)
    lathe(x,h+.3321*scale,z,[(0,.052*scale),(.0005,.052*scale)],"shadow")
    for i in range(12):
        angle=-1.05+2.5*i/12
        end=-1.05+2.5*(i+1)/12
        def point(t): return (x+scale*(.105+.094*math.cos(t)),h+scale*(.195+.095*math.sin(t)),z)
        strut(point(angle),point(end),.015*scale,mat)


def pots_and_herbs(x,z,seed):
    r=np.random.default_rng(seed)
    lathe(x,0,z,[(0,.20),(.06,.22),(.47,.34),(.49,.365),(.54,.365),(.55,.32)],"terracotta")
    lathe(x,.55,z,[(0,.306),(.01,.3)],"soil")
    for i in range(17):
        top=np.array([x+r.uniform(-.34,.34),r.uniform(.75,1.14),z+r.uniform(-.28,.28)])
        base=np.array([x+.08*r.normal(),.55,z+.08*r.normal()])
        strut(base,top,.008,"sage",5)
        for a in [.48,.75,1.]:
            b=base+(top-base)*a
            ang=r.random()*math.tau
            t=b+[math.cos(ang)*.17,.08,math.sin(ang)*.17]
            side=np.array([-math.sin(ang)*.065,0,math.cos(ang)*.065])
            polygon([b,(b+t)/2+side+[0,.035,0],t,(b+t)/2-side], "leaf" if i%3 else "sage")


def planter_tree(x,z):
    group("Courtyard / tree in a stone bed")
    for dx,dz,w,d in [(0,-.67,1.52,.13),(0,.67,1.52,.13),(-.69,0,.13,1.24),(.69,0,.13,1.24)]:
        box(x+dx-w/2,0,z+dz-d/2,x+dx+w/2,.24,z+dz+d/2,"basalt")
    box(x-.61,0,z-.60,x+.61,.18,z+.60,"soil")
    r=np.random.default_rng(46)
    strut((x,.14,z),(x+.14,1.72,z-.04),.12,"bark",10)
    for i in range(19):
        ang=i*2.39996
        rad=r.uniform(.6,1.4)
        start=np.array([x+.11,r.uniform(.85,1.65),z])
        end=np.array([x+math.cos(ang)*rad,r.uniform(2.1,3.25),z+math.sin(ang)*rad])
        strut(start,end,.035 if i%3 else .058,"bark")
        for n in range(13):
            mid=start+(end-start)*r.uniform(.65,1.05)
            tip=mid+[r.uniform(-.32,.32),r.uniform(-.04,.37),r.uniform(-.32,.32)]
            strut(mid,tip,.011,"bark",5)
            for k in range(5):
                b=(tip+mid)/2 if k==0 else tip+r.normal(0,.08,3)
                phi=r.random()*math.tau
                endleaf=b+[.17*math.cos(phi),r.uniform(-.12,.1),.17*math.sin(phi)]
                side=np.array([-.048*math.sin(phi),.02,.048*math.cos(phi)])
                polygon([b,(b+endleaf)/2+side,endleaf,(b+endleaf)/2-side],"leaf" if k%3 else "sage")


def frame_window(cx,base,cz,width,height):
    """Open casement with a substantial wood frame and a slender glazing bar."""
    for off in [-width/2,width/2,0]:
        box(cx+off-.045,base,cz-.038,cx+off+.045,base+height,cz+.038,"teal")
    for h in [0,height*.69,height]:
        box(cx-width/2,base+h-.037,cz-.038,cx+width/2,base+h+.037,cz+.038,"teal")
    box(cx-width/2-.12,base-.075,cz-.16,cx+width/2+.12,base,cz+.31,"buff")


def rail(x0,x1,y,z,top=1.02):
    for x in np.arange(x0,x1+.01,.16):
        box(x-.012,y,z-.015,x+.012,y+top,z+.015,"iron")
    for h in [.10,top-.11,top]:
        box(x0-.018,y+h-.015,z-.022,x1+.018,y+h+.015,z+.022,"iron")
    # Paired lozenges repeat even in an oblique view of the apron.
    for x in np.arange(x0+.26,x1-.21,.45):
        a=(x,y+.23,z+.026); b=(x+.14,y+.49,z+.026)
        c=(x,y+.75,z+.026); d=(x-.14,y+.49,z+.026)
        for p,q in [(a,b),(b,c),(c,d),(d,a)]: strut(p,q,.012,"iron",5)


def default_materials():
    for name,col,period,grain in [
        ("rose",(190,133,111),2.9,"tuff"),("buff",(206,164,133),3.0,"tuff"),
        ("russet",(157,99,82),2.8,"tuff"),("basalt",(111,104,98),2.9,"pave"),
        ("pavers",(158,145,131),3.3,"pave"),("street",(123,121,116),3.6,"pave"),
        ("lime",(215,199,173),1.6,"plaster"),("teal",(58,94,87),1.4,"wood"),
        ("walnut",(125,87,57),1.6,"wood"),("plank",(150,113,81),2.4,"wood"),
        ("bark",(96,82,65),1.2,"wood"),("linen",(193,175,143),.55,"linen"),
        ("madder",(143,55,46),.55,"linen"),("indigo",(66,82,93),.65,"linen"),
        ("kilim",(255,255,255),1,"kilim"),("iron",(56,64,63),1,None),
        ("leaf",(80,109,65),1,None),("sage",(125,140,86),1,None),
        ("terracotta",(173,97,67),.5,"plaster"),("glaze",(68,116,114),1,None),
        ("soil",(85,68,53),1,None),("shadow",(55,47,42),1,None),("paper",(208,193,155),1,None)]:
        material(name,col,period,grain)

SUN=[.50,-.76,.80]
DAYLIGHT_FILL=[(-29.50,50.24),(-17.64,50.31),(-14.6,56.7)]
PLAN=json.loads((HERE/"house-layout.json").read_text(encoding="utf-8-sig"))
BLOCK={b["id"].removeprefix("residential-"):b for b in PLAN["blocks"]}
STOPS={s["name"]:s for s in PLAN["route"]}
DECK=PLAN["walkSurfaces"][1]["startY"]


def bounds(b):
    return (b["x"]-b["w"]/2,b["z"]-b["d"]/2,b["x"]+b["w"]/2,b["z"]+b["d"]/2)


def solid_block(name,mat):
    b=BLOCK[name]
    l,n,r,s=bounds(b)
    box(l,0,n,r,b["h"],s,mat)


def well():
    group("Court landmark / open masonry well")
    b=BLOCK["yard-well"]
    x,z=b["x"],b["z"]
    for j in range(3):
        for i in range(12):
            a=(i+j*.5)*math.tau/12+.007
            c=a+math.tau/12-.014
            r=.78 if j<2 else .82
            def p(ang,y,rad): return (x+rad*math.cos(ang),y,z+rad*math.sin(ang))
            lo=j*.28;hi=lo+.28
            outside=[p(a,lo,r),p(a,hi,r),p(c,hi,r),p(c,lo,r)]
            top=[p(a,hi,.53),p(c,hi,.53),p(c,hi,r),p(a,hi,r)]
            inside=[p(c,lo,.53),p(c,hi,.53),p(a,hi,.53),p(a,lo,.53)]
            for poly in [outside,top,inside]:
                polygon(poly,["buff","rose","buff","russet"][i%4])
    lathe(x,.12,z,[(0,.53),(.003,.53)],"shadow")
    for dx in [-.68,.68]:
        strut((x+dx,.84,z),(x+dx,1.79,z),.032,"iron")
    strut((x-.72,1.73,z),(x+.76,1.73,z),.042,"iron")
    strut((x+.76,1.73,z),(x+.76,1.55,z+.1),.022,"iron")
    for i in range(8):
        strut((x-.16+i*.035,1.73,z-.018),(x-.14+i*.035,1.73,z+.018),.050,"linen")
    strut((x+.01,.39,z),(x+.01,1.72,z),.012,"walnut")


def loom():
    group("Weaving room / standing frame, warp and woven sample")
    b=BLOCK["loom"];x,z=b["x"],b["z"];w,d,h=b["w"],b["d"],b["h"]
    for dx in [-w/2+.075,w/2-.075]:
        box(x+dx-.075,0,z-d/2,x+dx+.075,.11,z+d/2,"walnut")
        strut((x+dx,.10,z-.35),(x+dx,h,z+.19),.064,"walnut")
        strut((x+dx,.10,z+.49),(x+dx,1.16,z-.02),.042,"walnut")
    for y,offset in [(.41,-.24),(1.56,.155)]:
        strut((x-.96,y,z+offset),(x+.96,y,z+offset),.075,"walnut",16)
    for xx in np.linspace(x-.76,x+.76,87):
        strut((xx,.44,z-.265),(xx,1.56,z+.106),.005,"paper",4)
    polygon([(x-.76,.42,z-.28),(x+.76,.42,z-.28),(x+.76,1.03,z-.084),(x-.76,1.03,z-.084)],
            "kilim",[(0,.8),(1,.8),(1,.30),(0,.30)])
    for j in range(7):
        strut((x-.76+j*.21,.406,z-.28),(x-.76+j*.21,.346,z-.30),.009,"linen",5)
    group("Weaving room / yarn chest and spools")
    b=BLOCK["thread-chest"];l,n,r,s=bounds(b);y=b["h"]
    box(l,0,n,r,y-.07,s,"teal");box(l-.035,y-.07,n-.03,r+.035,y,s+.03,"walnut")
    for xx in [l+.22,r-.22]:
        box(xx-.035,.12,n-.012,xx+.035,y-.09,n+.016,"iron")
    for i,mat in enumerate(["madder","indigo","linen","teal"]):
        lathe(l+.25+i*.28,y,n+.41,[(0,.08),(.024,.09),(.03,.068),(.17,.068),(.18,.088),(.20,.088)],mat)


def shelf_service(left, back):
    # Daily cups are kept together on the lower shelf. The upper shelf holds
    # a tall water pitcher, a lidded storage jar and serving bowls.
    lower, upper = 1.665, 2.205
    z = back + .18
    bowl = [(0,.066),(.025,.07),(.07,.12),(.11,.145),(.12,.14),(.105,.125),(.04,.063)]
    cup = [(0,.051),(.025,.056),(.135,.082),(.149,.083),(.145,.07),(.036,.047)]
    for offset in [.30,.64,.93]:
        lathe(left+offset,lower,z,cup,"glaze",16)
    for level in [0,.035,.070]:
        lathe(left+1.58,lower+level,z,bowl,"paper",24)
    jug(left+2.27,lower,z,.92,"terracotta")
    jug(left+.38,upper,z,1.18,"glaze")
    lathe(left+1.12,upper,z,[(0,.095),(.045,.12),(.21,.135),(.255,.102),(.27,.096)],"terracotta")
    lathe(left+1.12,upper+.27,z,[(0,.106),(.022,.104),(.042,.034),(.067,.024)],"walnut")
    lathe(left+1.86,upper,z,bowl,"terracotta",24)
    lathe(left+2.31,upper,z,bowl,"glaze",24)


def furnishing():
    group("Dining room / table, crockery and chairs")
    b=BLOCK["table"];x,z=b["x"],b["z"];y=b["h"]
    table(x,z,b["w"],b["d"],y)
    for dx,dz in [(-.64,-1.06),(.64,-1.06),(-.64,1.06),(.64,1.06)]:
        chair(x+dx,z+dz,1 if dz>0 else -1)
    box(x-.32,y+.002,z-.67,x+.32,y+.012,z+.67,"linen")
    jug(x-.32,y+.013,z+.15,1.2,"glaze")
    lathe(x+.44,y+.013,z,[(0,.10),(.05,.19),(.075,.2)],"terracotta")
    for xx in [-.85,.88]:
        lathe(x+xx,y+.004,z-.16,[(0,.055),(.018,.10),(.024,.102)],"glaze")
    group("Dining room / sideboard, tea service and shelves")
    b=BLOCK["sideboard"];l,n,r,s=bounds(b);y=b["h"]
    box(l,.09,n,r,y-.065,s,"teal");box(l-.03,y-.065,n-.04,r+.03,y,s+.04,"walnut")
    for xx in np.arange(l+.06,r-.45,.65):
        box(xx,.22,n-.024,xx+.52,.87,n,"teal")
        box(xx+.40,.66,n-.075,xx+.46,.70,n-.02,"iron")
    for h in [1.62,2.16]:
        box(l,h,s+.04,r,h+.045,s+.35,"walnut")
    shelf_service(l,s)
    jug(l+.41,y,n+.31,1.42)
    # The full foundation-owned textile lies outside the clear east-side table aisle.
    polygon([(l-.32,.021,52.61),(l-.32,.021,55.54),(r+.32,.021,55.54),(r+.32,.021,52.61)],
            "kilim",[(0,0),(0,1),(1,1),(1,0)])
    loom()


def draw_house():
    west=BLOCK["west-wall"]["x"];east=BLOCK["east-wall"]["x"]
    front=BLOCK["front-left"]["z"];rear=BLOCK["rear-wall"]["z"]
    thickness=BLOCK["front-left"]["d"]
    front_out=front-thickness/2;front_in=front+thickness/2
    gate,door,inner=PLAN["doors"]
    portal=(door["x"]-door["width"]/2,door["x"]+door["width"]/2,0,door["height"])
    group("Street / courtyard paving and drainage")
    box(-66,-.35,15,7,-.11,79,"street")
    box(west,-.11,39.16,east,.012,front_in,"pavers")
    box(west-.24,-.11,37.79,east+.24,.011,39.16,"basalt")
    group("Envelope / courtyard enclosure and gate")
    for key in ["yard-west","yard-east","old-boundary-west","old-boundary-east"]:
        solid_block(key,"rose")
        b=BLOCK[key];l,n,r,s=bounds(b)
        box(l-.045,b["h"],n-.055,r+.045,b["h"]+.095,s+.055,"buff")
    for x in [gate["x"]-2.28,gate["x"]+2.28]:
        box(x-.21,0,38.71,x+.21,2.62,39.31,"russet")
        box(x-.29,2.62,38.67,x+.29,2.75,39.36,"buff")
        for z in np.arange(39.25,40.93,.15): strut((x,.09,z),(x,1.56,z),.014,"iron")
        for h in [.16,1.38,1.54]: box(x-.022,h,39.19,x+.022,h+.038,40.98,"iron")
    well()
    group("Courtyard / pots and low bench")
    pots_and_herbs(-32.5,47.9,19);pots_and_herbs(-23.25,48.31,45)
    table(-31.4,48.17,2.08,.41,.46)
    planter_tree(-13.67,40.85)
    group("House / tuff envelope, sill band and door recess")
    # The upper landing occupies the east bay; its railing remains open to the well.
    win=[(-32.48,-30.58,.95,2.34),(-25.48,-23.36,.95,2.34),(-20.65,-18.71,.92,2.22),
         (-17.03,-15.10,.92,2.22),(-32.4,-30.47,3.73,5.02),(-29.12,-27.53,3.73,5.02),(-25.32,-23.36,3.73,5.02)]
    slab_with_openings(west,-21.9,0,5.60,front_out,front_in,[portal,*win],"rose")
    eastwin=[w for w in win if w[0]>-21.9]
    slab_with_openings(-21.9,east,0,2.75,front_out,front_in,eastwin,"rose")
    slab_with_openings(west,east,0,.39,front_out-.055,front_in,[portal],"basalt")
    for l,r,b,t in win:
        frame_window((l+r)/2,b,front-.065,r-l,t-b)
        box(l-.12,t+.02,front_out-.085,r+.12,t+.14,front_out+.02,"buff")
    l,r,_,t=portal
    for xx in [l,r]:
        box(xx-.085,0,front_out-.084,xx+.085,t+.04,front_out+.04,"buff")
        box(xx-.037,0,front_in-.09,xx+.037,t,front_in-.045,"walnut")
    box(l-.25,t,front_out-.105,r+.25,t+.25,front_out+.06,"buff")
    box(l-.07,.005,front_out-.32,r+.07,.054,front_in+.04,"basalt")
    box(l,.055,front_in+.015,l+.065,t-.055,front_in+1.24,"teal")
    for z in np.arange(front_in+.10,front_in+1.18,.24):
        box(l+.066,.20,z,l+.092,t-.22,z+.16,"teal")
    box(l+.082,.95,front_in+.98,l+.145,1.0,front_in+1.14,"iron")
    group("House / interior walls and interconnecting door")
    for key in ["west-wall","east-wall","rear-wall","partition-south","partition-north"]: solid_block(key,"lime")
    l=inner["z"]-inner["width"]/2;r=inner["z"]+inner["width"]/2;x=inner["x"]
    box(x-.18,inner["height"],l,x+.18,3.01,r,"lime")
    for z in [l,r]:
        box(x-.224,0,z-.045,x+.225,2.52,z+.045,"walnut")
    box(x-.224,2.50,l-.06,x+.225,2.58,r+.06,"walnut")
    box(west,-.05,front_in,east,.012,rear,"plank")
    box(west,2.89,front_in,-21.85,3.04,rear,"plank")
    for xx in np.arange(west+.51,-22.05,1.18):
        box(xx-.055,2.81,front_in,xx+.055,2.90,rear,"walnut")
    group("House / deep eaves and roof")
    box(west-.25,5.45,front-.28,east+.25,5.60,rear+.26,"buff")
    box(west-.43,5.61,front-.53,east+.43,5.75,rear+.40,"walnut")
    for xx in np.arange(west,east+.1,.43):
        box(xx-.042,5.50,front-.43,xx+.042,5.64,front+.06,"walnut")
    for z in [front-.54,rear+.42]:
        polygon([(west-.48,5.76,z),(east+.48,5.76,z),(east+.48,6.55,54.56),(west-.48,6.55,54.56)],"russet")
    group("Stair / individual treads and handrails")
    b=PLAN["walkSurfaces"][0];x0=b["x"]-b["width"]/2;x1=b["x"]+b["width"]/2
    foot=b["z"]+b["depth"]/2
    count=20
    going=b["depth"]/count
    rise=b["startY"]/count
    for i in range(count):
        z=foot-i*going;h=(i+1)*rise
        box(x0,0,z-going,x1,h,z,"plank")
        box(x0,h-.027,z-.02,x1,h+.003,z+.027,"walnut")
        if i%3==0:
            strut((x0+.07,h,z-.18),(x0+.07,h+.88,z-.18),.023,"iron")
    strut((x0+.07,rise+.88,foot-.18),(x0+.07,DECK+.88,foot-(count-1)*going-.18),.044,"walnut")
    group("Balcony / iron lozenges and teal porch detail")
    b=PLAN["walkSurfaces"][1];mid=b["x"];depth=b["depth"];width=b["width"]
    lx=mid-width/2;rx=mid+width/2;n=b["z"]-depth/2;s=b["z"]+depth/2
    box(lx,DECK-.20,n,rx,DECK,s,"basalt")
    rail(lx+.04,rx-.04,DECK,n+.045)
    for xx in [lx+.78,lx+2.65,lx+4.55,lx+6.55,lx+8.50,rx-.12]:
        box(xx-.057,DECK,n-.06,xx+.057,5.53,n+.06,"teal")
        strut((xx,2.24,front_out+.03),(xx,2.80,n+.10),.072,"walnut")
    box(lx-.12,5.44,n-.18,rx+.12,5.57,front+.42,"teal")
    # Mark one porch bay at eye height with a small indigo woven band.
    bx=lx+2.12
    polygon([(bx,3.53,n-.016),(bx+.61,3.53,n-.016),(bx+.61,4.04,n-.016),(bx,4.04,n-.016)],
            "kilim",[(.17,.35),(.43,.35),(.43,.62),(.17,.62)])
    furnishing()
    group("Street / neighboring house silhouettes")
    for xx,zz,w,h in [(-38.5,49,7.4,4.53),(-6.8,54,7.8,5.08),(-34,68,8,7.18),
                      (-18,69,9.2,6.5),(-39,29,7,4.65),(-9,28,9,5.28),(-27,23,6,4.3)]:
        box(xx-w/2,0,zz-2.56,xx+w/2,h,zz+2.56,"russet")
        box(xx-w/2-.12,h-.1,zz-2.68,xx+w/2+.12,h+.04,zz+2.68,"buff")
        for wx in np.arange(xx-w/2+.56,xx+w/2-.67,1.42):
            for side in [-1,1]:
                wz=zz+side*2.58
                box(wx,.92,wz-.026,wx+.73,2.17,wz+.026,"teal")


def base_cameras():
    # Eye and yaw use the B04 route. A small downward pitch frames the work or the well.
    for name,stop,fov,pitch in [
        ("01-street-to-court","street",69,.043),("02-threshold","threshold",84,-.04),
        ("03-dining-room","dining-room",78,-.095),("04-weaving-room","weaving-room",76,-.093),
        ("05-stair","stair-foot",70,.074),("06-balcony-to-court","balcony",80,-.265),
        ("07-court-and-balcony","court",88,.14)]:
        p=STOPS[stop];eye=[p["x"],p["y"]+1.60,p["z"]]
        target=[eye[0]+math.sin(p["yaw"]),eye[1]+math.tan(pitch),eye[2]+math.cos(p["yaw"])]
        CAMERAS[name]=(eye,target,fov)
    CAMERAS["08-door-reveal"]=([-26.23,1.60,47.13],[-27.86,1.30,50.04],71)
    CAMERAS["09-well-and-porch"]=([-32.60,1.60,40.55],[-24.2,2.14,48.85],82)


if __name__=="__main__":
    default_materials()
    draw_house()
    base_cameras()
    export_glb(material_images())

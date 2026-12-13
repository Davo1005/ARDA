// ARDA — Tokyo market. Original contact shading and joinery by UX/UI 05.
// Coordinates are in metres and refer to the portal feet and east shopReturn in art.js.
import {box, face, instance, mesh} from "../../depot/geometry.js";

const pavementY = .025, roadY = -.04;
const shopX = 14.89, shopZ = 7.35;
const shadowColor = [30,32,34];

function cornerLoop(x,z,halfX,halfZ,radius,y) {
  // A rounded outline retreats into the footprint at each corner. This keeps the
  // penumbra from ending in the sharp diagonal tips of two intersecting strips.
  const points=[];
  for (const [sx,sz,start] of [[1,1,0],[-1,1,90],[-1,-1,180],[1,-1,270]]) {
    for (let angle=start; angle<=start+90; angle+=45) {
      const t=angle*Math.PI/180;
      points.push([x+sx*(halfX-radius)+Math.cos(t)*radius,y,z+sz*(halfZ-radius)+Math.sin(t)*radius]);
    }
  }
  return points;
}

function joinRings(inner,outer,emit) {
  for (let i=0; i<inner.length; i++) {
    const j=(i+1)%inner.length;
    emit([inner[i],inner[j],outer[j],outer[i]]);
  }
}

function groundContact(faces,x,z,halfX,halfZ,height,reach) {
  const outline=t=>cornerLoop(x+t*.075*reach,z-t*.11*reach,halfX+t*reach,
    halfZ+t*reach,.018+t*reach,height);
  let previous=outline(0);
  for (const [edge,opacity] of [[.07,.58],[.17,.43],[.31,.31],[.49,.20],[.68,.115],[.84,.061],[1,.024]]) {
    const current=outline(edge);
    joinRings(previous,current,points=>faces.push({points,color:shadowColor,opacity}));
    previous=current;
  }
}

function pier(model,shadows,x,z) {
  // The old footing is 1.20 × 1.28 and its top is at .28. These two bevels sit
  // against its actual sides and against the .86 × .94 shaft above it.
  const low=cornerLoop(x,z,.640,.682,.055,pavementY);
  const high=cornerLoop(x,z,.599,.639,.027,.124);
  joinRings(high,low,points=>face(model,"portalGrout",points));
  const inner=cornerLoop(x,z,.431,.471,.009,.361);
  const outer=cornerLoop(x,z,.516,.556,.045,.281);
  joinRings(inner,outer,points=>face(model,"pierFillet",points));
  groundContact(shadows,x,z,.635,.677,pavementY+.0012,.53);
  groundContact(shadows,x,z,.512,.552,.2814,.070);
}

function door(model,shadows) {
  // Pack the real 52.5 mm gap between the foot of the stone bed and the street.
  // The nose projects over this bed by 22 mm. A dark underside gives the
  // tread a readable edge even when its reflection approaches it from below.
  box(model,"riserMortar",shopX,-.011,shopZ+.29,2.63,.058,1.885);
  box(model,"sillUnderside",shopX,.101,shopZ-.649,2.625,.011,.033);
  for (const side of [-1,1]) {
    const jambX=shopX+side*1.192;
    // Steel shoe of the cedar post. A sloped cap sits over the existing
    // 140 × 120 mm plate. The base disappears into the tread at .132 m.
    box(model,"shoeIron",jambX,.181,shopZ+.018,.153,.098,.135);
    const top=cornerLoop(jambX,shopZ+.018,.053,.048,.008,.247);
    const lip=cornerLoop(jambX,shopZ+.018,.0765,.0675,.009,.230);
    joinRings(top,lip,points=>face(model,"shoeLip",points));
    groundContact(shadows,jambX,shopZ+.018,.076,.067,.1535,.122);
    // Splayed timber stops return to the actual back door. Their recessed
    // edges remain visible when the viewer steps sideways.
    const jambEdge=jambX-side*.051;
    const reveal=[[jambEdge,.155,shopZ+.064],[jambEdge,2.46,shopZ+.064],
      [jambEdge-side*.041,2.44,shopZ+.139],[jambEdge-side*.041,.155,shopZ+.139]];
    face(model,"cedarReturn",side===1 ? reveal.reverse() : reveal);
    // Short shadow returns along the dry flanks of the bed, beyond the water.
    const outerX=shopX+side*1.323;
    for (const [a,b,opacity] of [[0,.035,.49],[.035,.090,.28],[.09,.17,.13],[.17,.28,.048]]) {
      shadows.push({color:shadowColor,opacity,points:[
        [outerX+side*a,roadY+.0012,shopZ-.654],[outerX+side*b,roadY+.0012,shopZ-.642+b*.44],
        [outerX+side*b,roadY+.0012,shopZ-.048],[outerX+side*a,roadY+.0012,shopZ-.048]
      ]});
    }
  }
  // Inside the dry vestibule, the door runners cast a short contact band
  // over the tile. It stops at the jambs and never extends into the puddle.
  for (const [a,b,opacity] of [[0,.037,.54],[.037,.092,.32],[.092,.17,.16],[.17,.265,.055]]) {
    const left=shopX-1.09, right=shopX+1.09, track=shopZ+.947;
    shadows.push({color:shadowColor,opacity,points:[[left,.1535,track-a],[right,.1535,track-a],
      [right,.1535,track-b],[left,.1535,track-b]]});
  }
}

function curb(model,shadows,side,near,far) {
  const x=side*5.17;
  const wall=[[x,roadY,near],[x,.035,near],[x,.035,far],[x,roadY,far]];
  face(model,"curbCut",side===1 ? wall.slice().reverse() : wall);
  for (const [a,b,opacity] of [[0,.022,.42],[.022,.064,.21],[.064,.13,.070]]) {
    shadows.push({color:shadowColor,opacity,points:[[x-side*a,roadY+.0011,near],
      [x-side*b,roadY+.0011,near],[x-side*b,roadY+.0011,far],[x-side*a,roadY+.0011,far]]});
  }
}

export function applyEastShadows(scene) {
  const model=mesh("tokyo-east-contact"), groups=[], curbShadows=[];
  for (const x of [-8.6,8.6]) for (const z of [.2,5.8]) {
    const faces=[];
    pier(model,faces,x,z);
    groups.push({x,z,faces});
  }
  const doorShadows=[];
  door(model,doorShadows);
  groups.push({x:shopX,z:shopZ,faces:doorShadows});
  curb(model,curbShadows,-1,-27,27);
  curb(model,curbShadows,1,-27,1.35);
  curb(model,curbShadows,1,4.65,27);
  const finish=(source,color)=>({...scene.materials[source],color});
  const materials={...scene.materials,
    portalGrout:finish("foot","#686b62"), pierFillet:finish("column","#81867b"),
    curbCut:finish("curb","#96998e"), riserMortar:finish("stepBed","#55534b"),
    sillUnderside:finish("stoneTread","#615d53"), cedarReturn:finish("cedarDark","#42382f"),
    shoeIron:finish("bearingPlate","#464b47"), shoeLip:finish("ironLip","#7d8074")
  };
  return {...scene,materials,meshes:[...scene.meshes,model],
    instances:[...scene.instances,instance(model.id,0,0,0)],
    viewFaces(camera,eye,context) {
      const existing=scene.viewFaces?.(camera,eye,context) ?? [];
      // Draw contact before transparent water, glass and any view-dependent sheen.
      const visible=curbShadows.slice();
      const yaw=context?.yaw ?? camera.yaw;
      for (const group of groups) {
        const dx=group.x-camera.x, dz=group.z-camera.z;
        if (Number.isFinite(yaw) && dx*Math.sin(yaw)+dz*Math.cos(yaw)<-2.0) continue;
        visible.push(...group.faces);
      }
      return visible.concat(existing);
    }
  };
}

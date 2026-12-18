import {box, face, mesh, strut} from "./depot/geometry.js";

const iron="flIron", steel="flSteel", tyre="flRubber", brass="cwBrass", clay="cwClay",
  firebrick="cwWine", bone="cwBone", soot="cwSoot", copper="flCopper", enamel="cwTile", biscuit="flPlaster", kaolin="flFrost";
const turn=2*Math.PI;

// The outboard face and tread of a wheel or trunnion. The inboard face
// is set into its bearing. Width and height are normalised independently.
function wheel(m,side,x,y,z,rx,ry,depth,tread,cap){
  const n=12, outer=[],inner=[];
  for(let i=0;i<n;i++){
    const a=i*turn/n,u=x+rx*Math.cos(a),v=y+ry*Math.sin(a);
    outer.push([u,v,side*z]);inner.push([u,v,side*(z-depth)]);
  }
  for(let i=0;i<n;i++){
    const j=(i+1)%n;
    const edge=[inner[i],inner[j],outer[j],outer[i]];
    face(m,tread,side>0?edge:edge.reverse());
  }
  face(m,cap,side>0?outer:outer.reverse());
}

export function kilnTrolley(key,block,index){
  const m=mesh("frontline-screen-"+index);
  const aspect=block.h/Math.max(block.w,block.d);
  // Eight-sided pan on its own tilting cradle. Refractory bricks frame a
  // solid heel of cooled metal. The east tap is darkened where metal spills across it.
  const outline=[[-.413,-.279],[-.327,-.409],[.299,-.409],[.438,-.249],
    [.438,.249],[.299,.409],[-.327,.409],[-.413,.279]];
  const ring=(y,size)=>outline.map(([x,z])=>[x*size,y,z*size]);
  const heel=ring(.27,.72),belly=ring(.48,.94),shoulder=ring(.815,1),rim=ring(.916,1.055);
  const inside=ring(.916,.842),bottom=ring(.814,.718);
  function belt(lower,upper,material){
    for(let i=0;i<8;i++){
      const j=(i+1)%8;
      face(m,typeof material==="string"?material:material[i],[lower[j],lower[i],upper[i],upper[j]]);
    }
  }
  belt(heel,belly,biscuit);
  belt(belly,shoulder,[bone,kaolin,biscuit,clay,bone,kaolin,biscuit,firebrick]);
  belt(shoulder,rim,"saggerWash");
  for(let i=0;i<8;i++){
    const j=(i+1)%8;
    face(m,i===3?iron:i===1||i===5?bone:clay,[rim[i],inside[i],inside[j],rim[j]]);
    face(m,firebrick,[inside[i],bottom[i],bottom[j],inside[j]]);
  }
  face(m,soot,[...bottom].reverse());
  face(m,steel,[[-.185,.815,-.048],[-.025,.815,-.147],[.244,.815,.011],[.125,.815,.107],[-.102,.815,.075]]);
  face(m,copper,[[-.108,.816,.045],[.024,.816,-.011],[.17,.816,.018],[.057,.816,.039]]);

  box(m,iron,0,.172,0,.96,.185,.705);
  for(const s of [-1,1]){
    box(m,bone,0,.229,s*.443,1,.096,.114);
    box(m,tyre,0,.201,s*.455,.956,.046,.077);
    const surface=(mat,z,points)=>{
      const panel=points.map(([x,y])=>[x,y,s*z]);
      face(m,mat,s>0?panel:panel.reverse());
    };
    const rect=(mat,x,y,w,h,z)=>surface(mat,z,[[x-w/2,y-h/2],[x+w/2,y-h/2],[x+w/2,y+h/2],[x-w/2,y+h/2]]);
    // The apron behind the axle reads solid from either lane. The brake shoes sit
    // below it and the bent runner above.
    box(m,soot,0,.388,s*.33,.88,.27,.091);
    box(m,soot,0,.441,s*.377,.912,.145,.074);
    for(const x of [-.339,.339]){
      wheel(m,s,x,.113,.485,.113*aspect,.113,.164,tyre,iron);
      wheel(m,s,x,.113,.491,.077*aspect,.077,.012,steel,steel);
      wheel(m,s,x,.113,.497,.034*aspect,.034,.013,brass,brass);
      strut(m,steel,[x,.26,s*.403],[x*.665,.514,s*.404],.047);
    }
    // Pale refractory slabs sit above the dark cast-iron apron. The north
    // jacket has a stitched crack; the south carries the workshop stamp.
    surface(kaolin,.418,[[-.308,.49],[.277,.49],[.307,.752],[-.299,.786]]);
    // The replacement celadon biscuit and the chipped tile were salvaged
    // from different firings. The remaining copings are washed in kaolin.
    for(let j=0;j<6;j++){
      const x=-.302+j*.099,broken=s>0 && j===4;
      const tile=broken?clay:s<0 && j===1?"testCeladon":j%3===1?bone:kaolin;
      surface(tile,.432,[[x,.836],[x+.089,.836],[x+.089,.873],
        [x+(broken?.042:.084),.891],[x,.886]]);
    }
    surface(copper,.424,[[-.323,.763],[-.271,.745],[-.251,.568],[-.282,.633]]);
    for(const x of [-.248,.222]){
      rect(steel,x,.455,.064,.044,.423);
      rect(brass,x,.457,.020,.016,.426);
    }
    rect(kaolin,-.012,.649,.529,.16,.422);
    wheel(m,s,-.167,.637,.458,.102*aspect,.102,.044,steel,iron);
    wheel(m,s,-.167,.637,.474,.047*aspect,.047,.026,copper,brass);
    strut(m,steel,[-.166,.636,s*.455],[-.31,.392,s*.454],.038);
    if(s>0){
      surface(soot,.427,[[-.012,.716],[.031,.67],[.015,.632],[.092,.567],[.069,.629],[.082,.669],[.022,.722]]);
      for(const [x,y] of [[.016,.699],[.04,.658],[.061,.619]])rect(brass,x,y,.070,.011,.432);
    }else{
      surface(enamel,.427,[[-.027,.639],[.054,.712],[.133,.639],[.102,.639],[.054,.682],[.003,.639]]);
      rect(enamel,.054,.608,.095,.011,.427);
    }
    // A staggered expansion joint lets the cold tiles move separately.
    // The copper staples on the north side cross the patched centre slab.
    rect("saggerScorch",-.009,.621,.53,.008,.425);
    rect("saggerScorch",-.096,.668,.006,.088,.425);
    rect("saggerScorch",.146,.668,.006,.088,.425);
    rect("saggerScorch",.062,.575,.006,.083,.425);
    // Worn lifting dogs rise to the rated top of the load.
    box(m,iron,-.276,.938,s*.312,.071,.124,.072);
    rect(bone,-.276,.967,.039,.029,.349);
  }
  // One end carries the worm-drive reduction case, with copper bearing
  // blocks under the chipped ceramic pouring mouth.
  box(m,iron,.427,.429,0,.107,.298,.407);
  box(m,steel,.461,.546,0,.059,.059,.482);
  for(const z of [-.143,.143]){
    box(m,copper,.483,.397,z,.025,.107,.055);
    strut(m,iron,[.417,.543,z],[.338,.746,z],.033);
  }
  // The side-facing handwheel stays inside the bumper. Its open spokes
  // leave the bearing housing visible through the ring.
  const cy=.437,rz=.197,ry=rz*block.d/block.h;
  const spoke=(a,r)=>[.489,cy+ry*r*Math.sin(a),rz*r*Math.cos(a)];
  for(let i=0;i<12;i++){
    const a=turn*i/12,b=turn*(i+1)/12;
    face(m,brass,[spoke(a,1),spoke(b,1),spoke(b,.79),spoke(a,.79)]);
    if(i%4===0)strut(m,steel,spoke(a,.09),spoke(a,.87),.016);
  }
  return m;
}

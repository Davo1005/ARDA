import {box, face, mesh, strut} from "../../depot/geometry.js";

export const inkMaterials = {
  colourGraphite:{color:"#284453"}, colourVermilion:{color:"#d85846"},
  colourTurquoise:{color:"#328a82"}, colourYellow:{color:"#e9af41"},
  colourPaper:{color:"#f6e5bd"}, colourSteel:{color:"#a4afa9"},
  colourStone:{color:"#c4beb0",surface:{kind:"limestone",metres:.65,strength:.13,roughness:.80}}
};

// Circular ink tins, wheel ends and the brayer all use the same turned profile.
function turn(m,material,a,b,radius,sides=20) {
  const dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2];
  const length=Math.hypot(dx,dy,dz),horizontal=Math.hypot(dx,dz);
  const u=horizontal?[dz/horizontal,0,-dx/horizontal]:[1,0,0];
  const w=[(dy*u[2]-dz*u[1])/length,(dz*u[0]-dx*u[2])/length,(dx*u[1]-dy*u[0])/length];
  const rim=p=>Array.from({length:sides},(_,i)=>p.map((n,j)=>{
    const angle=i*Math.PI*2/sides;
    return n+radius*(u[j]*Math.cos(angle)+w[j]*Math.sin(angle));
  }));
  const lo=rim(a),hi=rim(b);
  face(m,material,lo.slice().reverse());face(m,material,hi);
  for(let i=0;i<sides;i++){const j=(i+1)%sides;face(m,material,[lo[i],lo[j],hi[j],hi[i]]);}
}

function joinery(m) {
  for(const x of [-.35,.35])for(const z of [-1.025,1.025]){
    box(m,"darkOak",x,.342,z,.105,.684,.114);
    box(m,"iron",x,.046,z,.119,.092,.125);
  }
  for (const z of [-1.022,1.022])box(m,"oak",0,.615,z,.79,.162,.106);
  for (const x of [-.351,.351])box(m,"oak",x,.615,0,.102,.165,2.10);
  // The drying shelf under the slab carries three trimmed piles of paper.
  for(let i=0;i<5;i++)box(m,"darkOak",-.278+i*.14,.248,0,.128,.057,2.11);
  for(const [z,thick] of [[-.65,.103],[-.04,.145],[.62,.122]]){
    box(m,"lightOak",-.011,.29,z,.565,.018,.50);
    box(m,"colourPaper",-.013,.303+thick/2,z,.556,thick,.486);
    box(m,"paper",.266,.333,z,.004,.011,.48);
    box(m,"oak",.268,.328+thick*.44,z,.004,.003,.48);
  }
  box(m,"darkOak",0,.688,0,.88,.067,2.21);
  box(m,"colourStone",0,.733,0,.90,.052,2.24);
  for(const z of [-.75,0,.75]){
    turn(m,"copper",[.400,.617,z],[.410,.617,z],.026,12);
  }
}

function drawTram(m) {
  // A proof rests against the printer's wedge. The coordinates are on the
  // sheet, left to right and bottom to top as seen from the aisle.
  const at=(u,v,layer=0)=>[.258-.49*v+layer*.0008,.763+.244*v+layer*.0015,-.625+.745*u];
  function patch(colour,points,layer){
    const area=points.reduce((sum,p,i)=>{
      const q=points[(i+1)%points.length];return sum+p[0]*q[1]-p[1]*q[0];
    },0);
    const verts=points.map(([u,v])=>at(u,v,layer));
    face(m,colour,area>0?verts.reverse():verts);
  }
  const rect=(col,l,b,r,t,layer)=>patch(col,[[l,b],[r,b],[r,t],[l,t]],layer);
  const disc=(col,u,v,rx,ry,layer)=>patch(col,Array.from({length:24},(_,i)=>{
    const a=i*Math.PI/12;return [u+rx*Math.cos(a),v+ry*Math.sin(a)];
  }),layer);
  for(const u of [-.47,.47]){
    const low=at(u,0),hi=at(u,1);
    face(m,"darkOak",[low,hi,[hi[0],low[1],hi[2]]]);
    strut(m,"oak",low,hi,.017);
  }
  patch("darkOak",[[-.544,-.023],[.544,-.023],[.544,1.024],[-.544,1.024]],0);
  rect("colourPaper",-.515,0,.515,1,2);
  rect("colourTurquoise",-.44,.180,.44,.893,3);
  disc("colourVermilion",.222,.722,.122,.15,4);
  rect("colourGraphite",-.44,.211,.44,.233,4);
  // A cut in the first colour leaves the black tram on a pair of bright rails.
  patch("colourGraphite",[[-.386,.372],[-.36,.636],[-.25,.686],[.252,.686],
    [.337,.619],[.368,.355],[.31,.306],[-.307,.306]],5);
  rect("colourPaper",-.314,.581,.295,.610,6);
  for(const u of [-.298,-.19,-.082,.026,.134,.242]){
    rect("colourPaper",u,.431,u+.059,.552,6);
  }
  rect("colourVermilion",-.322,.36,.315,.399,6);
  for(const u of [-.228,.203]){
    disc("colourGraphite",u,.302,.054,.074,6);
    disc("colourPaper",u,.302,.024,.030,7);
  }
  patch("colourGraphite",[[-.13,.68],[.044,.837],[.087,.837],[-.08,.68]],5);
  rect("colourGraphite",-.025,.836,.167,.854,5);
  for(const [u,c] of [[-.425,"colourTurquoise"],[-.347,"colourVermilion"],[-.269,"colourGraphite"]]){
    rect(c,u,.065,u+.061,.112,3);
  }
  rect("colourGraphite",.264,.076,.426,.087,3);
  rect("colourGraphite",.335,.103,.426,.113,3);
}

function tins(m) {
  for(const [x,z,rad,h,colour] of [[-.23,.84,.137,.219,"colourGraphite"],[.085,.91,.140,.175,"colourVermilion"],
    [.240,.57,.119,.129,"colourYellow"],[-.18,.46,.103,.146,"colourTurquoise"]]){
    const y=.760;
    const band=(mat,r,lo,hi)=>turn(m,mat,[x,y+lo,z],[x,y+hi,z],r);
    band("colourSteel",rad*.91,0,.022);
    band("iron",rad,.018,h-.003);
    band("colourPaper",rad+.0008,.039,h-.031);
    band(colour,rad+.0015,.050,.073);
    band("colourSteel",rad+.008,h-.018,h);
    band("iron",rad*.88,h,h+.0018);
    band(colour,rad*.805,h+.0019,h+.0031);
    const edge=Array.from({length:9},(_,i)=>{
      const a=(.10+i*.065)*Math.PI;
      return [x+Math.cos(a)*rad*.65,y+h+.004,z+Math.sin(a)*rad*.65];
    });
    for(let i=1;i<edge.length;i++)strut(m,"colourSteel",edge[i-1],edge[i],.004);
  }
}

function brayer(m) {
  // A pass of wet ink on the stone carries through to the rubber cylinder.
  const inked=.764;
  for(let i=0;i<5;i++){
    const z=-.07+i*.066,end=.224-.013*(i%3);
    face(m,i===4?"colourTurquoise":"colourGraphite",[[end,inked,z],[end-.015,inked,z+.061],
      [-.266+i*.013,inked,z+.061],[-.290+i*.008,inked,z]]);
  }
  turn(m,"colourGraphite",[-.02,.83,-.095],[-.02,.83,.238],.071,28);
  for (const z of [-.108,.251]){
    turn(m,"colourSteel",[-.02,.83,z-.017],[-.02,.83,z+.017],.057);
    strut(m,"colourSteel",[-.02,.83,z],[.126,.836,z],.020);
    strut(m,"colourSteel",[.126,.836,z],[.206,.845,.072],.020);
  }
  turn(m,"steel",[.19,.844,.072],[.252,.85,.072],.017);
  turn(m,"darkOak",[.245,.849,.072],[.414,.869,.072],.028);
  turn(m,"oak",[.392,.866,.072],[.415,.869,.072],.031);
  // Two fresh traces remain beside the roller on the otherwise polished slab.
  for(const [z,mat] of [[.305,"colourVermilion"],[.34,"colourYellow"]]){
    face(m,mat,[[-.135,.763,z],[-.092,.763,z+.022],[.128,.763,z+.017],[.203,.763,z-.002],[.057,.763,z-.009]]);
  }
}

export function buildInkBench() {
  const m=mesh("melbourne-colour-works-ink-bench");
  joinery(m);drawTram(m);brayer(m);tins(m);
  m.vertices=m.vertices.map(([x,y,z])=>[17.79+x,y,-10.40+z]);
  return m;
}

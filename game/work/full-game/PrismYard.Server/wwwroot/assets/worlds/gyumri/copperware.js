import {box, face, mesh, strut} from "../../depot/geometry.js";

const copper = color => ({color,surface:{kind:"brushed-metal",cell:3,metres:.64,strength:.12,roughness:.46,specular:.28}});
export const copperwareMaterials = {
  copperRose:copper("#d88251"), copperAmber:copper("#e19a60"), copperWine:copper("#b4654a"),
  copperDark:copper("#894b3d"), copperRim:copper("#f0b379"), copperTin:copper("#cbc1aa"),
  copperLeather:{color:"#4c3934"}, copperHide:{color:"#86624e"}, copperSteel:{color:"#677479"}
};

// A turned section follows the metal up the outside, around the rolled rim and back inside.
// Each station is [radius, height, finish]. The last ring closes the inside floor of the vessel.
function spin(m,at,profile,sides,hammered=false) {
  const facets=["copperRose","copperWine","copperRose","copperAmber","copperRose"];
  const rings=profile.map(([radius,height,finish],j)=>Array.from({length:sides},(_,i)=>{
    const a=2*Math.PI*i/sides;
    const imperfect=hammered && finish==="copperRose" ? .008*Math.sin(i*2.8+j*1.6) : 0;
    return at((radius+imperfect)*Math.cos(a),height,(radius+imperfect)*Math.sin(a));
  }));
  for(let row=1;row<rings.length;row++){
    const finish=profile[row][2];
    for(let i=0;i<sides;i++){
      const next=(i+1)%sides;
      const a=rings[row-1][i],b=rings[row][i],c=rings[row][next],d=rings[row-1][next];
      if(hammered && finish==="copperRose"){
        const center=a.map((v,k)=>(v+b[k]+c[k]+d[k])/4);
        const colors=[finish,facets[(i+row)%5],finish,facets[(i*3+row)%5]];
        for(const [j,edge] of [[a,b],[b,c],[c,d],[d,a]].entries()){
          face(m,colors[j],[...edge,center]);
        }
      }else face(m,finish,[a,b,c,d]);
    }
  }
  face(m,profile.at(-1)[2],rings.at(-1).slice().reverse());
}

function bowl(m,x,y,z,radius,height,hammered=false) {
  // The unfinished piece rests on one side of the bag, turning the worked face toward the artisan.
  const tilt=hammered ? .42 : 0, c=Math.cos(tilt), s=Math.sin(tilt);
  const surface=(u,h,v)=>[x+u*radius*c+h*height*s,y+h*height*c-u*radius*s,z+v*radius];
  spin(m,surface,[
    [.27,0,"copperDark"],[.34,.05,"copperDark"],[.39,.12,"copperAmber"],
    [.63,.29,"copperRose"],[.82,.53,"copperRose"],[.98,.86,"copperRose"],
    [1,.94,"copperAmber"],[.99,1,"copperRim"],[.943,.987,"copperRim"],
    [.88,.80,"copperWine"],[.73,.56,"copperRose"],[.48,.31,"copperRose"],
    [.22,.22,"copperAmber"]
  ],20,hammered);
}

function workbench(m) {
  const x=-7.75,z=-15.45;
  for(const dx of [-.31,.31])for(const dz of [-.86,.86]){
    box(m,"walnut",x+dx,.46,z+dz,.12,.92,.14);
    box(m,"wrought",x+dx,.052,z+dz,.135,.09,.15);
  }
  for(const dx of [-.31,.31]){
    box(m,"walnut",x+dx,.795,z,.115,.192,1.90);
    box(m,"walnut",x+dx,.255,z,.075,.086,1.82);
  }
  for(const dz of [-.86,.86]){
    box(m,"walnutLight",x,.79,z+dz,.64,.194,.102);
    box(m,"walnut",x,.255,z+dz,.64,.086,.072);
  }
  for(let i=0;i<3;i++){
    box(m,i===1?"walnut":"walnutLight",x-.266+i*.266,.95,z,.26,.14,2);
    box(m,"walnut",x-.266+i*.266,.295,z,.258,.052,1.71);
  }
  for(const dz of [-.85,.85]){
    box(m,"wrought",x+.402,.964,z+dz,.012,.095,.105);
    box(m,"ironGlow",x+.411,.965,z+dz,.012,.036,.036);
  }
  // A forming bag supports the unfinished basin; its two compressed seams rest on the top.
  const bag=(u,h,v)=>[x+u,1.02+h,z+v];
  spin(m,bag,[[.17,0,"copperLeather"],[.265,.035,"copperLeather"],[.296,.075,"copperHide"],
    [.29,.095,"copperLeather"],[.25,.137,"copperHide"],[.125,.148,"copperLeather"]],16);
  bowl(m,x,1.162,z,.344,.237,true);
  const handleTip=[x+.19,1.055,z+.824],head=[x-.163,1.073,z+.484];
  strut(m,"walnutLight",handleTip,head,.053,.061);
  // The planishing hammer has one broad polished face and a narrow rounded peen.
  const headAt=(u,h,v)=>[head[0]+(h+u)*Math.SQRT1_2,head[1]+v,head[2]+(u-h)*Math.SQRT1_2];
  spin(m,headAt,[[.008,-.145,"copperSteel"],[.034,-.13,"roofRim"],[.050,-.100,"copperSteel"],
    [.043,-.050,"copperSteel"],[.050,.035,"wrought"],[.056,.099,"copperSteel"],
    [.061,.114,"roofRim"],[.055,.131,"roofRim"]],12);
  box(m,"copperLeather",x,1.035,z-.74,.50,.027,.32);
  for(const side of [-1,1]){
    strut(m,"copperSteel",[x+.14,1.069,z-.73+side*.095],[x-.035,1.069,z-.71],.026);
    strut(m,"wrought",[x-.035,1.069,z-.71],[x-.12,1.066,z-.70+side*.033],.022);
  }
}

function hangingPan(m,z,y,r,angle,lined) {
  const x=-8.245, normalOffset=.045;
  // A shallow pan leans away from the wall. Its mouth faces directly into the room.
  const panPoint=(u,h,v)=>[x+h+normalOffset,-u+y,z+v];
  spin(m,panPoint,[
    [r*.58,0,"copperDark"],[r*.73,.012,"copperWine"],[r*.92,.070,"copperRose"],
    [r,.116,"copperAmber"],[r,.131,"copperRim"],[r*.935,.136,"copperRim"],
    [r*.866,.092,lined?"copperTin":"copperWine"],[r*.69,.032,lined?"copperTin":"copperRose"],
    [r*.53,.029,lined?"copperTin":"copperAmber"]
  ],24);
  // Two rivets show through at the heel; the rolled edge catches light along its upper arc.
  for(const side of [-1,1]){
    const cy=y+r*.75,cz=z+side*.056;
    const points=Array.from({length:8},(_,i)=>[x+.139,cy+.017*Math.sin(i*Math.PI/4),cz+.017*Math.cos(i*Math.PI/4)]);
    face(m,"brass",points);
  }
  for(let i=0;i<24;i++){
    const a=i*Math.PI/12,b=(i+1)*Math.PI/12;
    const at=(theta,rad,depth)=>panPoint(Math.sin(theta)*r*rad,depth,Math.cos(theta)*r*rad);
    face(m,lined?"roofRim":"copperWine",[at(a,.455,.032),at(a,.472,.032),at(b,.472,.032),at(b,.455,.032)]);
    if(i>=12 && i<=17)face(m,"copperRim",[at(a,.951,.138),at(a,.979,.138),at(b,.979,.138),at(b,.951,.138)]);
    if(!lined && i%2===0){
      // Short stamped ovals sit around the foot; their facets stay on the copper's surface.
      const t=(a+b)/2;
      face(m,"copperWine",[at(a,.372,.032),at(t,.388,.032),at(b,.372,.032),at(t,.359,.032)]);
    }
  }
  if(r>.32){
    // A helper grip on the large pan extends below the rim, opposite its long handle.
    for(let i=0;i<12;i++){
      const p=a=>[x+.105,y-r-.044-.054*Math.sin(a),z+.092*Math.cos(a)];
      strut(m,"brass",p(i*Math.PI/6),p((i+1)*Math.PI/6),.025);
    }
  }
  const handleAt=(dist,offset,depth)=>[x+depth,y+dist*Math.cos(angle)-offset*Math.sin(angle),
    z+dist*Math.sin(angle)+offset*Math.cos(angle)];
  // The strap is physically perforated by a gap between its two ends around the hook.
  const top=(2.87-y)/Math.cos(angle);
  strut(m,"wrought",handleAt(r*.83,0,.07),handleAt(top-.077,0,.039),.074,.032);
  strut(m,"copperAmber",handleAt(r*.80,0,.083),handleAt(r*1.06,0,.083),.09,.048);
  for(let i=0;i<10;i++){
    const loop=a=>handleAt(top+.068*Math.cos(a),.048*Math.sin(a),.039);
    strut(m,"wrought",loop(i*Math.PI/5),loop((i+1)*Math.PI/5),.025);
  }
  const end=handleAt(top,0,.01);
  strut(m,"brass",[x-.074,2.89,end[2]],[x+.055,2.89,end[2]],.028);
  strut(m,"brass",[x+.055,2.89,end[2]],[x+.072,2.93,end[2]],.027);
}

function display(m) {
  // Pans of different sizes hang from a single wall rail above the working bench.
  box(m,"walnut",-8.303,2.887,-15.40,.085,.115,3.26);
  for(const z of [-16.94,-13.87])box(m,"brass",-8.249,2.886,z,.024,.041,.041);
  hangingPan(m,-16.36,2.07,.33,-.10,false);
  hangingPan(m,-15.39,2.19,.25,.16,true);
  hangingPan(m,-14.44,2.11,.294,-.15,false);

  // A low front bead on the rear shelf locates finished bowls above the dado.
  box(m,"walnutLight",-6.48,1.424,-17.77,2.70,.095,.43);
  box(m,"walnut",-6.48,1.401,-17.543,2.73,.105,.042);
  for(const x of [-7.58,-5.41]){
    strut(m,"wrought",[x,1.07,-17.96],[x,1.377,-17.55],.045);
    box(m,"wrought",x,1.20,-17.96,.059,.40,.042);
  }
  bowl(m,-7.42,1.472,-17.74,.205,.180);
  bowl(m,-6.49,1.472,-17.70,.264,.185);
  for(const side of [-1,1]){
    for(let i=0;i<12;i++){
      const p=a=>[-6.49+side*(.25+.062*Math.cos(a)),1.62+.047*Math.sin(a),-17.70];
      strut(m,"brass",p(i*Math.PI/6),p((i+1)*Math.PI/6),.019);
    }
  }
  bowl(m,-5.55,1.472,-17.74,.201,.131);
}

export function buildCopperware() {
  const m=mesh("gyumri-coppersmith-copperware");
  workbench(m);
  display(m);
  return m;
}

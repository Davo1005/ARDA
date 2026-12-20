import {panel} from "../../depot/panel.js";
import {frameSideGate, hangMarketCurtains, markFishHall, stockFishCounter} from "./market-walk-art.js";
import map from "../../maps/tokyo.json" with {type:"json"};
import {box,face,instance,mesh,strut,solid} from "../../depot/geometry.js";

const prefix = "soba-";
const cedar = new URL("./print-cedar.webp",import.meta.url).href;
const rush = new URL("./house-stitched-indigo.webp",import.meta.url).href;
const plaster = new URL("./print-lime.webp",import.meta.url).href;
const textured = (color,url,metres,strength) => ({color,surface:{
  tileUrl:url,kind:"limestone",metres,strength,roughness:.88,specular:.06}});
const palette = {
  cedar:textured("#a37552",cedar,1.30,.57), beam:textured("#563e32",cedar,1.45,.50),
  end:textured("#ca9569",cedar,.96,.40), lime:textured("#d8c6a9",plaster,1.45,.46),
  stone:textured("#8b8880",plaster,1.9,.39), blue:textured("#3e516e",rush,.72,.43),
  roof:{color:"#414c52"}, tile:{color:"#637171"}, iron:{color:"#464849"},
  warm:{color:"#ffdf98"}, red:{color:"#ea7956"}, rib:{color:"#bd6548"},
  cream:{color:"#f0e1c8"}, brass:{color:"#b08a56"}, leaf:{color:"#516d56"},
  leafLight:{color:"#82925f"}, blossom:{color:"#d7a6a7"}, clay:{color:"#b58063"},
  glaze:{color:"#76a09d"}, ink:{color:"#303c48"}, lacquer:{color:"#9c4b3c"},
  broth:{color:"#74513b"}, noodle:{color:"#dfbf80"}, scallion:{color:"#65835f"},
  steel:{color:"#929f9c"}, shade:{color:"#625e59"}, soil:{color:"#574b42"}
};
const material = name => prefix+name;
const anchor = name => map.blocks.find(block => block.id === "lantern-court-"+name);

// Profiles may turn back into the vessel so its inner wall and contents remain visible.
function turned(m,x,y,z,rings,sides=14) {
  const rows=rings.map(([radius,level])=>Array.from({length:sides},(_,i)=>{
    const a=i*Math.PI*2/sides;
    return [x+radius*Math.cos(a),y+level,z+radius*Math.sin(a)];
  }));
  for(let r=1;r<rows.length;r++) for(let i=0;i<sides;i++){
    const j=(i+1)%sides;
    face(m,material(rings[r][2]),[rows[r-1][i],rows[r][i],rows[r][j],rows[r-1][j]]);
  }
  face(m,material(rings.at(-1)[2]),[...rows.at(-1)].reverse());
}

function paperLantern(m,x,y,z,r,red=false) {
  const paper=red?"red":"warm", ribs=red?"rib":"brass";
  const rings=[[.52*r,0],[.56*r,.11*r,"iron"]];
  for(let j=0;j<=10;j++){
    const t=j/10, radius=r*(.65+.35*Math.sin(Math.PI*t)**.6), height=r*(.13+2.15*t);
    rings.push([radius,height,paper],[radius*.99,height+.038*r,ribs]);
  }
  rings.push([.50*r,2.48*r,"iron"]);
  turned(m,x,y,z,rings,16);
}

function dish(m,x,y,z,r,tempura=false) {
  turned(m,x,y,z,[[.30*r,0],[.33*r,.14*r,"ink"],[.58*r,.24*r,"cream"],
    [.94*r,.57*r,"cream"],[r,.65*r,"glaze"],[.95*r,.68*r,"glaze"],[.85*r,.52*r,"cream"],
    [.80*r,.47*r,"broth"]]);
  for(let j=0;j<4;j++){
    const dz=(j-1.5)*r*.23;
    const line=Array.from({length:5},(_,i)=>[x+(-.60+i*.30)*r,y+.49*r,z+dz+Math.sin(j+i*1.6)*r*.06]);
    for(let i=1;i<line.length;i++)strut(m,material("noodle"),line[i-1],line[i],.016);
  }
  if(tempura) {
    strut(m,material("end"),[x-r*.45,y+r*.58,z+r*.12],[x+r*.43,y+r*1.04,z-r*.07],.075,.080);
    face(m,material("red"),[[x+r*.35,y+r*.92,z-r*.05],[x+r*.73,y+r*1.29,z-r*.02],
      [x+r*.70,y+r*.96,z-r*.09],[x+r*.89,y+r*.98,z-r*.13],[x+r*.53,y+r*.85,z-r*.11]]);
  } else {
    for (const side of [-1,1])box(m,material("cream"),x+side*r*.22,y+r*.55,z+r*.14,.09,.028,.066);
  }
  box(m,material("scallion"),x+r*.34,y+r*.50,z+r*.21,.085,.017,.027);
  for(const offset of [0,.042])strut(m,material("end"),[x-r*.75,y+r*.65,z-r*.5+offset],
    [x+r*1.3,y+r*.70,z+r*.62+offset],.017);
}

// The loading door meets the shoulder of a crouched courier almost edge-on.
// Keep the stone shoe at the original footprint. Rake the cedar and its
// overhanging cap back together, leaving the post and route sign in place.
function reedJamb(m,b){
  const l=b.x-b.w/2,r=b.x+b.w/2,back=b.z-b.d/2,end=b.z+b.d/2;
  function taper(name,x0,x1,y0,y1,z0,z1,z2){
    solid(m,material(name),[
      [x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],
      [x0,y0,z1],[x1,y0,z2],[x1,y1,z2],[x0,y1,z1]]);
  }
  box(m,material("tile"),b.x,.09,b.z,b.w,.18,b.d);
  const start=end-.048,finish=end-.010;
  taper("cedar",l,r,.18,b.h,back,start,finish);
  taper("tile",l-.055,r+.055,b.h,b.h+.10,back-.015,end-.064,finish);

  // Two pairs of narrow brass binding straps retain the square edge of
  // the old gate. Their backs meet the raked cedar without overlap.
  for(const y of [.87,.955,1.163,1.25]){
    solid(m,material("brass"),[
      [l,y-.011,start],[r,y-.011,finish],[r,y+.011,finish],[l,y+.011,start],
      [l,y-.011,end],[r,y-.011,end],[r,y+.011,end],[l,y+.011,end]]);
  }

  // The night cooks paint a reed through the shuttered machine eye. The
  // two halves of the cut red cable hang below the brass binding.
  const p=panel(m,([u,y,layer])=>[b.x+u,y,start+(finish-start)*(.5+u/b.w)+.0005*layer],1);
  const navy=material("ink"),rim=material("brass"),paper=material("cream"),
    flame=material("red"),jade=material("glaze"),stem=material("leafLight");
  p.rect(navy,0,.733,1,.156,1.024);
  for(const side of [-1,1]){
    p.rect(rim,side*.073,.733,2,.004,.992);
    p.brace(flame,side*.048,.594,side*.032,.449,.009,3);
    p.brace(flame,side*.032,.449,side*.058,.410,.009,3);
    p.brace(flame,side*.058,.358,side*.016,.300,.009,3);
    p.brace(paper,side*.058,.410,side*.056,.395,.005,4);
    p.brace(paper,side*.058,.358,side*.059,.377,.005,4);
    p.patch(flame,[[side*.056,.617,3],[0,.671,3],[0,.563,3]]);
    p.patch(navy,[[side*.047,.617,4],[0,.656,4],[0,.578,4]]);
    for(const y of [.256,1.211])p.disk(rim,side*.051,y,3,.009,8);
  }
  p.disk(flame,0,.617,5,.025,12);
  p.brace(rim,-.016,.267,.017,1.12,.009,6);
  for(let i=0;i<5;i++){
    const y=.693+i*.083,x=.001+i*.0033,side=i%2?1:-1;
    p.patch(i%2?stem:jade,[[x,y,7],[side*.043,y+.043,7],
      [side*.060,y+.130,7],[x+side*.018,y+.069,7]]);
    p.brace(paper,x,y,side*.039,y+.073,.003,8);
  }
  p.patch(paper,[[.017,1.083,7],[.033,1.135,7],[.015,1.19,7],[.002,1.135,7]]);
  for(const y of [.204,1.262])p.rect(rim,0,y,3,.170,.014);
}

export function addLanternCourt(scene) {
  const m=mesh("tokyo-lantern-court");
  stockFishCounter(m,map.blocks.find(b=>b.id==="market-fish-counter"));
  markFishHall(m,map.doors.find(d=>d.id==="market-fish-hall-south"));
  frameSideGate(m,map.doors.find(d=>d.id==="lantern-court-loading-lane"));
  const put=(name,x,y,z,w,h,d)=>box(m,material(name),x,y,z,w,h,d);
  const brace=(name,a,b,thick)=>strut(m,material(name),a,b,thick);
  const slab=(id,name)=>{const b=anchor(id);put(name,b.x,b.h/2,b.z,b.w,b.h,b.d);return b;};
  const courtX=48.75, left=45.30, right=52.18, south=-10.03, north=-.43;

  // Stone apron, joint lines and a narrow drain lead the eye in from Station Passage.
  put("shade",courtX,-.02,(south+north)/2,right-left,.085,north-south);
  for(let row=0,z=south;z<north;row++,z+=1.01){
    const far=Math.min(north,z+1.01);
    for(let x=left-(row%2)*.80;x<right;x+=1.60){
      const a=Math.max(left,x)+.012,b=Math.min(right,x+1.60)-.012;
      if(b>a)put("stone",(a+b)/2,.023,(z+far)/2,b-a,.015,far-z-.022);
    }
  }
  put("iron",courtX,.034,-.63,4.20,.018,.17);
  for(let x=courtX-2;x<courtX+2.08;x+=.17)put("steel",x,.047,-.63,.040,.008,.16);

  const back=slab("back","lime");
  for (const id of ["west","east-south","east-north"]) {
    const corner=id==="east-south";
    const b=corner ? anchor(id) : slab(id,"cedar");
    if(corner)reedJamb(m,b);
    // The east slats run behind the seal and beside the open sightline.
    const relief=id==="east-south" ? .002 : .024;
    for(let z=b.z-b.d/2+.15;z<b.z+b.d/2;z+=.32)
      put("beam",b.x,b.h/2,z,b.w+relief,b.h,.037);
    if(!corner)put("tile",b.x,b.h+.05,b.z,b.w+.11,.10,b.d+.03);
  }
  // Low pitched tiled roof with its eave facing the court; the courtyard stays open to sky.
  const rx=3.58, ridgeZ=-8.55, edgeZ=-5.95, backZ=-10.18;
  const roofAt=(x0,x1,z0,y0,z1,y1,name)=>face(m,material(name),[
    [x0,y0,z0],[x0,y1,z1],[x1,y1,z1],[x1,y0,z0]]);
  roofAt(courtX-rx,courtX+rx,ridgeZ,3.87,edgeZ,3.02,"roof");
  roofAt(courtX-rx,courtX+rx,backZ,3.17,ridgeZ,3.87,"tile");
  for(let row=0;row<7;row++){
    const t=row/7,z=edgeZ+t*(ridgeZ-edgeZ),y=3.02+t*.85;
    put("tile",courtX,y+.025,z,2*rx,.053,.095);
  }
  put("beam",courtX,2.96,edgeZ,7.19,.15,.19);
  put("beam",courtX,3.82,ridgeZ,7.21,.16,.19);
  for(const id of ["eave-post-left","eave-post-right"]){
    const b=slab(id,"beam"),towards=b.x<courtX?1:-1;
    brace("end",[b.x,2.46,b.z],[b.x+.49*towards,2.92,b.z],.092);
  }
  for(let x=45.55;x<52.1;x+=.62)brace("beam",[x,2.90,edgeZ],[x,3.68,ridgeZ],.085);

  // Indigo noren panels hang above counter height. A simple white bowl and
  // curling steam repeat the shop's emblem over the open service window.
  put("beam",courtX,2.84,-6.29,4.55,.072,.072);
  for(let k=-3;k<=3;k++){
    const x=courtX+k*.60,z=-6.28;
    face(m,material("blue"),[[x-.282,2.79,z],[x-.272,2.08+(k%2)*.035,z+.04],
      [x+.278,2.06+(k%2)*.035,z+.026],[x+.282,2.79,z]]);
    if(k===-2||k===0||k===2){
      face(m,material("cream"),[[x-.13,2.31,z+.059],[x-.082,2.23,z+.059],
        [x+.079,2.23,z+.059],[x+.13,2.31,z+.059]]);
      for(const dx of [-.055,.045]){
        brace("cream",[x+dx,2.34,z+.062],[x+dx+.035,2.40,z+.062],.017);
        brace("cream",[x+dx+.035,2.40,z+.062],[x+dx+.009,2.47,z+.062],.017);
      }
    }
  }
  for(const [x,r,red] of [[45.95,.36,true],[51.55,.34,true],[46.65,.19,false],[50.85,.19,false]]){
    const y=red?1.86:2.17;
    brace("iron",[x,2.98,-5.91],[x,y+2.4*r,-5.78],.027);
    paperLantern(m,x,y,-5.78,r,red);
  }

  const counter=slab("counter","beam");
  for(let x=counter.x-counter.w/2+.09;x<counter.x+counter.w/2;x+=.24){
    put("cedar",x,.50,counter.z+counter.d/2+.018,.20,.91,.049);
  }
  // Leave 8 cm at the west end and 1 cm at the east post.
  put("end",counter.x-.035,1.012,counter.z,counter.w+.09,.083,counter.d+.11);
  const cooker=slab("cooktop","tile");
  put("steel",cooker.x,.96,cooker.z,cooker.w+.08,.08,cooker.d+.08);
  put("tile",back.x,1.69,back.z+.115,back.w-.22,1.24,.046);
  for(let x=45.7;x<52.0;x+=.47)put("steel",x,1.68,back.z+.14,.012,1.22,.012);
  put("beam",49.90,2.10,-9.53,2.53,.09,.49);
  for (const x of [49.03,49.46]) {
    turned(m,x,2.145,-9.50,[[.09,0],[.12,.06,"glaze"],[.14,.22,"cream"],[.12,.26,"glaze"]],12);
  }
  turned(m,50.04,2.145,-9.50,[[.12,0],[.17,.09,"lacquer"],[.22,.19,"ink"],
    [.17,.21,"lacquer"],[.23,.30,"ink"],[.17,.31,"lacquer"]],12);
  turned(m,50.79,2.145,-9.50,[[.08,0],[.15,.05,"clay"],[.16,.25,"clay"],[.07,.33,"glaze"],
    [.065,.43,"glaze"],[.084,.46,"ink"]],12);

  // Pressed-steel hood over a stockpot and a wire noodle basket.
  put("steel",47.13,2.45,-9.05,2.29,.14,1.15);
  face(m,material("steel"),[[45.985,2.52,-8.475],[48.275,2.52,-8.475],
    [47.82,2.91,-8.88],[46.44,2.91,-8.88]]);
  put("iron",47.13,2.382,-9.05,1.96,.021,.74);
  put("tile",47.13,3.15,-9.08,.69,.62,.51);
  for(const x of [46.43,46.75,47.07,47.39,47.71])put("steel",x,2.362,-9.06,.037,.024,.66);
  turned(m,46.68,1.0,-9.07,[[.23,0],[.28,.05,"iron"],[.29,.39,"steel"],[.28,.417,"iron"],
    [.265,.43,"steel"],[.08,.49,"steel"],[.056,.55,"beam"]],16);
  for(const side of [-1,1])put("iron",46.68+side*.29,1.30,-9.07,.15,.044,.085);
  turned(m,47.60,1.0,-8.99,[[.16,0],[.21,.05,"iron"],[.25,.26,"steel"],
    [.26,.34,"iron"],[.23,.34,"steel"],[.16,.19,"noodle"]],14);
  brace("end",[47.78,1.25,-9.01],[48.03,1.70,-9.05],.047);
  // The long counter and the narrow side bench leave the centre aisle clear.
  dish(m,48.27,1.054,-6.83,.255,true);
  dish(m,49.35,1.054,-6.85,.218);
  turned(m,50.95,1.054,-7.00,[[.10,0],[.13,.05,"clay"],[.14,.28,"glaze"],[.123,.29,"ink"]]);
  for(let i=0;i<8;i++)brace("end",[50.91+i*.011,1.27,-7.0],[50.82+i*.040,1.58,-7.07+(i%3)*.045],.018);
  const bench=anchor("bench"), table=anchor("dining-bar");
  for(const [item,mat] of [[bench,"cedar"],[table,"end"]]){
    put(mat,item.x,item.h-.055,item.z,item.w,.11,item.d);
    for(const dz of [-1,1])put("beam",item.x,(item.h-.11)/2,item.z+dz*(item.d/2-.20),
      item.w-.12,item.h-.11,.13);
  }
  dish(m,table.x,table.h,table.z-.61,.21);

  // The street lantern and flowering tree frame the north opening from different heights.
  const planter=slab("cherry-planter","clay");
  put("soil",planter.x,planter.h+.012,planter.z,planter.w-.08,.024,planter.d-.08);
  const tree=[planter.x,.57,planter.z];
  brace("beam",tree,[46.10,1.65,-1.45],.145);
  for(const [x,y,z] of [[45.70,2.07,-1.53],[46.39,2.12,-1.42],[46.03,2.37,-1.72]]){
    brace("cedar",[46.10,1.47,-1.45],[x,y,z],.075);
    turned(m,x,y-.16,z,[[.16,0],[.44,.16,"leaf"],[.39,.33,"leafLight"],[.14,.43,"leafLight"]],10);
    for(let i=0;i<6;i++){
      const angle=i*2.4;
      turned(m,x+.31*Math.cos(angle),y+.16,z+.30*Math.sin(angle),[[.047,0],[.085,.048,"blossom"],[.045,.095,"blossom"]],6);
    }
  }
  const lamp=slab("lamp-base","stone");
  hangMarketCurtains(m,map.doors.find(d=>d.id==="lantern-court-entrance"),planter,lamp);
  put("beam",lamp.x,1.12,lamp.z,.11,.75,.11);
  paperLantern(m,lamp.x,1.49,lamp.z,.27,false);
  put("tile",lamp.x,2.18,lamp.z,.57,.10,.57);

  // Translucent meshes preserve the paving grain inside the eave shadow.
  const lightPatches=[];
  function patch(points,color,opacity){lightPatches.push({points,color,opacity});}
  function pool(x,y,z,rx,rz,color,opacity){
    patch(Array.from({length:12},(_,i)=>{const a=i*Math.PI/6;return [x+rx*Math.cos(a),y,z+rz*Math.sin(a)];}),color,opacity);
  }
  const shadow=[54,48,51], amber=[255,178,88];
  patch([[45.31,.044,-9.87],[45.31,.044,-5.32],[47.65,.044,-4.91],[52.1,.044,-5.17],[52.1,.044,-9.87]],shadow,.28);
  for(const x of [45.95,51.55]){
    pool(x,.048,-5.81,.67,.39,amber,.095);
    pool(x,.051,-5.81,.42,.24,amber,.12);
  }
  pool(46.13,.045,-3.94,.44,1.42,shadow,.23);
  for (const [x,z,r] of [[48.27,-6.83,.255],[49.35,-6.85,.218],[50.95,-7,.14]]) {
    pool(x+.08,1.055,z+.033,r*.9,r*.61,shadow,.31);
  }
  const finishes=Object.fromEntries(Object.entries(palette).map(([name,finish])=>[material(name),finish]));
  const visit={name:"Lantern Court",x:48.75,z:2.6,yaw:Math.atan2(-.1,-9.85)};
  function decorate(base) {
    return {...base, explorePlace:visit,
      viewFaces(camera,eye,context) {
        const existing=base.viewFaces?.(camera,eye,context)??[];
        return Math.abs(camera.x-courtX)<18 && Math.abs(camera.z+6)<18 ? [...existing,...lightPatches] : existing;
      },
      materials:{...base.materials,...finishes}, meshes:[...base.meshes,m],
      instances:[...base.instances,instance(m.id,0,0,0)]};
  }
  const fallback=decorate(scene);
  return {...fallback, async prepareBackground() {
    const base=await scene.prepareBackground();
    return base===scene ? fallback : decorate(base);
  }};
}

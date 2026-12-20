import {homeward,moonrise,nightTimes} from "./homewake.js";
import {box,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// The model stands on the tidal apron. Measurements are millimetres from
// the harbour centre. Positive depth comes forward towards the visitor.
const world=([x,y,d])=>[12+x/1000,1.33+y/1000,-9.25-d/1000];
const stations=[-480,0,480];
export const skiffSites=stations.map(x=>world([x,-234,310]));
const ink=[15,38,51],slate=[38,65,75],iron=[80,110,112],mint=[69,160,151];
const gulf=[11,82,100],tide=[6,121,135],sea=[12,167,177],foam=[163,245,229];
const gold=[252,174,52],sand=[252,212,137],paper=[255,247,212],white=[255,255,249];
const rose=[246,125,90],amber=[245,107,45],red=[218,44,36],alarm=[255,60,45];
const mahogany=[78,39,38],oak=[144,70,40],brass=[182,113,54],wine=[124,26,30];
const tau=Math.PI*2;
const ease=t=>t<=0?0:t>=1?1:t*t*(3-2*t);
const part=(m,color,x,y,z,w,h,d)=>box(m,color,...world([x,y,z]),w/1000,h/1000,d/1000);
const rod=(m,c,a,b,w)=>strut(m,c,world(a),world(b),w/1000);
const path=(p,c,pts,w,d)=>{
  for(let i=1;i<pts.length;i++)p.brace(c,...pts[i-1],...pts[i],w,d);
};

function cabinet(m,p){
  // Splayed legs, a brass-bound cabinet and a working cargo shelf.
  for(const s of [-1,1]){
    const x=s*824;
    for(const d of [-244,293])rod(m,mahogany,[x,-402,d],[x+61*s,-1324,d+Math.sign(d)*83],91);
    part(m,oak,x,-633,0,77,60,709);
    part(m,mahogany,s*944,15,-75,72,1010,497);
    part(m,brass,s*944,20,179,44,988,17);
    for(let j=-2;j<=2;j++)p.disk(mahogany,s*944,220*j,194,12,8);
    rod(m,brass,[x,-441,304],[x*.59,-643,304],43);
  }
  part(m,mahogany,0,-674,302,1740,70,72);
  part(m,mahogany,0,511,-111,1950,56,442);
  part(m,brass,0,504,113,1900,21,12);
  part(m,oak,0,-382,0,1960,135,810);
  part(m,mahogany,0,-393,411,1910,55,25);
  part(m,gold,0,-370,427,1860,8,6);
  for(let i=-2;i<=2;i++)part(m,brass,i*365,-315,306,115,15,171);
  for(const x of [-730,-242,242,730]){
    p.disk(brass,x,-395,431,16,10);p.disk(ink,x,-395,436,8,8);
  }
  p.rect(ink,0,-226,161,1810,190);
  p.rect(slate,0,-215,166,1790,148);
  for(let i=-3;i<=3;i++)p.rect(iron,239*i,-219,169,4,143);
  // Enamel badge revealed as the double-banded case leaves the berth.
  p.disk(ink,0,-222,175,77,20);
  p.disk(brass,0,-222,178,69,20);
  p.disk(gulf,0,-222,181,60,20);
  p.disk(paper,0,-188,184,15);
  p.disk(gulf,0,-188,186,7);
  p.rect(paper,0,-226,188,10,53);
  p.rect(paper,0,-212,189,52,9);
  for(const k of [-1,1]){
    p.brace(paper,0,-257,k*34,-237,10,190);
    p.patch(paper,[[k*40,-222,193],[k*41,-248,193],[k*17,-234,193]]);
  }
  for(const x of [-741,-242,242,741]){
    for(let j=-1;j<=1;j++){
      const a=x+38*j;
      p.brace(gold,a-8,-203,a+12,-228,12,176);
      p.brace(gold,a+12,-225,a-8,-250,12,176);
    }
  }
}

function dawn(p){
  // Enamel sky with a layered headland and a path of sunrise on the tide.
  p.rect(rose,0,203,-335,1980,584);
  p.rect([255,155,95],0,211,-331,1980,316);
  p.rect([255,186,102],0,160,-328,1980,210);
  p.rect(sand,0,107,-324,1980,142);
  p.disk(paper,344,253,-315,149,42);
  for(const [x,y,w] of [[-372,337,177],[-312,320,137],[460,294,182],[531,312,116],[145,236,190],
                         [-71,247,120],[-480,175,282],[721,383,210],[610,412,158]]){
    p.rect(sand,x,y,-298,w,10);
  }
  for(const [x,y,r] of [[-589,416,36],[103,412,23],[193,375,31],[487,343,26],[-275,225,24],[-345,244,16]])
    path(p,ink,[[x-r,y+11],[x,y],[x+r,y+11]],6,-280);
  for(const [x,w,h] of [[-805,476,231],[-312,330,128],[-83,346,216],[183,309,130],[723,535,225]]){
    p.patch([157,86,77],[[Math.max(-967,x-w),56,-264],[x,56+h,-264],[Math.min(967,x+w),56,-264]]);
    p.patch([211,112,78],[[Math.max(-967,x-w),56,-259],[x,56+h,-259],[x-70,70,-259]]);
  }
  for(const [x,y] of [[-756,239],[-372,140],[-93,177],[134,121],[681,204]])
    p.patch(slate,[[Math.max(-964,x-289),50,-245],[x,y,-245],[x+275,69,-245]]);
  p.rect(gulf,0,-38,-225,1922,224);
  p.rect(tide,0,-3,-220,1922,134);
  p.rect(sea,0,45,-215,1922,46);
  for(let i=0;i<43;i++){
    const x=(i*383%1770)-886,y=51-(i*47%182);
    p.rect(i%4?mint:foam,x,y,-202,28+i%7*16,5+i%3);
  }
  for(let i=0;i<11;i++)p.rect(i%3?sand:paper,346+Math.sin(i*4)*25,59-12*i,-190,145-i*9,6);
}

function lighthouse(m,p){
  const x=-552;
  p.patch(ink,[[-825,-48,-122],[-630,45,-109],[-444,34,-104],[-342,-48,-101]]);
  for(let j=0;j<5;j++){
    const r=78-6*j,y=25+45*j;
    p.patch(j%2?red:paper,[[x-r,y,-92],[x+r,y,-92],[x+r-6,y+45,-92],[x-r+6,y+45,-92]]);
    p.patch(j%2?wine:brass,[[x-r,y,-88],[x-r+30,y,-88],[x-r+36,y+45,-88],[x-r+6,y+45,-88]]);
  }
  p.rect(ink,x,142,-83,18,34);p.rect(ink,x,45,-82,34,52);
  part(m,ink,x,250,-118,153,22,139);
  p.rect(ink,x,293,-89,97,79);p.rect(gold,x,293,-82,78,58);
  p.disk(paper,x,293,-70,23);
  p.patch(red,[[x-74,331,-75],[x,374,-44],[x+74,331,-75]]);
  for(let j=-2;j<=2;j++)p.rect(ink,x+j*31,265,-35,6,54);
  p.rect(ink,x,290,-29,142,6);
  p.rect(sand,x,296,-25,33,6);
}

function shelter(m,p){
  const x=683;
  for(let i=-1;i<=1;i++){
    const a=x+i*161;
    part(m,mahogany,a,-59,-86,31,191,68);
    p.rect(brass,a,-51,-47,30,18);
    p.brace(oak,a,-81,a+(i===1?-1:1)*142,21,16,-39);
  }
  part(m,oak,x,28,-48,431,35,245);
  part(m,gold,x,39,85,451,10,16);
  // Boarded clinic with a projecting porch and a striped turquoise awning.
  part(m,paper,716,141,-117,274,186,143);
  for(let i=0;i<8;i++)p.rect(sand,716,62+i*22,-39,271,5);
  p.rect(ink,719,105,-34,68,126);
  p.rect(tide,719,97,-29,44,108);
  for(const a of [626,803]){
    p.rect(ink,a,134,-30,52,74);
    p.rect(sand,a,136,-25,39,58);
    p.rect(oak,a,136,-19,6,59);
    p.rect(oak,a,136,-17,40,6);
  }
  p.patch(red,[[531,216,-27],[617,308,-26],[801,308,-26],[894,216,-27]]);
  p.patch(wine,[[785,217,-23],[802,307,-22],[894,216,-23]]);
  part(m,oak,711,212,-46,353,17,157);
  for(let j=-5;j<=5;j++)p.rect(j%2?paper:tide,716+j*28,194,43,28,28);
  p.disk(ink,717,265,49,60,16);
  p.disk(paper,717,265,55,50,16);
  p.rect(ink,717,285,60,33,25);
  p.rect(paper,717,283,62,17,14);
  p.rect(gulf,717,260,66,68,45);
  for(const s of [-1,1])p.rect(white,717+s*13,260,71,9,45);
}

function crane(m,p){
  part(m,ink,-790,125,97,80,540,92);
  for(const x of [-826,-754])p.rect(gold,x,129,147,13,539);
  for(let j=0;j<6;j++){
    const y=-136+85*j;
    p.brace(brass,-819,y,-763,y+73,14,154);
    p.disk(iron,-817,y,158,7,6);
  }
  rod(m,ink,[-770,166,124],[-578,381,124],41);
  p.brace(brass,-770,166,-578,381,13,161);
  part(m,ink,-326,393,141,1070,50,84);
  part(m,brass,-326,395,192,1055,32,12);
  for(let i=0;i<30;i++)p.brace(gold,-850+i*35,382,-824+i*35,408,11,204);
  for(const y of [351,432])part(m,oak,-326,y,166,1100,16,70);
  // Pendant eye with paired brass guides for the physical blind.
  part(m,ink,154,323,6,29,108,55);
  p.patch(ink,[[29,210,44],[153,301,44],[277,210,44],[155,119,44]]);
  for(const k of [-1,1]){
    p.rect(ink,153+120*k,221,59,21,205);
    p.rect(brass,153+120*k,224,65,9,209);
  }
  p.disk(iron,153,210,61,85,28);
  p.disk(ink,153,210,65,72,24);
  p.disk(red,153,210,69,54,24);
  p.disk(alarm,153,210,73,41,18);
  p.disk(ink,153,210,78,26,18);
  p.disk(white,164,224,80,9);
  p.rect(brass,153,316,92,276,25);
}

function hatch(p,drop,burst){
  for(let i=0;i<7;i++){
    const y=304-(14+26*i)*drop;
    p.rect(ink,153,y,100+i*3,227,28);
    p.rect(mint,153,y+3,101+i*3,213,18);
    p.rect(tide,153,y,102+i*3,213,10);
  }
  p.rect(gold,153,304-182*drop,126,242,14);
  if(drop===1){
    p.disk(gulf,153,210,131,59,16);
    for(const s of [-1,1])p.rect(white,153+s*17,210,137,15,73);
  }
  if(burst>0){
    for(const [i,x] of [-83,-32,19,70,121].entries()){
      const y=153-233*burst;
      p.brace(i%2?red:alarm,153,155,153+burst*(x-153),y,8,116);
    }
    p.disk(gold,153,210,129,40*burst,12);
    p.rect(ink,153,220,131,15*burst,37*burst);
    p.disk(ink,153,190,132,8*burst,8);
  }
}

// Draw each riveted medicine chest in its own cable frame. Turning the
// frame tilts the clasp and webbing by the same amount as the box.
function cargo(m,x,y,d,scale,angle,bands,wrong){
  const c=Math.cos(angle)*scale,s=Math.sin(angle)*scale;
  const p=panel(m,([u,v,h])=>world([x+c*u-s*v,y+s*u+c*v,d+h*scale]),-1);
  for(const k of [-1,1]){
    const edge=k*125,back=edge-26;
    p.patch(wine,[[edge,-82,2],[back,-56,-90],[back,109,-90],[edge,82,2]]);
  }
  p.patch(rose,[[-151,109,-90],[99,109,-90],[125,82,2],[-125,82,2]]);
  p.rect(ink,0,99,-33,87,42);
  p.rect(rose,0,92,-19,58,24);
  p.rect(ink,0,0,2,250,164);
  p.rect(red,0,0,8,234,148);
  p.rect(wine,0,25,10,234,11);
  p.rect(rose,0,59,12,230,14);
  p.rect(wine,0,-66,12,230,13);
  p.rect(sand,0,72,13,228,6);
  for(let j=0;j<bands;j++)p.rect(white,(j-(bands-1)*.5)*48,0,18,24,148);
  for(const k of [-1,1]){
    p.rect(ink,k*87,21,14,26,49);
    p.rect(gold,k*87,28,18,17,25);
    for(const v of [-1,1]){
      p.rect(brass,k*103,v*62,22,30,26);
      p.disk(ink,k*103,v*62,26,5,6);
    }
  }
  if(wrong>0){
    p.disk(ink,0,0,31,76*wrong,16);
    for(const k of [-1,1])p.brace(gold,-40*wrong,40*k*wrong,40*wrong,-40*k*wrong,22,34);
  }
}

function block(p,x,turn,endX,endY){
  p.rect(ink,x,384,214,121,90);
  p.rect(oak,x,398,218,104,44);
  p.brace(ink,x,334,endX,endY,10,212);
  p.brace(sand,x,334,endX,endY,4,215);
  p.disk(ink,x,352,228,66,20);
  p.disk(gold,x,352,233,52,20);
  p.disk(mahogany,x,352,235,40,18);
  for(let j=0;j<4;j++){
    const a=turn+j*tau/4;
    p.brace(j===0?white:gold,x,352,x+44*Math.cos(a),352+44*Math.sin(a),10,241);
  }
  p.disk(brass,x,352,245,13,8);
  p.disk(ink,endX,endY,226,13,8);
  p.brace(ink,endX,endY,endX,endY-22,11,227);
  p.brace(ink,endX,endY-21,endX+17,endY-21,10,228);
}

function launch(m,p,x,y,speed,t){
  // Clinker hull with a raked bow, stanchions, hatch and a fender.
  const poly=(color,pts,d)=>p.patch(color,pts.map(([a,b])=>[x+a,y+b,d]));
  poly(ink,[[-169,0],[194,28],[135,-72],[-119,-72]],170);
  poly(red,[[-151,-7],[176,17],[148,-25],[-126,-43]],176);
  poly(paper,[[-149,-14],[173,9],[167,-2],[-136,-25]],181);
  p.brace(gold,x-171,y+3,x+196,y+30,9,189);
  p.rect(paper,x-76,y+53,112,131,104);
  p.rect(ink,x-76,y+72,116,118,54);
  for(let j=-1;j<=1;j++)p.rect(mint,x-76+j*39,y+73,120,28,36);
  p.rect(ink,x-77,y+106,126,161,17);
  p.rect(amber,x-77,y+116,129,120,11);
  p.rect(ink,x-119,y+144,134,8,65);
  poly(gold,[[-119,178],[-176,154],[-119,144]],137);
  p.disk(white,x-74,y+3,197,39,16);
  p.disk(red,x-74,y+3,200,22,16);
  p.disk(ink,x-74,y+3,203,14);
  for(const k of [-1,1]){
    p.rect(red,x-74+k*30,y+3,199,17,12);
    p.rect(red,x-74,y+3+k*30,199,12,17);
  }
  p.brace(foam,x-119,y-70,x+132,y-70,5,198);
  if(speed<.001)return;
  for(let i=0;i<12;i++){
    const phase=(i/12+t*1.16)%1,u=-145-245*phase;
    const h=-54+Math.sin(phase*25)*13,v=21*(1-phase)*speed;
    poly(i%3?foam:sea,[[u,h],[u-65*speed,h-v*.63],[u-8,h+v]],120+i);
    if(i%2){
      const w=143-270*phase;
      poly(foam,[[w,-67],[w-62*speed,-72],[w+3,-57+speed*13]],221);
    }
  }
}

function welcome(p,x,wave,side){
  const y=161;
  p.rect(ink,x,72,93,37,54);p.rect(oak,x,57,96,8,26);
  p.rect(tide,x,109,103,49,66);
  p.brace(gulf,x-side*21,125,x-side*35,87,16,104);
  p.rect(paper,x,107,107,9,29);p.rect(paper,x,107,110,29,9);
  p.disk(ink,x,y+1,109,25,10);p.disk(brass,x,y-3,112,21,10);
  p.rect(paper,x,y+17,115,48,22);
  p.rect(gulf,x,y+16,117,16,7);
  const a=wave*1.74-.64;
  const end=[x+side*(34+29*Math.cos(a)),127+55*Math.sin(a)];
  p.brace(tide,x+side*20,122,...end,15,124);
  p.disk(brass,...end,127,11,8);
}

function animate(m,p,{stage,slot=0},t){
  const lifting=stage==="loaded",sailing=stage==="delivered",caught=stage==="caught";
  const loaded=lifting||sailing||caught||stage==="screen";
  const hoist=lifting?t:loaded?2.6:0;
  const lift=ease(hoist/.85),roll=ease((hoist-.52)/1.01),lower=ease((hoist-1.37)/.82);
  const travel=sailing?ease(t/3.1):0,stop=caught?ease(t/.8):0;
  const dock=sailing?ease((t-2.82)/1.15):0;
  const wave=sailing?ease((t-2.6)/1.4)*(.79+.19*Math.cos(t*16)):0;
  const drop=sailing?1:stage==="screen"?ease(t/1.2):0;
  const boat=-320+travel*606+stop*299;
  const water=-48+Math.sin(travel*21)*6;
  hatch(p,drop,caught?ease((t-.37)/.72):0);
  for(const i of [0,2])cargo(m,stations[i],-234,310,1,0,i+1,stage==="wrong"&&slot===i?ease(t/.36):0);
  launch(m,p,boat,water,Math.sin(Math.PI*travel),t);
  welcome(p,526,wave,-1);welcome(p,829,wave,1);
  // The winch shortens its line before rolling along the gantry. Let the
  // suspended load lag the trolley, settle, and release only on the deck.
  const swing=Math.sin(hoist*8.5)*.12*Math.sin(Math.PI*roll);
  const x=roll*(boat+80)+swing*113+dock*254;
  const y=-234+lift*407-lower*(173-water-61)+dock*74+82*Math.sin(dock*Math.PI);
  const scale=1-.49*roll;
  const d=310-158*roll;
  const cable=-240*roll, rewind=ease((hoist-2.1)/.5);
  const hook=(1-rewind)*(y+scale*118+18)+rewind*277;
  block(p,cable,hoist*7,cable+113*swing,hook);
  cargo(m,x,y,d,scale,swing,2,0);
  // A dockside lifting arm transfers the medicine over the gunwale.
  p.brace(ink,474,55,474,222,20,94);
  const tip=366+254*dock;
  p.brace(oak,474,219,tip,242,16,103);
  p.disk(gold,tip,242,108,14,8);
  const boatHook=ease((travel-.8)/.2);
  const release=sailing?ease((t-3.92)/.55):0;
  const reach=213-(213-y-58)*boatHook*(1-release);
  p.brace(ink,tip,239,tip,reach,7,132);
  p.disk(gold,tip,reach,135,10,7);
}

function nightWatch(m,p,state,t){
  const {stage}=state,home=stage==="home",caught=stage==="exposed";
  const docking=home?ease((t-4.12)/.85):0;
  const wave=(home?docking:stage==="answer"?1:0)*(.72+.26*Math.cos(13*t));
  const cover=stage==="answer"?1-ease((t-1.23)/.9):home||caught?0:1;
  hatch(p,cover,caught?ease((t-.51)/.56):0);
  block(p,-240,18.2,-240,277);
  welcome(p,526,wave,-1);
  welcome(p,829,wave,1);
  cargo(m,620,92,152,.51,0,2,0);
  p.brace(ink,474,55,474,222,20,94);
  p.brace(oak,474,219,620,242,16,103);
  p.disk(gold,620,242,108,14,8);
  p.brace(ink,620,239,620,213,7,132);
  p.disk(gold,620,213,135,10,7);
  homeward(m,p,world,state,t);
}

function faces(m){
  return m.faces.map(({material,indices})=>({color:material,points:indices.map(i=>m.vertices[i])}));
}

const cache=new WeakMap();
const duration={cargo:0,wrong:360,loaded:2600,caught:1100,screen:1200,delivered:4500,...nightTimes};
const scenery=new Map();
function model({canvas,player}){
  const {stage,slot,elapsed=0,still}=player.skiff;
  const end=duration[stage]??0,ms=still?end:Math.min(end,Math.round(Math.max(0,elapsed)/40)*40);
  const previous=cache.get(canvas);
  if(previous&&previous.stage===stage&&previous.slot===slot&&previous.ms===ms)return previous.result;
  const night=Object.hasOwn(nightTimes,stage);
  if(!scenery.has(night)){
    const m=mesh("skiff-harbour"),p=panel(m,world,-1);
    cabinet(m,p);
    if(night)moonrise(p);else dawn(p);
    lighthouse(m,p);
    shelter(m,p);
    crane(m,p);
    scenery.set(night,faces(m));
  }
  const motion=mesh("skiff-motion");
  const play=night?nightWatch:animate;
  play(motion,panel(motion,world,-1),player.skiff,ms/1000);
  const result=scenery.get(night).concat(faces(motion));
  cache.set(canvas,{stage,slot,ms,result});
  return result;
}

export function withSkiff(scene){
  return {...scene,skiffSites,skiffLamp:[world([358,37,316])],viewFaces(camera,eye,context){
    const prior=scene.viewFaces?.(camera,eye,context);
    if(context.active||!context.player?.skiff)return prior;
    const sheet=model(context);
    return prior?.length?prior.concat(sheet):sheet;
  }};
}

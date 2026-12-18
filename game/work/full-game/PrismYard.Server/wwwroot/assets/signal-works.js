import {box, face, instance, mesh, strut} from "./depot/geometry.js";

const steel="flSteel", iron="flIron", rubber="flRubber", bright="flAluminium", copper="flCopper",
  brass="sgBrass", tile="sgGlazedBlue", canvas="sgCanvas", paper="sgPaper", coral="sgVermilion",
  ink="sgInk", paint="flPaintSteel", wood="flTimber", teal="flGlazedDark", light="flGlow",
  lamp="flLamp", ivory="flPlaster", glass="flGlass";

function flightCase(width,index,patch,rect,height){
  // A pair of concentric cones and the protective bars on the salvaged PA.
  // Convert metres to panel coordinates so the rims stay circular on short cases.
  const bays=Math.max(1,Math.floor(width/1.03));
  const bay=.879/bays;
  for(let slot=0;slot<bays;slot++){
    const x=-.4395+bay*(slot+.5),wide=bay*width;
    rect(rubber,x,.51,bay*.972,.756,.437);
    rect(iron,x,.517,bay*.886,.651,.441);
    const ring=(i,r,y)=>[x+Math.cos(i*Math.PI/10)*r/width,y+Math.sin(i*Math.PI/10)*r/height];
    const radius=Math.min(wide*.387,.362);
    for(const [y,r] of [[.408,radius],[.739,radius*.49]]){
      for(let i=0;i<20;i++){
        const band=(material,r1,r2,h1,h2)=>patch(material,
          [[...ring(i,r*r1,y),h1],[...ring(i,r*r2,y),h2],
           [...ring(i+1,r*r2,y),h2],[...ring(i+1,r*r1,y),h1]]);
        band(steel,1.05,.932,.45,.465);
        band(rubber,.932,.798,.465,.469);
        band(ink,.798,.339,.469,.447);
        band((index+slot)%3===1?brass:copper,.339,.24,.447,.464);
      }
      patch(rubber,Array.from({length:20},(_,j)=>[...ring(j,r*.24,y),.464]));
    }
    for(const sign of [-1,1]){
      rect(steel,x+sign*bay*.393,.517,.032/width,.618,.478);
      rect(bright,x+sign*bay*.413,.516,.012/width,.616,.479);
      for(const y of [.207,.823])rect(bright,x+sign*bay*.321,y,.032/width,.018,.49);
    }
    for(const y of [.355,.46])rect(iron,x,y,bay*.831,.012,.481);
    // Only the central cabinet receives the pulse. The other two have
    // copper blanking plates with a pair of dark screw heads.
    const live=slot===Math.floor(bays/2);
    rect(live?brass:copper,x,.628,bay*.771,.091,.475);
    rect(rubber,x,.628,bay*.708,.071,.477);
    if(live){
      for(let j=0;j<4;j++)rect(light,x+(j-1.5)*bay*.165,.628,bay*.114,.047,.481);
    }else{
      rect(iron,x,.628,bay*.66,.052,.48);
      for(const k of [-1,1])rect(ink,x+k*bay*.276,.628,bay*.039,.023,.483);
      patch(coral,[[x-.061*bay,.604,.485],[x+.027*bay,.604,.485],
        [x+.061*bay,.652,.485],[x-.027*bay,.652,.485]]);
    }
  }
}

function pressCabinet(width,index,patch,rect){
  const bays=Math.max(1,Math.round(width/1.28)),bay=.872/bays;
  for(let j=0;j<bays;j++){
    const offset=bay*(j-(bays-1)/2);
    const stamp=(mat,depth,coords)=>patch(mat,coords.map(([u,v])=>[offset+bay*u,v,depth]));
    rect(iron,offset,.504,bay*.97,.731,.439);
    rect(paint,offset,.541,bay*.884,.598,.444);
    for(let i=0;i<3;i++)rect(rubber,offset,.169+i*.024,bay*.757,.011,.452);
    // Two colours of ink, dog-eared corners and registration bands. The
    // stencilled wings reappear on the upper relay over the print lane.
    const variant=(index+j)%3;
    stamp(variant===0?copper:wood,.449,[[-.39,.28],[-.36,.796],[.37,.801],[.41,.279]]);
    stamp(paper,.453,[[-.365,.266],[-.342,.811],[.355,.793],[.361,.345],[.231,.264]]);
    stamp(ivory,.482,[[.214,.266],[.345,.349],[.217,.359]]);
    stamp(variant===1?ink:coral,.457,[[-.314,.699],[-.304,.773],[.315,.761],[.312,.698]]);
    for(const sign of [-1,1]){
      stamp(ink,.461,[[0,.47],[sign*.16,.533],[sign*.297,.661],[sign*.013,.597]]);
      stamp(variant===1?coral:teal,.465,[[sign*.012,.41],[sign*.166,.456],[sign*.239,.546],[sign*.01,.474]]);
    }
    const diamond=(mat,w,h,d)=>stamp(mat,d,[[0,.563-h],[w,.563],[0,.563+h],[-w,.563]]);
    diamond(paper,.132,.076,.469);
    diamond(coral,.073,.043,.472);
    for(let i=0;i<5;i++)rect([ink,teal,coral,brass,ink][i],offset+bay*(-.244+.089*i),.345,bay*.083,.021,.469);
    for(const k of [-1,1]){
      const x=offset+k*bay*.331;
      rect(steel,x,.787,bay*.055,.058,.478);
      rect(ink,x,.773,bay*.029,.015,.479);
    }
  }
}

export function signalScreen(key,block,index){
  const m=mesh("frontline-screen-"+index),width=Math.max(block.w,block.d);
  const press=key==="melbourne";
  const clad=press?pressCabinet:flightCase;
  box(m,iron,0,.5,0,.988,.936,.865);
  box(m,rubber,0,.05,0,1,.1,1);
  box(m,press?paint:steel,0,.947,0,1,.106,.971);
  box(m,press?wood:rubber,0,.891,0,.997,.037,.986);
  for(const s of [-1,1]){
    const patch=(mat,points)=>face(m,mat,(s===1?points:points.reverse()).map(([x,y,z])=>[x,y,z*s]));
    const rect=(mat,x,y,w,h,z)=>{
      const l=x-w/2,r=x+w/2,b=y-h/2,t=y+h/2;
      patch(mat,[[l,b,z],[r,b,z],[r,t,z],[l,t,z]]);
    };
    clad(width,index,patch,rect,block.h);
    for(const x of [-.467,.467]){
      box(m,steel,x,.492,s*.453,.058,.792,.082);
      for(const y of [.146,.85])box(m,bright,x,y,s*.478,.066,.064,.043);
      box(m,rubber,x,.506,s*.486,.047,.142,.025);
      rect(brass,x,.492,.026,.042,.499);
    }
    // Clamp the ends as well. Players approaching edge-on can still see the grips.
    box(m,press?wood:iron,s*.492,.499,0,.01,.75,.734);
    box(m,ink,s*.498,.519,0,.003,.146,.394);
    box(m,steel,s*.499,.531,0,.002,.036,.316);
  }
  return m;
}

// The broadcast relay has taken over the broken shell beyond the south rail.
// The framing remains open between floor slabs on the two bombed-out floors.
function pressDistrict(m){
  const at=(x,y,z=-29.85)=>[x,y,z];
  for(const [x,z,w,h] of [[-13.875,-38.2,7,7],[-4.625,-33,6,14],[4.625,-35.6,5,9],[13.875,-38.2,8,16],[23.125,-33,7,11]]){
    const front=z+2.73;
    box(m,"flStone",x,h/2,front,w+.08,h,.18);
    for(let i=0;i<Math.floor((h-1)/2.44);i++){
      const y=2.1+i*2.44;
      box(m,ink,x,y,front+.125,w-.4,1.71,.136);
      const dx=(w-.57)/4;
      for(let j=0;j<4;j++){
        const cx=x+(j-1.5)*dx;
        const broken=(j+i*3+h)%7===1;
        if(!broken){
          const material=(i*3+j+h)%9===1?"flSignal":(j+i)%3===1?glass:steel;
          box(m,material,cx,y,front+.204,dx-.116,1.46,.04);
          box(m,iron,cx,y+.182,front+.232,dx-.109,.085,.035);
          box(m,iron,cx+.093,y,front+.232,.065,1.478,.036);
        }else{
          strut(m,iron,[cx-dx*.4,y-.56,front+.245],[cx+dx*.4,y+.5,front+.239],.107);
        }
      }
      box(m,"flConcrete",x,y-.885,front+.188,w+.155,.232,.495);
    }
    for(const s of [-1,1])box(m,iron,x+s*(w/2-.12),h*.5,front+.18,.26,h,.392);
    box(m,iron,x,h+.12,front-.075,w+.48,.323,.994);
  }
  for(const z of [-29.87,-35.67]){
    for(const x of [-7.32,-4.42,-1.77]){
      const top=x===-1.77?17.62:x===-7.32?20.67:19.71;
      strut(m,steel,at(x,13.76,z),at(x,top,z),.269);
      strut(m,copper,at(x,top,z),at(x+.52,top+.804,z-.39),.063);
    }
    strut(m,iron,at(-7.36,19.18,z),at(-1.68,17.21,z),.31);
    strut(m,steel,at(-7.35,14.44,z),at(-4.41,17.89,z),.189);
  }
  box(m,"flConcrete",-4.65,16.98,-32.8,6.16,.34,6.19);
  box(m,steel,-6.81,19.65,-32.73,1.263,.26,6.12);
  // Suspended nameplate and cable loom over the shuttered ground floors.
  for(const s of [-1,1]){
    const x=4.625+s*1.79;
    strut(m,rubber,[x,9.36,-33.5],[x,10.39,-32.52],.169);
    strut(m,rubber,[x,9.35,-33.5],[x,8.28,-32.52],.169);
  }
  box(m,iron,4.625,7.13,-32.387,4.165,6.329,.323);
  box(m,ink,4.625,7.13,-32.188,3.876,6.04,.102);
  for(let i=0;i<13;i++)box(m,teal,4.625,4.528+i*.431,-32.119,3.75,.049,.037);
  for(const s of [-1,1]){
    const u=4.625;
    for(let j=0;j<3;j++){
      const y=5.73+j*1.146,x=u+1.615*s;
      face(m,j===1?coral:light,[[u,y,-32.062],[x,y+.992,-32.062],[x-.21*s,y+.204,-32.062],[u,y-.418,-32.062]]);
    }
    box(m,brass,u+s*1.948,7.045,-32.067,.092,5.73,.101);
  }
  for(let j=0;j<3;j++){
    const p=t=>[-1.79+4.66*t,16.11-j*.208-5.788*t-(2.15+j*.54)*Math.sin(t*Math.PI),-29.87-2.57*t];
    for(let i=0;i<12;i++)strut(m,rubber,p(i/12),p((i+1)/12),.043);
  }
  // Arcades still distribute proofs from a hand-fed printer on the west side.
  for(const z of [-7.9,-4.1]){
    strut(m,iron,[-4.26,5.65,z],[-2.345,8.87,z],.132);
    box(m,steel,-2.43,7.005,z,.16,2.628,.166);
  }
  box(m,teal,-2.3,7.681,-6,.315,3.016,4.37);
  for(const k of [-1,1]){
    const pt=(u,v)=>[-2.132,v,-6+k*u];
    face(m,paper,[pt(.042,7.557),pt(1.83,8.805),pt(1.311,7.573),pt(.04,6.76)]);
    face(m,coral,[pt(.042,6.637),pt(1.14,7.342),pt(.56,6.58),pt(.042,6.424)]);
  }
}

// Paired shortwave horns are bolted to the arched radio kiosk. A separate
// turquoise receiver interrupts the warm copper mouths on the top tier.
function hornStation(m,drum){
  const x=-3.62,z=7.39;
  for(const s of [-1,1]){
    const a=x+s*1.24;
    for(const k of [-1,1]){
      strut(m,steel,[a,3.85,z+1.06*k],[x+.47*s,7.97,z+.27*k],.129);
      strut(m,iron,[a,4.469,z+1.06*k],[x-.545*s,6.478,z+.32*k],.073);
    }
  }
  box(m,teal,x,5.614,z,4.69,.295,.966);
  box(m,steel,x,7.161,z,3.45,.201,.975);
  for(const [u,h,angle,r] of [[-1.62,6.34,-2.77,.742],[0,6.34,2.787,.756],[1.62,6.34,2.02,.742],
      [-.797,7.907,3.139,.69],[.797,7.907,.162,.69]]){
    const a=x+u;
    const point=(j,length,radius)=>{
      const t=Math.PI*j/10;
      const d=radius*Math.cos(t);
      return [a+Math.sin(angle)*length+Math.cos(angle)*d,h+radius*Math.sin(t)-.084*length,
        z+Math.cos(angle)*length-Math.sin(angle)*d];
    };
    box(m,iron,a,h,z,.48,.628,.672);
    box(m,steel,a,h-.456,z,.202,.54,.205);
    for(let j=0;j<20;j++){
      const band=(mat,d0,r0,d1,r1)=>face(m,mat,[point(j,d0,r*r0),point(j+1,d0,r*r0),
        point(j+1,d1,r*r1),point(j,d1,r*r1)]);
      band(steel,.125,.241,.604,.407);
      band(j%5===0?brass:copper,.604,.407,1.246,1);
      band(paper,1.246,1,1.319,.934);
      band(j%5===0?iron:teal,1.319,.934,.697,.382);
      band(ink,.697,.382,.71,.159);
      band(copper,.71,.159,1.071,.123);
    }
    face(m,brass,Array.from({length:20},(_,j)=>point(j,1.071,.123*r)));
  }
  box(m,ink,x,8.926,z,2.68,.474,.915);
  for(const k of [-1,1]){
    strut(m,iron,[x+k*.34,7.13,z],[x+k*.32,8.938,z],.097);
    const a=x+k*1.126;
    strut(m,steel,[a,8.853,z],[a+k*.32,10.742,z],.061);
    drum(m,lamp,a+k*.32,10.749,z,.098,.108,.154,8);
    for(let i=0;i<3;i++)box(m,steel,a+k*.19,9.685+i*.303,z,.93-.145*i,.045,.046);
  }
}

// The east market arch is 4.9 m wide and centred at z=-12. Keep the
// treatment bay on its solid southern pier and hang the canopy above play.
function triageBay(m){
  const centre=-17.281;
  for(const side of [-1,1]){
    const z=centre+side*2.32;
    box(m,iron,6.293,4.736,z,.19,1.422,.163);
    strut(m,steel,[6.258,5.38,z],[9.23,3.666,z],.078);
    strut(m,iron,[6.245,3.46,z],[9.342,3.46,z],.086);
    strut(m,brass,[6.25,3.27,z],[7.485,3.474,z],.084);
  }
  strut(m,copper,[9.248,3.537,centre-2.486],[9.248,3.537,centre+2.486],.127);
  for(let i=0;i<10;i++){
    const z=centre-2.425+i*.485;
    const cloth=i%2?canvas:teal;
    const point=(t,u)=>[6.21+3.077*t,4.489-.88*t-.121*Math.sin(t*Math.PI)-
      .042*Math.sin(u*Math.PI),z+u*.485];
    for(let j=0;j<5;j++){
      const a=j/5,b=(j+1)/5;
      for(const u of [0,.5])face(m,cloth,[point(a,u),point(b,u),point(b,u+.5),point(a,u+.5)]);
    }
    for(let j=0;j<6;j++){
      const drop=t=>[9.324,3.382-.102*Math.sin(Math.PI*t),z+.485*t];
      face(m,cloth,[point(1,j/6),point(1,(j+1)/6),drop((j+1)/6),drop(j/6)]);
    }
  }
  // Preserve the original ceramic mural below the awning.
  box(m,iron,9.297,3.89,centre,.192,1.346,1.346);
  box(m,teal,9.399,3.89,centre,.049,1.218,1.218);
  box(m,paper,9.445,3.89,centre,.056,.884,.294);
  box(m,paper,9.439,3.89,centre,.056,.294,.901);
  for(const s of [-1,1])strut(m,iron,[9.26,3.421,centre+s*.504],[9.26,4.48,centre+s*.504],.064);

  // A stopped sheave and a smaller powered take-up wheel over the arch.
  const wheel=(z,y,r,n)=>{
    const point=(j,scale,x)=>[x,y+r*scale*Math.sin(j*Math.PI/16),z+r*scale*Math.cos(j*Math.PI/16)];
    for(let j=0;j<32;j++){
      const band=(mat,ra,rb,xa,xb)=>face(m,mat,[point(j,ra,xa),point(j+1,ra,xa),
        point(j+1,rb,xb),point(j,rb,xb)]);
      band(iron,.932,1,5.47,5.47);
      band(copper,1,1,5.47,5.946);
      band(j%8<2?brass:paint,1,.858,5.946,5.946);
      band(steel,.858,.858,5.946,5.47);
      band(iron,.313,.313,5.204,6.054);
      band(brass,.313,.197,6.054,6.084);
    }
    for(let j=0;j<n;j++)strut(m,steel,point(j*32/n,.223,5.713),point(j*32/n+.72,.927,5.713),r*.079);
    face(m,ink,Array.from({length:16},(_,i)=>point(i*2,.206,6.093)));
    box(m,light,6.104,y,z,.045,r*.086,r*.303);
    for(const side of [-1,1]){
      strut(m,teal,[5.32,5.782,z+side*.811*r],[5.32,y,z],.195);
      box(m,iron,5.293,5.934,z+side*.811*r,.732,.373,.559);
    }
  };
  wheel(-12.762,8.353,2.216,12);
  wheel(-9.183,7.486,1.202,7);
  strut(m,rubber,[5.795,10.54,-13.23],[5.795,8.437,-8.55],.08);
  strut(m,rubber,[5.795,6.146,-12.69],[5.795,6.293,-9.174],.08);
  strut(m,steel,[6.173,8.62,-11.291],[6.173,7.625,-10.075],.33);
  box(m,ink,6.181,8.157,-10.719,.47,.86,.99);
  for(let i=0;i<4;i++)box(m,i===2?lamp:light,6.437,7.9+i*.165,-10.719,.054,.063,.687);
}

export function tileInlay(layer,w,d,plates,pitch,track,level){
  // Hand-set guide stones between the rails, flush with the graded surface.
  const half=Math.min(track-.121,.524);
  for(let i=0;i<plates;i++){
    const v=-d+pitch*(i+.5);
    const colour=i%2?tile:teal;
    const inset=(mat,u,r,s,y)=>layer(mat,[[u-r,v],[u,v+s],[u+r,v],[u,v-s]],y);
    for(const side of [-1,1]){
      const u=side*half*.51;
      if(!level || Math.abs(v)>pitch*.5+.38){
        inset(ink,u,half*.465,pitch*.475,.009);
        inset(colour,u,half*.427,pitch*.425,.011);
        inset(paper,u,half*.255,pitch*.241,.012);
        inset(tile,u,half*.134,pitch*.116,.013);
      }
      const edge=side*(w-.319);
      layer(tile,[[edge-.048,v-pitch*.47],[edge-.048,v+pitch*.47],
        [edge+.048,v+pitch*.47],[edge+.048,v-pitch*.47]],.014);
    }
  }
}


// The three local details sit on existing fixtures. Coordinates are in
// metres in the same frame as the shop walls and serving counters.
function proofBoard(m,drum){
  const z=-3.839;
  box(m,wood,19,1.663,z,2.924,1.853,.041);
  box(m,"flCedar",19,1.663,z+.022,2.807,1.747,.012);
  // The sheets trace one warning from a hand drawing to both press plates.
  for(let j=0;j<3;j++){
    const x=18.146+.846*j, base=z+.034,angle=[-.046,.032,-.027][j];
    const place=(u,v,h)=>[x+u*Math.cos(angle)-v*Math.sin(angle),1.673+v*Math.cos(angle)+u*Math.sin(angle),base+h];
    const card=(mat,h,points)=>face(m,mat,points.map(([u,v])=>place(u,v,h)));
    const line=(mat,l,b,r,t,h)=>card(mat,h,[[l,b],[r,b],[r,t],[l,t]]);
    line(ink,-.354,-.607,.396,.578,0);
    line(j===2?teal:paper,-.376,-.584,.374,.607,.003);
    for(const s of [-1,1]){
      card(j===2?paper:ink,.006,[[0,-.047],[s*.114,-.01],[s*.326,.278],[s*.015,.158]]);
      if(j!==0)card(coral,.009,[[s*.012,-.217],[s*.135,-.162],[s*.277,.048],[s*.012,-.085]]);
    }
    const diamond=(mat,d,w)=>card(mat,d,[[0,.055-w],[w,.055],[0,.055+w],[-w,.055]]);
    diamond(j===2?teal:paper,.012,.122);
    diamond(j===0?ink:coral,.014,.082);
    for(let i=0;i<5;i++){
      const u=-.295+i*.055;
      line([ink,brass,coral,teal,steel][i],u,-.449,u+.048,-.395,.006);
    }
    for(let i=0;i<3;i++)line(j===2?canvas:iron,-.28,.364+i*.049,.28-.077*i,.391+i*.049,.005);
    line(steel,-.065,.537,.066,.651,.012);
    drum(m,coral,x,2.24,base+.017,.031,.031,.018,10);
  }
  for(const k of [-1,1]){
    box(m,iron,19,1.663+k*.886,z+.028,2.903,.056,.03);
    box(m,steel,19+k*1.429,1.663,z+.027,.049,1.777,.031);
  }
}

function patchPanel(m,drum){
  // The radio remains on top. Inset meters and jumper leads occupy the
  // recessed front below it, between the existing end ribs.
  const x=-3.5,z=6.484;
  box(m,steel,x,.543,z,2.758,.703,.028);
  box(m,ink,x,.542,z-.017,2.683,.634,.017);
  for(let j=0;j<3;j++){
    const a=x-.861+j*.861;
    box(m,iron,a,.596,z-.027,.796,.451,.014);
    box(m,paper,a,.643,z-.037,.586,.221,.013);
    for(let i=0;i<9;i++){
      const u=a+(i-4)*.058;
      box(m,i>6?coral:ink,u,.713,z-.046,.019,i%2?.038:.069,.006);
    }
    strut(m,ink,[a,.551,z-.05],[a-.126+j*.115,.707,z-.05],.016);
    for(const s of [-1,1]){
      drum(m,brass,a+s*.224,.381,z-.035,.055,.055,.027,10);
      drum(m,rubber,a+s*.224,.381,z-.052,.039,.039,.013,10);
    }
    box(m,j===1?lamp:light,a,.424,z-.039,.205,.033,.015);
  }
  for(const j of [-1,1]){
    const cable=t=>[x+j*(.224+.413*t),.381-.194*Math.sin(Math.PI*t),z-.058];
    for(let i=0;i<10;i++)strut(m,j===1?coral:brass,cable(i/10),cable((i+1)/10),.019);
  }
}

function supplies(m){
  // Convert one market counter into a field station below its existing top.
  for(const s of [-1,1]){
    const x=2.55+s*1.395;
    box(m,teal,x,.602,-4.515,.494,1.199,.651);
    for(let j=0;j<4;j++){
      const y=.234+j*.256;
      box(m,steel,x,y,-4.846,.432,.223,.029);
      box(m,ink,x,y+.037,-4.862,.215,.052,.015);
    }
  }
  box(m,iron,2.55,.153,-4.52,2.373,.109,.68);
  for(let j=0;j<3;j++){
    const x=1.825+j*.724;
    box(m,j===1?paint:teal,x,.574,-4.52,.684,.568,.592);
    for(const k of [-1,1])box(m,"flCloth",x+k*.245,.579,-4.52,.067,.601,.615);
    box(m,ivory,x,.575,-4.819,.08,.293,.01);
    box(m,ivory,x,.575,-4.82,.301,.082,.011);
  }
  box(m,teal,2.55,1.534,-4.643,1.46,.583,.326);
  box(m,"flCloth",2.55,1.781,-4.64,1.519,.148,.386);
  for(const k of [-1,1]){
    box(m,iron,2.55+k*.554,1.538,-4.638,.109,.637,.424);
    box(m,brass,2.55+k*.554,1.579,-4.852,.148,.148,.024);
    for(let i=0;i<3;i++){
      const x=2.55+k*(.971+i*.212);
      const h=1.322+.015*i;
      box(m,glass,x,h,-4.717,.158,.18+i*.031,.192);
      box(m,i===2?coral:canvas,x,h,-4.817,.147,.07,.016);
      box(m,steel,x,h+.129+i*.015,-4.717,.094,.078,.119);
    }
  }
  box(m,paper,2.55,1.507,-4.819,.349,.104,.027);
  box(m,paper,2.55,1.507,-4.822,.111,.35,.027);
}

const fittings={melbourne:proofBoard,"rio-de-janeiro":patchPanel,lisbon:supplies};

const signalSites={melbourne:pressDistrict,"rio-de-janeiro":hornStation,lisbon:triageBay};
export function addSignalSite(scene,key,drum){
  const build=signalSites[key];
  if(!build)return;
  Object.assign(scene.materials,{
    [brass]:{color:"#d99c49"},[tile]:{color:"#204977"},[canvas]:{color:"#eee4c9"},
    [paper]:{color:"#f7e9c1"},[coral]:{color:"#e96240"},[ink]:{color:"#122b38"}
  });
  const model=mesh("frontline-signal");
  build(model,drum);
  const fixture=mesh("frontline-workbench");
  fittings[key](fixture,drum);
  scene.meshes.push(model,fixture);
  scene.instances.push(instance(model.id,0,0,0),instance(fixture.id,0,0,0));
}

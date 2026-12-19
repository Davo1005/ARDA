// Fitted ceramic pictures for the two bays beside the market arch.
// Reuse the building's blue diamond border and the clinic's three steps.
import {panel} from "../../depot/panel.js";

const lapis="relayLapis",sky="relaySky",pool="relayPool",paper="hoistBone";
const navy="relayInk",gold="hoistBrass",red="hoistRed",ochre="relayOchre";
export const tilePaint={
  [lapis]:{color:"#164889"},[sky]:{color:"#aad9ef"},[pool]:{color:"#2bb5bc"},
  [navy]:{color:"#0d2345"},[ochre]:{color:"#d57635"}
};

function tile(m,centre){
  const p=panel(m,([x,y,z])=>[centre+x,1.29+y,-20.244-z*.0012],-1);
  const cut=(mat,z,...points)=>p.patch(mat,points.map(([x,y])=>[x,y,z]));
  return {...p,cut};
}

function surround(p){
  p.rect(navy,0,0,0,1.61,1.59);
  p.rect(paper,0,0,1,1.562,1.542);
  p.rect(lapis,0,0,2,1.491,1.478);
  p.rect(paper,0,0,3,1.299,1.278);
  for(const s of [-1,1]){
    for(let j=-3;j<=3;j++){
      const t=.16*j;
      for(const [x,y] of [[s*.694,t],[t,s*.687]])
        p.cut(j===0?gold:sky,4,[x-.042,y],[x,y+.034],[x+.042,y],[x,y-.034]);
    }
    for(const k of [-1,1]){
      const x=s*.643,y=k*.641;
      p.disk(navy,x,y,4,.109,8);
      for(const [u,v] of [[0,1],[1,0],[0,-1],[-1,0]])
        p.disk(paper,x+u*.054,y+v*.054,5,.033,6);
      p.disk(gold,x,y,6,.032,8);
    }
  }
}

function skyline(p,night){
  p.rect(night?navy:sky,0,0,4,1.225,1.2);
  p.disk(night?lapis:gold,.204,.26,5,.289,32);
  for(let i=0;i<5;i++){
    const x=-.608+i*.245,y=-.054+i*.052;
    p.rect(night?lapis:pool,x+.122,(y-.59)/2,6,.244,y+.59);
    p.cut(lapis,7,[x,y],[x+.121,y+.072],[x+.244,y]);
    for(const u of [.042,.109,.176])p.rect(night?sky:paper,x+u,y-.058,8,.029,.046);
  }
  p.rect(lapis,0,-.372,9,1.225,.444);
}

function porter(p){
  skyline(p,false);
  // Three step noses sit beneath the leading foot, each on its own riser.
  for(let i=0;i<3;i++){
    const x=-.591+i*.394,y=-.491+i*.128;
    p.rect(navy,x+.197,(y-.59)/2,10,.394,y+.59);
    p.rect(gold,x+.197,y,11,.394,.041);
    p.rect(pool,x+.049,y-.055,11,.048,.024);
  }
  // The back leg trails to the lowest tread. A bent knee takes the weight.
  p.cut(navy,12,[-.205,-.064],[-.055,-.116],[-.207,-.311],[-.33,-.261]);
  p.cut(navy,13,[-.319,-.231],[-.202,-.302],[-.359,-.448],[-.43,-.395]);
  p.cut(pool,14,[-.306,-.266],[-.263,-.285],[-.391,-.407],[-.429,-.39]);
  p.brace(paper,-.403,-.365,-.348,-.407,.033,15);
  p.cut(navy,16,[-.42,-.387],[-.36,-.439],[-.289,-.468],[-.449,-.468]);
  p.cut(navy,14,[-.183,-.124],[-.088,-.023],[.225,-.054],[.191,-.159]);
  p.cut(navy,15,[.123,-.108],[.225,-.054],[.264,-.219],[.183,-.219]);
  p.cut(paper,16,[.144,-.146],[.236,-.121],[.244,-.157],[.155,-.179]);
  p.cut(navy,16,[.197,-.172],[.292,-.167],[.365,-.214],[.172,-.214]);
  // Work coat and scarf. Enamel highlights trace the fold over the shoulder.
  p.cut(paper,14,[-.247,-.082],[-.155,.224],[.011,.294],[.056,-.028]);
  p.cut(pool,15,[-.247,-.082],[-.161,.187],[-.019,-.05]);
  p.cut(lapis,16,[-.218,-.042],[.049,.02],[.061,-.024],[-.244,-.084]);
  p.cut(ochre,16,[-.053,.228],[-.014,.348],[.087,.309],[.03,.213]);
  p.disk(ochre,.057,.361,17,.106,16);
  p.cut(ochre,17,[.135,.408],[.192,.341],[.145,.33],[.124,.273],[.065,.28]);
  p.cut(navy,18,[-.069,.397],[.014,.486],[.122,.447],[.137,.402],[-.016,.334]);
  p.disk(navy,.121,.371,19,.012,6);
  p.brace(red,-.086,.412,.126,.45,.036,20);
  p.cut(red,19,[-.103,.236],[.021,.204],[.005,.279]);
  p.cut(red,19,[-.073,.26],[-.23,.327],[-.147,.233]);
  p.brace(ochre,.133,.068,.294,.193,.064,18);
  p.disk(ochre,.291,.202,18,.043,8);
  p.brace(lapis,-.031,.19,.141,.054,.109,19);
  p.brace(paper,.063,.14,.124,.091,.108,20);
  // A canvas carrier with two straps and a waxed bandage label.
  p.rect(navy,-.296,.111,20,.318,.341);
  p.rect(ochre,-.296,.116,21,.281,.292);
  p.rect(gold,-.296,.18,22,.281,.124);
  for(const x of [-.391,-.197])p.rect(lapis,x,.117,23,.026,.289);
  p.disk(paper,-.294,.117,24,.074,12);
  p.rect(red,-.294,.117,25,.033,.106);
  p.rect(red,-.294,.117,26,.106,.033);
  for(const [x,y] of [[-.404,.419],[-.273,.493]]){
    p.brace(lapis,x-.065,y+.023,x,y,.018,12);
    p.brace(lapis,x,y,x+.086,y+.031,.018,12);
  }
}

function lock(p){
  skyline(p,true);
  // The same incline crosses both compositions. The control unit has
  // intercepted the car and dropped a red shoe onto its drive wheel.
  for(let i=0;i<12;i++){
    const x=-.54+i*.094,y=-.495+i*.025;
    p.brace(navy,x-.02,y-.056,x+.013,y+.056,.055,11);
  }
  for(const h of [-.542,-.473])p.brace(sky,-.59,h,.59,h+.307,.026,12);
  for(const x of [-.343,.087]){
    p.disk(navy,x,-.316+x*.253,13,.087,12);
    p.disk(gold,x,-.316+x*.253,14,.043,10);
  }
  const car=(mat,x,y,w,h,z)=>{
    const at=(u,v)=>[x+u*w,y+(x+u*w)*.258+v*h,z];
    p.patch(mat,[at(0,0),at(1,0),at(1,1),at(0,1)]);
  };
  car(navy,-.492,-.295,.734,.449,15);
  car(gold,-.463,-.263,.675,.389,16);
  car(paper,-.528,.125,.797,.049,17);
  for(let i=0;i<4;i++){
    const x=-.434+i*.161;
    car(lapis,x,-.117,.133,.206,17);
    car(sky,x+.011,-.001,.106,.073,18);
    car(ochre,x,-.221,.133,.061,18);
  }
  p.brace(sky,-.56,.286,.572,.526,.018,12);
  p.brace(paper,-.163,.112,-.089,.376,.031,18);
  p.disk(navy,-.089,.383,19,.055,10);
  p.disk(gold,-.089,.383,20,.029,8);
  for(const [i,mat] of [navy,sky,lapis].entries())p.disk(mat,.33,.227,18+i,.237-i*.034,24);
  for(let i=0;i<4;i++){
    const dx=.157*Math.cos(i*Math.PI/4),dy=.157*Math.sin(i*Math.PI/4);
    p.brace(pool,.33-dx,.227-dy,.33+dx,.227+dy,.036,21);
  }
  p.disk(navy,.33,.227,22,.091,16);
  p.disk(red,.33,.227,23,.061,12);
  p.disk(paper,.349,.248,24,.021,8);
  p.rect(red,.336,-.018,23,.247,.102);
  p.brace(red,.41,-.038,.495,-.278,.095,23);
  p.disk(navy,.476,-.205,24,.051,10);
  p.disk(paper,.476,-.205,25,.026,8);
  for(let i=0;i<6;i++)p.rect(i===2?red:sky,-.518+.052*i,.451,17,.026,i%2?.099:.046);
}

export function paintSwitchback(m){
  for(const [x,paint] of [[1.1,porter],[3.9,lock]]){
    const p=tile(m,x);
    surround(p);
    paint(p);
    for(let i=-2;i<=2;i++){
      p.rect("granite",.246*i,.002,28,.005,1.201);
      p.rect("granite",0,.238*i,29,1.228,.005);
    }
  }
}

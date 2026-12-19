import {box,face,instance,mesh,strut} from "./depot/geometry.js";

const steel="flSteel",iron="flIron",black="flRubber",silver="flAluminium",oak="flCedar",
  cloth="flCloth",copper="flCopper",wine="cwWine",soot="cwSoot",bone="cwBone",brass="cwBrass",
  tile="cwTile",green="cwLeaf",shade="cwShade",ice="flGlow",fire="flLamp",clay="cwClay",blue="cwIndigo";
const tau=Math.PI*2;

// Local coordinates on a vertical face. Outward depth is in millimetres.
function board(m,x,y,z,side=1){
  const patch=(mat,mm,p)=>{
    const corners=p.map(([u,v])=>[x+u,y+v,z+side*mm*.001]);
    face(m,mat,side<0?corners.reverse():corners);
  };
  const rect=(mat,l,b,w,h,t)=>patch(mat,t,[[l,b],[l+w,b],[l+w,b+h],[l,b+h]]);
  const disc=(mat,u,v,r,t,n=12)=>patch(mat,t,Array.from({length:n},(_,i)=>
    [u+r*Math.cos(tau*i/n),v+r*Math.sin(tau*i/n)]));
  return {patch,rect,disc,side};
}

function frond(p,u,v,w,h,t,colour){
  const leaf=(mat,d,points)=>p.patch(mat,d,points.map(([x,y])=>[u+w*x,v+h*y]));
  // On the outward fan the blade tip folds back over the opposite half.
  // Its third triangle lies entirely inside the adjoining blade face.
  if(p.side>0){
    leaf(colour,t,[[0,0],[.51,.16],[.77,.48],[.83,.85]]);
    leaf(colour,t,[[0,0],[1,1],[.3,.76],[.075,.4]]);
  }else leaf(colour,t,[[0,0],[.51,.16],[.77,.48],[.83,.85],[1,1],[.3,.76],[.075,.4]]);
  leaf(shade,t+1,[[0,0],[.51,.16],[.77,.48],[1,1]]);
  leaf(green,t+2,[[0,0],[.436,.366],[1,1]]);
}

function seedTray(p,u,w,i){
  const x=u+w*.5;
  p.rect(shade,u,.161,w,.685,1);
  for(let j=0;j<3;j++){
    const y=.187+j*.216;
    for(const s of [-1,1])frond(p,x,y+.057,s*w*(j===i%3 ? .432 : .343),.142,4,green);
    p.rect(j===i%3?brass:oak,u+.012,y,w-.024,.087,10);
    p.rect(bone,x-.024,y+.02,.048,.047,12);
    p.rect(black,x-.015,y+.039,.03,.012,14);
  }
}

function firingCase(p,u,w,i){
  p.rect(iron,u,.163,w,.697,1);
  for(let row=0;row<5;row++){
    const y=.177+row*.132;
    for(let col=0;col<3;col++){
      const x=u+col*w/3,n=i*7+row*3+col;
      p.rect([clay,copper,wine,oak][n%4],x+.006,y,w/3-.012,.119,4);
      if(n%5===2)p.patch(soot,6,[[x+.008,y+.013],[x+w*.162,y+.115],[x+.008,y+.115]]);
    }
  }
  p.rect(soot,u+w*.121,.382,w*.758,.244,9);
  p.rect(bone,u+w*.341,.429,w*.318,.151,11);
  p.rect(bone,u+w*.21,.478,w*.58,.053,13);
  p.rect(wine,u+w*.394,.455,w*.212,.098,15);
  p.rect(wine,u+w*.307,.487,w*.386,.035,17);
}

function weave(p,u,v,w,h,t,accent){
  const motif=(mat,r,d)=>p.patch(mat,t+d,[[u-r*w,v],[u,v-r*h],[u+r*w,v],[u,v+r*h]]);
  motif(accent,1,0);
  motif(blue,.735,2);
  motif(bone,.54,4);
  motif(wine,.28,6);
}

// box() and strut() each append six quads in solid()'s face order. Keep its
// winding, normals and seams on every exposed surface.
const minusZ=0,plusZ=1,minusX=2,plusX=3,bottom=4,top=5;
const startCap=0,endCap=1;

function omitSides(m,sides){
  const first=m.faces.length-6;
  for(let i=5;i>=0;i--)if(sides.includes(i))m.faces.splice(first+i,1);
}
function gardenBox(m,material,x,y,z,w,h,d,hidden){
  box(m,material,x,y,z,w,h,d);
  omitSides(m,hidden);
}
function insetStrut(m,mat,a,b,w,buried){
  strut(m,mat,a,b,w);
  omitSides(m,buried);
}

export function canopyScreen(key,block,index){
  const m=mesh("frontline-screen-"+index),length=Math.max(block.w,block.d);
  const rain=key==="rain-gardens",kiln=key==="kiln-arcade",trim=rain?tile:kiln?clay:blue;
  const bays=Math.max(1,Math.round(length/(kiln ? 1.64 : 1.15))),pitch=.87/bays;
  const clad=(material,x,y,z,w,h,d,hidden)=>rain?gardenBox(m,material,x,y,z,w,h,d,hidden):box(m,material,x,y,z,w,h,d);
  const waterCache=key==="marrakesh" && index===0;
  clad(iron,0,.501,0,.976,.947,.899,[bottom,top]);
  if(waterCache)omitSides(m,[plusZ]);
  box(m,black,0,.063,0,1,.126,1);
  box(m,trim,0,.946,0,1,.108,.98);
  for(const s of [-1,1]){
    const p=board(m,0,0,s*.45,s);
    for(let i=0;i<bays && !(waterCache && s>0);i++){
      const u=-.435+i*pitch,w=pitch-.008;
      if(rain)seedTray(p,u,w,index+i);
      else if(kiln)firingCase(p,u,w,index+i);
      else{
        p.rect((i+index)%3===1?tile:blue,u,.156,w,.705,1);
        for(let j=0;j<3;j++)weave(p,u+w/2,.29+j*.218,w*.424,.111,5,j===1?clay:brass);
        for(let j=0;j<7;j++)p.rect(bone,u+w*(.073+j*.136),.155,w*.059,.04,14);
      }
    }
    for(const h of [.134,.881])clad(oak,0,h,s*.471,.917,.045,.056,h===.134?[s>0?minusZ:plusZ,bottom]:[s>0?minusZ:plusZ]);
    box(m,steel,s*.469,.511,0,.052,.755,.956);
    clad(black,s*.493,.517,0,.014,.165,.387,[s>0?minusX:plusX]);
    clad(brass,s*.495,.553,0,.01,.031,.306,[minusZ,plusZ,s>0?minusX:plusX,bottom,top]);
    for(const y of [.193,.811])for(const j of [-1,1])clad(silver,s*.47,y,j*.481,.034,.053,.025,[j>0?minusZ:plusZ]);
  }
  return m;
}

// A small number of faceted rings describe the changing radius of a kiln,
// a pipe collar or an open vessel. Intervals share their edge positions.
function turned(m,x,z,profile,n=12){
  const point=(r,y,j)=>[x+r*Math.cos(tau*j/n),y,z+r*Math.sin(tau*j/n)];
  for(let i=1;i<profile.length;i++){
    const [a,u]=profile[i-1],[b,v,mat]=profile[i];
    for(let j=0;j<n;j++)face(m,mat,[point(a,u,j),point(b,v,j),point(b,v,j+1),point(a,u,j+1)]);
  }
}

function rainHouse(m,detail,drum){
  // The collection rail follows the two existing roof valleys. A broken
  // collector at the west end has been repurposed as a shade for seedlings.
  const z=-7.46;
  for(const s of [-1,1]){
    box(m,steel,7*s,4.879,z,.421,1.93,.459);
    insetStrut(m,tile,[7*s,4.076,z],[10*s,5.547,z],.203,[startCap]);
    box(m,brass,7*s,5.544,z,.682,.331,.69);
  }
  gardenBox(m,soot,0,5.773,z,23.78,.252,.427,[top]);
  box(m,silver,0,5.931,z,23.82,.074,.462);
  for(let i=-9;i<=9;i++)gardenBox(m,steel,i*1.202,5.754,z-.233,.296,.166,.098,[plusZ]);
  // Articulated green survey head. Each opened leaf is a folded pair of
  // photovoltaic faces with an exposed vein and two independently angled tips.
  const x=3.197,y=7.868;
  box(m,iron,x,6.088,z,2.163,.35,.985);
  for(const s of [-1,1]){
    drum(m,black,x+s*.73,5.989,z,.277,.277,1.087,10);
    drum(m,brass,x+s*.73,5.989,z,.151,.151,1.122,10);
    insetStrut(m,steel,[x+s*.754,6.04,z],[x+s*.823,y,z],.33,[startCap,endCap]);
    // The hub encloses its upper cap and the support encloses its inward face.
    insetStrut(m,green,[x+s*.746,6.302,z-.177],[x+s*.746,7.395,z-.177],.074,[endCap,5]);
  }
  for(let k=0;k<7;k++){
    const a=tau*(k+.25)/7;
    const point=(r,u,d)=>[x+Math.cos(a)*r-Math.sin(a)*u,y+Math.sin(a)*r+Math.cos(a)*u,z+d];
    for(const s of [-1,1]){
      const base=point(.924,s*.242,.203),mid=point(2.022,s*.71,.113),tip=point(2.738,s*.386,-.185);
      const joint=point(1.96,0,-.261),end=point(2.975,0,-.412);
      face(m,s<0?shade:tile,[point(.874,0,-.116),joint,mid,base]);
      face(m,s<0?tile:green,[joint,end,tip,mid]);
      insetStrut(m,steel,base,mid,.054,[startCap]);
      strut(m,brass,mid,tip,.046);
      strut(m,steel,tip,end,.057);
    }
    insetStrut(m,ice,point(.81,0,-.22),point(2.93,0,-.44),.06,[startCap]);
  }
  drum(m,black,x,y,z,1.155,1.155,1.121,18);
  drum(m,steel,x,y,z,1.024,1.024,1.3,18);
  drum(m,ice,x,y,z,.817,.817,1.378,18);
  drum(m,soot,x,y,z,.691,.691,1.42,18);
  drum(m,tile,x,y,z,.485,.485,1.438,18);
  drum(m,black,x,y,z,.272,.272,1.479,14);
  drum(m,bone,x-.15,y+.208,z-.756,.086,.086,.047,8);

  // Torn strips of shade cloth bridge the south eave. Their anchors and
  // the gaps between them are visible from both corners of the seed bank.
  for(let j=0;j<10;j++){
    const x0=-12.42+j*1.331;
    const point=(u,v)=>[x0+u,4.756-.973*v-.078*Math.sin(Math.PI*u/1.331),-7.12-2.959*v];
    if(j!==4){
      face(m,j%2?green:shade,[point(0,0),point(1.331,0),point(1.331,j===5 ? .721 : 1),point(0,j===3 ? .68 : 1)]);
      const start=point(0,j===3 ? .68 : 1),end=point(1.331,j===5 ? .721 : 1);
      if(j===3 || j===5)strut(m,j%2?bone:brass,start,end,.069);
      else insetStrut(m,j%2?bone:brass,start,end,.069,[4]); // The rail covers the straight hem underneath.
    }
    strut(m,oak,point(0,0),point(0,1),.059);
    if(j%3===0)strut(m,iron,point(0,1),[x0,3.606,-8.203],.085);
  }
  box(m,oak,-5.765,3.736,-10.079,13.52,.089,.104);
  // Climbers are pinned to the plaster, clear of the paths. Short stalks,
  // seed tassels and ochre flower heads break the straight lower roofline.
  const wall=board(detail,0,0,-8.256,-1);
  for(const x0 of [-11.48,-8.76,-5.98,-3.07,.04,12.898]){
    const drop=1.32+.83*Math.sin(x0*3.177);
    const stem=t=>[x0+.241*Math.sin(t*5),3.297-drop*t,-8.291];
    for(let i=0;i<6;i++){
      const t=i/6,[u,v]=stem(t);
      strut(detail,shade,stem(t),stem(t+1/6),.035);
      frond(wall,u,v,(i%2?1:-1)*(.38+t*.196),-.415,44+i*3,i%3===1?tile:green);
      if(i===3)wall.disc(brass,u,v,.133,69,8);
    }
  }
  const mural=board(detail,7.21,1.759,-8.262,-1);
  mural.rect(shade,-4.419,-1.188,8.838,2.376,4);
  mural.rect(tile,-4.302,-1.079,8.604,2.158,9);
  for(const s of [-1,1]){
    for(let j=0;j<3;j++){
      const x0=s*(1.633+j*.826);
      frond(mural,x0,-.662,s*.499,1.221,16,green);
      mural.disc(brass,x0,.391,.199,26,9);
    }
    mural.patch(bone,23,[[0,-.91],[s*.89,-.406],[s*.887,.443],[0,.936]]);
    mural.patch(shade,27,[[0,-.744],[s*.737,-.343],[s*.737,.38],[0,.797]]);
    frond(mural,0,-.274,s*.521,.517,31,bone);
  }
  mural.disc(brass,0,.425,.136,37);
  // The back of the wall carries the exchange's pressed seed specimens.
  box(detail,oak,7.22,1.644,-7.723,4.148,2.031,.051);
  const p=board(detail,7.22,1.644,-7.695);
  p.rect(shade,-1.992,-.954,3.984,1.908,2);
  for(let i=0;i<3;i++){
    const u=(i-1)*1.253;
    p.rect(bone,u-.561,-.82,1.122,1.64,6);
    p.rect(shade,u-.014,-.465,.028,.785,9);
    for(let j=0;j<=i;j++)frond(p,u,-.409+j*.149,j%2 ? .302 : -.321,.31,11+j*3,green);
    const n=[10,6,5][i];
    for(let j=0;j<n;j++){
      const a=j*tau/n;
      const polar=(r,b)=>[u+r*Math.cos(b),.331+r*Math.sin(b)];
      p.patch([clay,blue,wine][i],25,[polar(.06,a),polar(.279,a-2.61/n),polar(.364,a),polar(.28,a+2.61/n)]);
    }
    p.disc(brass,u,.331,.143,28);
    p.rect(soot,u-.403,-.687,.568,.047,27);
    for(let j=0;j<=i;j++)p.rect([clay,blue,wine][i],u+.243+.065*j,-.732,.052,.135,29);
    p.rect(brass,u-.082,.736,.164,.112,28);
  }
}

function firingHall(m,detail,drum){
  // Stepped firebrick courses, a torn collar and the open throats of the two kilns.
  for(const [x,h,z] of [[-5.54,11.4,-5.03],[-1.96,9.22,-6.638]]){
    const r=x<-5?1.659:1.139;
    turned(m,x,z,[[r,3.919],[r,5.43,wine],[r*1.04,5.51,black],[r*1.04,5.722,steel],
      [r,5.77,black],[r*.872,6.52,clay],[r*.613,h-1.52,copper],[r*.562,h-.614,clay],
      [r*.633,h-.52,iron],[r*.633,h,soot],[r*.51,h,brass],[r*.495,h-.726,black]],14);
    for(const y of [6.788,h-1.876]){
      const rad=r*(.872-.259*(y-6.52)/(h-8.04))+.032;
      turned(m,x,z,[[rad,y],[rad,y+.17,steel]],14);
    }
    box(m,iron,x,4.564,z-1.55,.52,.85,2.174);
    for(const s of [-1,1])box(m,copper,x+s*.406,5.036,z-2.764,.156,.164,2.578);
    for(let i=0;i<8;i++)box(m,i===6?brass:iron,x+(i-4)*.303,5.171,z-r-.047,.196,.318,.081);
  }
  // A demonstration casting stands above the feed ram. Heel, saddle,
  // opposing thumb and three phalanges articulate around visible steel pins.
  const x=3.815,z=-9.01;
  turned(m,x,z,[[1.545,3.852],[1.545,4.579,steel],[1.425,4.579,black],[1.425,4.943,brass],
    [1.03,4.943,iron],[1.03,5.848,soot],[1.204,5.94,silver],[1.204,6.293,steel]],12);
  for(let i=0;i<10;i++){
    const a=tau*i/10;
    box(m,i===2?fire:ice,x+1.057*Math.cos(a),5.4,z+1.057*Math.sin(a),.17,.646,.161);
  }
  box(m,steel,x,7.141,z,2.324,1.981,1.025);
  box(m,bone,x,7.154,z,2.493,1.64,1.095);
  for(let i=0;i<4;i++)box(m,copper,x-.829+.549*i,7.272,z, .342,1.554,1.137);
  drum(m,iron,x,7.108,z,.593,.593,1.243,14);
  drum(m,fire,x,7.108,z,.453,.453,1.273,14);
  drum(m,soot,x,7.108,z,.277,.277,1.308,12);

  function joint(a,b,w){
    drum(m,iron,...a,w*.607,w*.607,w*1.342,10);
    drum(m,brass,...a,w*.291,w*.291,w*1.433,8);
    const tip=t=>a.map((v,i)=>v+(b[i]-v)*t);
    strut(m,steel,a,b,w*.688,w*.721);
    strut(m,bone,tip(.197),tip(.876),w,w*.936);
    strut(m,clay,tip(.664),tip(.764),w*1.022,w*.987);
    return b;
  }
  for(let i=0;i<4;i++){
    const u=i-1.5,len=[.773,1.037,1.108,.994][i];
    const a=[x+u*.623,8.012-.091*Math.abs(u),z];
    const b=joint(a,[a[0]+u*.123,8.019+len,z+.073],.474);
    const c=joint(b,[b[0]+u*.064,b[1]+len*.778,z-.116],.413);
    joint(c,[c[0]+u*.046,c[1]+len*.527,z-.462],.349);
  }
  const thumb=joint([x+1.04,6.929,z],[x+1.785,7.603,z-.153],.618);
  joint(thumb,[x+2.061,8.347,z-.404],.486);

  // The rescue crew fitted a sloping cloth awning and a beacon above the entrance.
  for(let i=-4;i<=4;i++){
    const u=i*.559;
    face(m,i%2?bone:wine,[[u-.279,4.237,-12.06],[u+.279,4.237,-12.06],
      [u+.279,3.751,-13.643],[u-.279,3.751,-13.643]]);
    box(m,i%2?bone:wine,u,3.679,-13.644,.559,.146,.022);
  }
  for(const s of [-1,1])strut(m,steel,[s*2.46,3.571,-12.14],[s*2.46,3.736,-13.656],.086);
  box(m,iron,0,4.858,-12.16,1.707,1.717,.252);
  box(m,wine,0,4.858,-12.301,1.539,1.558,.079);
  box(m,bone,0,4.858,-12.362,1.082,.332,.045);
  box(m,bone,0,4.858,-12.382,.336,1.081,.026);

  // Splints, dressings and the articulated hand pattern on the inside wall.
  const h=board(detail,-4.976,1.596,-11.783);
  h.rect(oak,-1.79,-1.049,3.58,2.098,2);
  h.rect(soot,-1.715,-.964,3.43,1.928,6);
  h.rect(tile,-.751,-.916,1.502,1.832,9);
  h.rect(bone,-.411,-.384,.813,.674,12);
  h.rect(bone,-.246,-.682,.493,.387,13);
  for(let i=0;i<4;i++){
    const u=-.301+i*.204;
    const tip=[.618,.778,.846,.734][i];
    h.rect(bone,u-.068,.233,.136,tip-.233,15);
    for(let j=0;j<3;j++)h.disc(soot,u,.266+j*(tip-.232)/3,.036,19,7);
  }
  h.patch(bone,18,[[.301,-.202],[.584,.216],[.651,.185],[.388,-.325]]);
  h.disc(wine,0,-.061,.176,20);
  h.disc(soot,0,-.061,.107,22);
  for(const s of [-1,1]){
    const u=s*1.246;
    for(let j=0;j<3;j++)box(detail,j===1?cloth:oak,-4.976+u+(j-1)*.198,1.689,-11.751,.15,1.442,.041);
    for(const v of [1.24,2.135])box(detail,s===1?wine:bone,-4.976+u,v,-11.718,.702,.152,.022);
    h.rect(bone,-.116+u,-.853,.232,.111,42);
  }
}

// The two ends of the western crossing have opposite wayfinding marks.
// Relief stays against the original walls. The machinery sits on the roof.
function riverHouse(m){
  const x=-19.32,z=2.84;
  const p=board(m,x,0,z,-1);
  const fan=(mat,d,points)=>p.patch(mat,d,points);
  const strip=(mat,t,a,b,w)=>{
    const [u,v]=a,[r,s]=b,l=Math.hypot(s-v,r-u);
    const h=(v-s)*w/(2*l),k=(r-u)*w/(2*l);
    fan(mat,t,[[u-h,v-k],[r-h,s-k],[r+h,s+k],[u+h,v+k]]);
  };

  // Hand-laid tiles frame the last public well. Two repaired stones carry
  // the blues of the weaving house instead of the old cream glaze.
  const arch=(r,i)=>[r*Math.cos(Math.PI*i/16),1.69+.94*r*Math.sin(Math.PI*i/16)];
  p.rect(soot,-2.14,.26,4.28,1.43,12);
  fan(soot,12,Array.from({length:17},(_,i)=>arch(2.14,i)));
  for(let i=0;i<16;i++){
    const fill=i===3||i===12 ? blue : i%2 ? brass : bone;
    fan(fill,24,[arch(2.15,i),arch(2.42,i),arch(2.42,i+1),arch(2.15,i+1)]);
    fan(tile,18,[arch(2.01,i),arch(2.11,i),arch(2.11,i+1),arch(2.01,i+1)]);
  }
  for(const s of [-1,1]){
    const u=s*2.29;
    p.rect(tile,u-.135,.21,.27,1.48,26);
    p.rect(bone,u-.204,1.585,.408,.111,33);
    p.rect(oak,u-.214,.219,.428,.174,34);
    for(let i=0;i<3;i++){
      const v=.58+i*.395;
      fan(brass,33,[[u-.115,v],[u,v-.17],[u+.115,v],[u,v+.17]]);
    }
    // The lines of the reed bed continue the green border.
    for(let j=0;j<4;j++){
      const a=s*(1.32+j*.152),b=1.27+.285*(j%3);
      strip(tile,42,[a,.45],[a+s*.092,b],.043);
      fan(green,46,[[a,.69],[a+s*.158,.943],[a+s*.22,1.221]]);
      strip(brass,47,[a+s*.092,b-.04],[a+s*.129,b+.178],.072);
    }
  }
  p.disc(clay,.17,2.415,.944,22,28);
  p.disc(brass,.17,2.415,.794,24,24);
  for(let j=0;j<4;j++){
    const y=.44+j*.183,w=1.98-.215*(j%2);
    for(const s of [-1,1]){
      fan(j%2?blue:tile,28,[[0,y+.11],[s*w,y],[s*w,y+.106],[0,y+.216]]);
      p.rect(j%2?tile:bone,s*(.88-.1*j)-.277,y+.11,.554,.029,36);
    }
    p.rect(brass,-.27+.052*j,y+.137,.54-.104*j,.047,38);
  }
  // A long-legged white heron with a folded wing and a bent neck.
  strip(brass,50,[-.53,.87],[-.42,1.73],.05);
  strip(brass,50,[-.29,.91],[-.259,1.702],.05);
  fan(bone,55,[[-1.46,1.57],[-.72,1.956],[.35,1.893],[.104,1.57],[-.395,1.432]]);
  fan(tile,60,[[-1.595,1.48],[-.62,1.992],[-.082,1.909],[-.601,1.689]]);
  fan(ice,63,[[-1.118,1.638],[-.559,1.909],[-.27,1.884]]);
  fan(bone,56,[[.012,1.588],[.402,1.94],[.023,2.308],[-.178,2.289],[-.114,1.858]]);
  fan(bone,58,[[-.178,2.289],[.19,2.812],[.428,2.798],[.017,2.142]]);
  p.disc(bone,.405,2.738,.18,63);
  p.disc(soot,.465,2.779,.052,67,8);
  fan(brass,66,[[.536,2.671],[.518,2.806],[1.239,2.586]]);
  // Copper rain pipe and a repaired joint beside the mural.
  const u=x+2.897;
  p.rect(soot,2.783,.148,.227,4.136,15);
  p.rect(copper,2.807,.159,.18,4.12,38);
  p.rect(brass,2.849,.177,.03,4.08,46);
  for(const h of [.441,1.422,3.594])box(m,steel,u,h,z-.043,.261,.091,.081);
  p.rect(bone,2.801,1.618,.209,.241,53);
  strip(wine,57,[2.806,1.65],[3.014,1.789],.052);
  box(m,oak,x+.173,4.294,z-.033,6.797,.144,.117);
}

function meteringStation(m){
  // The old pottery now feeds a machine-controlled pair of settling tanks.
  const x=-20,z=-17.4;
  const p=board(m,x,0,z);
  p.rect(iron,-2.594,.126,5.188,4.478,14);
  p.rect(soot,-2.217,.22,4.434,4.166,22);
  p.rect(black,-1.26,.245,2.52,4.106,26);
  for(const s of [-1,1]){
    const u=s*1.742;
    p.rect(steel,u-.286,.647,.572,3.345,29);
    for(let i=0;i<10;i++)p.rect(i===8?ice:iron,u-.27,.813+.306*i,.54,.165,32);
    p.rect(copper,3.058*s-.096,.172,.192,4.888,37);
    p.rect(brass,3.058*s-.034,.179,.038,4.882,42);
    for(const h of [.533,2.34,4.32])p.rect(steel,3.058*s-.154,h,.308,.144,51);
    p.rect(iron,3.058*s-.216,.043,.432,.345,55);
    const cx=x+s*2.109;
    turned(m,cx,-19.07,[[.95,5.376],[.95,5.69,iron],[.765,5.853,copper],
      [.765,6.881,steel],[.811,6.913,ice],[.811,7.038,iron],[.579,7.245,steel],[.193,7.4,iron]],10);
    box(m,black,cx,7.401,-19.07,.42,.111,.416);
    strut(m,copper,[cx,6.375,-18.976],[x+s*3.058,6.375,-18.976],.202);
    strut(m,copper,[x+s*3.058,6.453,-18.976],[x+s*3.058,5.38,-18.976],.202);
  }
  box(m,iron,x,4.739,z-.035,5.791,.216,.263);
  p.rect(ice,-.811,4.547,1.622,.073,49);
  // The ring and drop can be read even from the far end of the crossing.
  p.disc(steel,0,2.666,1.343,39,24);
  p.disc(soot,0,2.666,1.169,46,24);
  const radial=(i,r)=>[Math.cos(tau*i/12)*r,2.666+Math.sin(tau*i/12)*r];
  for(let i=0;i<12;i++){
    p.patch(i===7||i===8?copper:ice,58,[
      radial(i,.891),radial(i,1.055),radial(i+.84,1.055),radial(i+.84,.891)]);
  }
  p.disc(ice,0,2.493,.369,59,14);
  p.patch(ice,60,[[-.332,2.619],[.332,2.619],[0,3.343]]);
  for(let j=0;j<3;j++)p.rect(steel,-.653,.563+j*.184,1.306,.103,51);
}

function addWaterRoute(scene){
  for(const [id,build] of [["heron",riverHouse],["meter",meteringStation]]){
    const panel=mesh("frontline-"+id);
    build(panel);
    scene.meshes.push(panel);
    scene.instances.push(instance(panel.id,0,0,0));
  }
}

function dyersCourt(m,detail,drum){
  // Two roof winches still hold the old drying line above the souk gate.
  // The warp of each cloth follows the sag in the upper cable. Keep even
  // the torn ends above players, including where they cross the two steps.
  const line=t=>[-12.171+25.044*t,7.835+.661*t-1.29*Math.sin(Math.PI*t),-13.117-.57*Math.sin(Math.PI*t)];
  for(let i=0;i<28;i++)strut(m,soot,line(i/28),line((i+1)/28),.071);
  for(const t of [0,1]){
    const [x,y,z]=line(t);
    box(m,steel,x,y-1.35,z+.46,.326,3.19,.33);
    strut(m,iron,[x,y,z+.451],[x,5.66,z+2.31],.212);
    box(m,brass,x,y,z+.155,.518,.367,1.151);
    drum(m,iron,x,y,z,.446,.446,.613,14);
    drum(m,copper,x,y,z,.241,.241,.694,12);
  }
  for(let j=0;j<10;j++){
    if(j===5)continue;
    const t=.049+j*.095,len=[2.022,2.49,1.72,2.202,1.941][j%5];
    const fabric=[blue,wine,brass,tile][j%4];
    const point=(u,v)=>{
      const [x,y,z]=line(t+.073*u);
      const hem=(j===6 && u>.62 ? .71 : 1);
      return [x,y-.139-len*v*hem,z-.054+.093*Math.cos(3*Math.PI*u)+.199*v*v];
    };
    for(const u of [.024,.976])strut(m,oak,line(t+.073*u),point(u,.077),.061);
    for(let i=0;i<6;i++){
      const u=i/6,w=(i+1)/6;
      const band=(mat,a,b)=>face(m,mat,[point(u,a),point(w,a),point(w,b),point(u,b)]);
      band(fabric,0,.208);
      band(bone,.208,.238);
      band(fabric,.238,.73);
      band(i%2?brass:bone,.73,.832);
      band(fabric,.832,1);
      if(j%3===0)strut(m,bone,point(u,.99),point(u,1.077),.034);
    }
  }
  // Automated colour sorter suspended in the empty place on the line.
  const [sx,sy,sz]=line(.569);
  box(m,iron,sx,sy-.011,sz,2.226,.406,.63);
  for(const s of [-1,1]){
    const x=sx+s*.762;
    drum(m,black,x,sy+.188,sz,.239,.239,.683,12);
    strut(m,brass,[x,sy,sz],[sx+s*.699,sy-.937,sz],.14);
    strut(m,steel,[sx+s*.699,sy-.937,sz],[sx+s*.483,sy-1.339,sz],.127);
  }
  drum(m,soot,sx,sy-.726,sz,.64,.64,.689,16);
  drum(m,ice,sx,sy-.726,sz,.438,.438,.747,16);
  drum(m,blue,sx,sy-.726,sz,.316,.316,.806,14);
  drum(m,black,sx,sy-.726,sz,.179,.179,.838,10);

  // Dyers record the recipe as three sample lengths in the family courtyard.
  const x=-3.72;
  box(detail,oak,x,1.817,12.576,3.482,2.318,.045);
  const p=board(detail,x,1.817,12.552,-1);
  p.rect(soot,-1.68,-1.093,3.36,2.186,2);
  for(let j=0;j<3;j++){
    const u=1.066*(j-1),mat=[tile,blue,wine][j];
    const bottom=-.682-.094*j;
    p.rect(mat,u-.467,bottom,.934,.874-bottom,6);
    for(const s of [-1,1]){
      p.rect(brass,u+s*.393-.017,bottom,.034,.878-bottom,9);
      p.rect(bone,u+s*.317-.011,bottom,.022,.878-bottom,9);
    }
    for(let i=0;i<3;i++)weave(p,u,.552-i*.449,.256,.21,14,j===1?brass:bone);
    for(let k=0;k<11;k++)p.rect(k%2?mat:bone,u-.401+.079*k,bottom-.092,.038,.106,12);
    for(const s of [-1,1])p.disc(brass,u+s*.302,.829,.065,26,8);
  }
  box(detail,brass,x,2.734,12.514,3.308,.06,.041);
  return [sx,sy,sz];
}

// Reuse the grade of each ramp and keep the central deck port uncovered.
export function canopyTreads(layer,profileIsDyer,plates,pitch,d,w,level){
  for(let j=0;j<plates;j++){
    const v=-d+pitch*(j+.5);
    for(const s of [-1,1]){
      const patch=(mat,x,y,r,h)=>layer(mat,[[x-r,y],[x,y+r],[x+r,y],[x,y-r]],h);
      const u=(w-.325)*s;
      patch(profileIsDyer?soot:black,u,v,.123,.018);
      patch(profileIsDyer?brass:ice,u,v,.086,.02);
      if(level)continue;
      if(profileIsDyer){
        const q=.236*s;
        patch(j%2?tile:blue,q,v,.182,.012);
        patch(bone,q,v,.12,.014);
        patch(wine,q,v,.075,.016);
      }else{
        const a=s*.108;
        layer("flGlazedJade",[[0,v-.122],[a,v-.062],[a*2,v+.102],[a,v+.067]],.012);
      }
    }
  }
}

const districts={"rain-gardens":rainHouse,"kiln-arcade":firingHall,marrakesh:dyersCourt};
export function addCanopySite(scene,key,drum){
  const build=districts[key];
  if(!build)return;
  Object.assign(scene.materials,{
    [wine]:{color:"#a53031"},[soot]:{color:"#182836"},[bone]:{color:"#f5e8c5"},
    [brass]:{color:"#e6aa3a"},[tile]:{color:"#27817c"},[green]:{color:"#87ac4d"},
    [shade]:{color:"#255240"},[clay]:{color:"#da633f"},[blue]:{color:"#33499e"}
  });
  const m=mesh("frontline-canopy"),detail=mesh("frontline-workbench");
  const scanner=build(m,detail,drum);
  scene.fitCastingTrolley?.(scene.meshes);
  scene.fitRainGarden?.(scene.meshes,m,scene.frontline.cover);
  if(key==="marrakesh"){
    addWaterRoute(scene);
    scene.fitCistern(scene.meshes,m,scanner);
  }
  scene.meshes.push(m,detail);
  scene.instances.push(instance(m.id,0,0,0),instance(detail.id,0,0,0));
}

import {box,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// Measurements in mm on the outside of the north glasshouse pane.
// Positive U points to the reader's right and depth out into the court.
const point=([u,y,d])=>[-3.66-u/1000,y/1000,9+d/1000];
export const bellowsSites=[[-1120,1730,490],[0,1731,520],[1120,1730,490]].map(point);
const times={idle:0,pump:800,bleed:720,under:850,over:850,bloom:4400};
const smooth=u=>u<=0?0:u>=1?1:u*u*(3-2*u);
const tau=Math.PI*2;

export function bellowsPressure({stage,from,level=0,elapsed=0,still}){
  const goal=Math.max(0,Math.min(5,level));
  if(still||!Number.isFinite(from)||stage==="idle")return goal;
  const f=smooth(elapsed/(stage==="pump"?610:stage==="bleed"?560:380));
  return f===1?goal:from+(goal-from)*f;
}

const night=[8,31,43],ink=[12,47,63],slate=[56,84,98];
const teal=[14,99,107],patina=[23,136,132],mint=[100,244,200];
const brass=[203,115,41],bronze=[146,73,29],gold=[255,186,56],sun=[255,218,97],cream=[255,244,202];
const wood=[99,47,31],ox=[103,35,40],wine=[152,44,39],brick=[198,74,38],red=[255,64,44];
const ice=[173,244,255],blue=[43,179,245],cobalt=[15,99,169],moss=[38,135,75];
const jade=[64,175,92],lime=[166,224,84],tip=[217,251,141];

const part=(m,c,x,y,z,w,h,d)=>box(m,c,...point([x,y,z]),w/1000,h/1000,d/1000);
const rod=(m,c,a,b,w)=>strut(m,c,point(a),point(b),w/1000);
const line=(p,c,xy,w,d)=>{
  for(let j=1;j<xy.length;j++)p.brace(c,...xy[j-1],...xy[j],w,d);
};
const facets=m=>m.faces.map(({material,indices})=>({color:material,points:indices.map(i=>m.vertices[i])}));
function screw(p,x,y,z,r){
  p.disk(night,x,y,z,r,8);
  p.disk(gold,x,y,z+4,r*.73,6);
  p.brace(wood,x-r*.38,y-r*.29,x+r*.38,y+r*.29,r*.24,z+7);
}
function arrow(p,x,y,d,sign){
  p.rect(night,x,y,d,132,119);
  p.rect(sign>0?brass:cobalt,x,y,d+4,117,103);
  p.brace(cream,x,y-34*sign,x,y+32*sign,15,d+8);
  line(p,cream,[[x-35,y],[x,y+34*sign],[x+35,y]],15,d+9);
}

function bench(m,p){
  // Support the mechanism on copper returns at the old mullions. Leave
  // the existing painted stay visible between the three instruments.
  for(const s of [-1,1]){
    const x=s*1640;
    part(m,ink,x,1560,177,94,1690,306);
    part(m,teal,x,1560,335,72,1620,20);
    part(m,gold,x,1560,348,18,1618,10);
    for(const h of [1003,1253,2222]){
      part(m,bronze,x,h,343,134,97,51);
      screw(p,x,h,371,32);
    }
    part(m,night,1141*s,1760,143,953,1156,216);
    p.rect(teal,s*1141,1760,257,898,1098);
    p.rect(ink,s*1141,1760,262,855,1055);
    for(let j=-2;j<=2;j++)p.rect(night,s*1141+149*j,1750,269,9,986);
    for(const j of [-1,1]){
      rod(m,ink,[s*458,1750+171*j,160],[s*723,1750+360*j,231],124);
      rod(m,brass,[s*458,1750+171*j,259],[s*723,1750+360*j,329],67);
      screw(p,s*544,1750+236*j,390,38);
    }
    // Narrow copper feed, with flattened ferrules at either bend.
    const a=1380*s;
    rod(m,bronze,[a,2210,236],[a,2425,236],86);
    rod(m,brass,[a,2425,236],[s*298,2425,236],84);
    p.rect(sun,s*837,2444,281,1090,13);
    for(const u of [a,s*1110,s*498]){
      part(m,bronze,u,2425,236,87,115,117);
      p.rect(gold,u-17,2425,299,15,109);
    }
    // Collecting trays and a painted leaf tag under each row of fronds.
    part(m,night,s*875,779,336,1450,229,602);
    p.rect(wood,s*875,776,641,1388,171);
    p.rect(brass,s*875,856,645,1409,34);
    p.rect(gold,s*875,866,649,1390,8);
    for(const k of [-1,1]){
      p.rect(brass,s*875+k*542,774,659,52,208);
      screw(p,s*875+k*542,757,665,20);
    }
    const u=875*s;
    p.rect(ink,u,761,661,234,126);
    p.brace(cream,u,721,u,776,8,668);
    for(const k of [-1,1])p.patch(k>0?lime:mint,[[u,743,671],[u+27*k,786,673],[u+88*k,799,672],[u+65*k,764,672]]);
  }
  part(m,night,0,706,186,277,201,264);
  p.rect(gold,0,714,338,136,25);
  for(const s of [-1,1])p.rect(brass,0,714+s*49,340,85,14);
}

function piston(m,p,stroke,level){
  const x=-1120,y=1430,h=527-238*stroke;
  // Dark folded leather alternates with the lit faces of the accordion.
  // Each fold moves with the upper jaw, including its brass edge tape.
  for(let i=0;i<6;i++){
    const a=y+h*i/6,b=y+h*(i+.5)/6,c=y+h*(i+1)/6;
    for(const s of [-1,1]){
      p.patch(i%2?ox:wood,[[x,a,425],[x+243*s,a,357],[x+294*s,b,412],[x,b,472]]);
      p.patch(i%2?brick:wine,[[x,b,472],[x+294*s,b,412],[x+243*s,c,357],[x,c,425]]);
      p.brace(brass,x,b,x+s*289,b,10,474);
    }
  }
  for(const a of [y,y+h]){
    part(m,wood,x,a,397,659,65,245);
    p.rect(gold,x,a,523,645,33);
    for(const s of [-1,1])screw(p,x+s*273,a,531,18);
  }
  const high=y+h;
  part(m,bronze,x,high+69,392,82,102,99);
  // Long pump handle and a red linen wrap at the free end.
  const l=-1510,v=2014,u=-747,b=2264-stroke*470;
  rod(m,brass,[l,v,528],[u,b,528],58);
  p.brace(sun,l,v,u,b,14,572);
  const mid=(v+b)*.5;
  rod(m,slate,[x,high+48,421],[x,mid,545],38);
  screw(p,x,mid,575,42);
  screw(p,l,v,577,63);
  const wrap=t=>[u-t*763,b+t*(v-b),556];
  rod(m,wine,wrap(-.02),wrap(.22),104);
  for(const t of [.01,.068,.126,.184])rod(m,cream,wrap(t),wrap(t+.018),111);
  const pressure=level/5;
  for(const s of [-1,1]){
    p.rect(night,x+s*344,1704,321,56,564);
    p.rect(brass,x+s*344,1704,326,31,554);
    p.rect(cobalt,x+s*344,1704,332,16,522);
    if(pressure>0)p.rect(ice,x+s*344,1443+261*pressure,338,16,522*pressure);
  }
  arrow(p,x,1324,532,1);
}

function indicator(p,level,warning,open,leak){
  const x=1120,y=1755;
  p.disk(night,x,y,302,472,36);
  p.band(bronze,x,y,451,433,311,359,36);
  p.disk(gold,x,y,363,433,36);
  p.disk(night,x,y,372,411,36);
  p.disk(cobalt,x,y,380,391,36);
  p.disk(ink,x,y,390,346,36);
  const aim=v=>(v-2.5)*.85;
  const pointAt=(n,r)=>[x+Math.sin(aim(n))*r,y+Math.cos(aim(n))*r];
  // Six detents including zero. The only gold interval belongs to the
  // three-spoke setting. A separate pointer shows actual line pressure.
  for(let j=0;j<30;j++){
    const a=j/6,b=a+.15;
    p.brace(a>=2.52&&b<=3.51?gold:a>3.5?red:blue,...pointAt(a,369),...pointAt(b,369),37,406);
  }
  for(let n=0;n<6;n++){
    const [a,b]=pointAt(n,273);
    p.brace(n===3?cream:ice,...pointAt(n,307),...pointAt(n,391),24,414);
    if(n===3){
      p.disk(gold,a,b,420,65,12);
      for(let j=-1;j<=1;j++)p.rect(night,a+j*27,b,426,15,63);
    }else{
      p.disk(n===0?slate:n>=4?red:blue,a,b,425,27,10);
      if(!n)p.disk(ink,a,b,427,15,8);
    }
  }
  const pointer=level+.105*warning;
  p.brace(night,...pointAt(pointer,-99),...pointAt(pointer,165),44,435);
  p.brace(cream,...pointAt(pointer,-90),...pointAt(pointer,150),20,439);
  p.patch(cream,[[...pointAt(pointer-.235,148),441],[...pointAt(pointer,217),441],
    [...pointAt(pointer+.235,148),441]]);
  screw(p,x,y,450,69);
  // Five backlit chambers allow the same reading without colour.
  for(let j=0;j<5;j++){
    const v=x+(j-2)*68;
    p.rect(night,v,y-181,418,60,88);
    p.rect(j+.5<level?(level>3.5?red:ice):slate,v,y-181,420,43,69);
  }
  p.rect(gold,x,y-246,421,187,17);
  const v=y-422;
  p.disk(night,x,v,475,130,18);
  p.disk(brass,x,v,485,114,18);
  p.disk(ink,x,v,490,91,18);
  for(const side of [-1,1])p.brace(blue,x,v,x+side*144*Math.cos(leak*1.34),v+side*144*Math.sin(leak*1.34),43,504);
  arrow(p,x,v,511,-1);
  if(open>.95){
    p.disk(mint,x,y,522,90,16);
    line(p,night,[[x-49,y+5],[x-13,y-30],[x+49,y+37]],22,528);
  }
}

function vent(m,p,level,warning,open,failed){
  const y=1731;
  // Louver blades turn out of the way, visible through the wheel.
  p.disk(night,0,y,290,503,36);
  p.disk(open>.6?teal:ink,0,y,296,377,32);
  for(let i=-3;i<=3;i++){
    const h=y+93*i,w=2*Math.sqrt(360*360-(Math.abs(i)*93+36)**2);
    p.rect(open>.6?mint:slate,0,h,315,w,68-open*50);
    p.rect(open>.6?moss:teal,0,h+21-open*19,321,w,12);
  }
  // The three spokes run from the rotating hub into a rounded brass rim.
  for(let j=0;j<3;j++){
    const a=(level-3)*tau/3+.09*warning+tau*open/6+tau*j/3;
    const u=Math.sin(a),v=Math.cos(a);
    rod(m,bronze,[0,y,466],[u*401,y+v*401,416],96);
    p.brace(gold,u*128,y+v*128,u*410,y+v*410,45,509);
    p.brace(sun,u*150,y+v*150,u*370,y+v*370,12,516);
  }
  for(const [c,r,a,d,z] of [[bronze,484,458,352,461],[gold,458,407,461,508],
                              [sun,407,388,508,506],[brass,388,361,506,428]])
    p.band(c,0,y,r,a,d,z,32);
  p.disk(wood,0,y,520,178,24);p.disk(gold,0,y,530,154,18);
  p.disk(open>.65?mint:failed?red:teal,0,y,544,132,18);
  if(open>.65){
    line(p,night,[[-76,y+1],[-21,y-57],[83,y+62]],34,557);
  }else{
    p.band(cream,0,y+29,66,44,550,554,20);
    p.rect(cream,0,y-26,557,139,102);
    p.disk(night,0,y-14,561,20);
    p.rect(night,0,y-36,563,16,36);
  }

  // The optical seal and the two independent jaws are attached to the
  // crossbar. An unlocked clamp retracts and uncovers the rim.
  const lockY=2355+open*97;
  for(const k of [-1,1]){
    const x=k*(227+178*open+warning*11);
    part(m,slate,x,lockY-71,475,127,340,214);
    part(m,night,x,lockY-181,593,151,151,100);
    p.rect(open>.7?mint:red,x,lockY-181,649,128,63);
    for(const s of [-1,1])
      p.brace(night,x+s*31-14,lockY-208,x+s*31+14,lockY-154,18,656);
    screw(p,x,lockY-43,590,36);
  }
  part(m,night,0,lockY,442,1030,167,196);
  p.rect(slate,0,lockY,545,991,124);
  p.rect(night,0,lockY,549,742,72);
  for(const s of [-1,1])screw(p,441*s,lockY,553,40);
  p.disk(night,0,lockY,560,119,12);
  p.disk(open>.65?mint:failed?gold:red,0,lockY,564,91,20);
  p.disk(night,0,lockY,570,49,16);
  p.disk(cream,17,lockY+14,574,19,12);
}

// A fern's pinnae grow in descending pairs along a bent rachis. Air
// displaces each tip more than the preceding one, leaving the root fixed.
function frond(p,x,d,length,lean,curve,phase,gust,young){
  const at=t=>{
    const a=lean+curve*t+gust*.28*t*Math.sin(phase+t*2.25);
    return [x+length*t*Math.sin(a),857+length*t*Math.cos(a),d+57*t*t];
  };
  let start=at(0);
  for(let j=1;j<=7;j++){
    const t=j/7,end=at(t);
    p.brace(young?lime:jade,start[0],start[1],end[0],end[1],19-j*1.8,end[2]+4);
    const theta=Math.atan2(end[0]-start[0],end[1]-start[1]);
    for(const side of [-1,1]){
      const angle=theta+side*(1.21-.43*t);
      const radius=(.37-.25*t)*length;
      const leaf=(u,v,h)=>[end[0]+radius*(u*Math.sin(angle)+v*Math.cos(angle)),
        end[1]+radius*(u*Math.cos(angle)-v*Math.sin(angle)),end[2]+h];
      const apex=leaf(1,-side*.105,18),mid=leaf(.48,0,30);
      p.patch(young?lime:jade,[end,leaf(.49,-.2,5),apex,mid]);
      p.patch(young?jade:moss,[end,mid,apex,leaf(.42,.19,4)]);
    }
    start=end;
  }
  const [a,b,h]=start;
  p.patch(young?tip:lime,[[a-16,b,h],[a+33*Math.sin(lean+curve),b+50,h+18],[a+16,b,h]]);
}

function ferns(p,t,air,grow){
  const gust=air*(1-smooth((t-3.36)/1.04)*.69);
  for(const s of [-1,1]){
    const phase=t*5.43+s*1.21;
    frond(p,1452*s,492,353+grow*92,-s*.39,s*.84,phase,gust,false);
    frond(p,975*s,527,319+grow*78,s*.58,s*.37,phase+3,gust,true);
    frond(p,646*s,590,467+grow*151,s*.62,-s*.73,phase+1,gust,false);
    frond(p,449*s,645,351+grow*119,-s*.25,-s*.65,phase-.6,gust,true);
    if(!air)continue;
    for(let j=0;j<6;j++){
      const f=(t*1.3+j*.167)%1;
      const a=156+321*f,b=1524-45*j-104*f;
      p.brace(j%3?ice:mint,s*a,b,s*(a+90),b-55+j*6,10*air,576+j);
    }
  }
}

function flutter(p,t){
  // A painted lady leaves the shade when the crown starts to breathe.
  const f=smooth((t-1.8)/2.45);
  if(!f)return;
  const x=-518+919*f-216*Math.sin(f*tau),y=1088+186*f+169*Math.sin(f*Math.PI);
  const flap=1-Math.abs(Math.sin(11*(4.4-t)))*.68;
  const r=148*smooth(f*4);
  for(const s of [-1,1]){
    const wing=(u,v,h)=>[x+u*s*r*flap,y+v*r,879+r*h+.13*r*u*(1-flap)];
    p.patch(night,[wing(0,.08,0),wing(.97,.78,0),wing(.81,-.02,0),wing(.18,-.27,0)]);
    p.patch(gold,[wing(.09,.06,.05),wing(.82,.6,.05),wing(.53,-.08,.05)]);
    p.patch(brick,[wing(.08,.02,.06),wing(.76,-.16,.06),wing(.49,-.66,.06),wing(.1,-.47,.06)]);
    p.disk(cream,...wing(.51,-.33,.16),.084*r,7);
  }
  p.brace(night,x,y-.46*r,x,y+.35*r,.15*r,931);
}

const cache=new WeakMap();
let platform;
function machinery({player,canvas}){
  const state=player.bellows;
  const {stage,from,level,elapsed=0,still}=state;
  const end=times[stage]??0;
  const ms=still||elapsed>=end?end:Math.floor(Math.max(0,elapsed)/40)*40;
  const previous=cache.get(canvas);
  if(previous&&previous.stage===stage&&previous.from===from&&previous.level===level&&previous.ms===ms)
    return previous.faces;
  if(!platform){
    const frame=mesh("bellows-bench");
    bench(frame,panel(frame,point,-1));
    platform=facets(frame);
  }
  const m=mesh("fernspring"),p=panel(m,point,-1);
  const t=ms/1000,win=stage==="bloom";
  const open=win?smooth((t-.13)/.97):0,air=win?smooth((t-.78)/.69):0;
  const failed=stage==="under"||stage==="over";
  const shake=failed?Math.sin(t*32)*(1-smooth(t/.82)):0;
  const press=bellowsPressure({...state,elapsed:ms});
  const motion=end&&ms<end?Math.sin(Math.PI*ms/end)**2*(from===level ? .41 : 1):0;
  piston(m,p,stage==="pump"?motion:0,press);
  indicator(p,press,shake,open,stage==="bleed"?motion:0);
  vent(m,p,press,shake,open,failed);
  ferns(p,t,air,win?smooth((t-.8)/2.9):0);
  if(win)flutter(p,t);
  if(failed){
    const sign=stage==="under"?1:-1;
    const x=sign>0?-1120:1120,y=1330;
    p.disk(red,x,y,597,107,16);
    arrow(p,x,y,603,sign);
  }
  const faces=platform.concat(facets(m));
  cache.set(canvas,{stage,from,level,ms,faces});
  return faces;
}

export function withBellows(scene){
  return {...scene,bellowsSites,bellowsPressure,viewFaces(camera,eye,context){
    const prior=scene.viewFaces?.(camera,eye,context);
    if(context.active||!context.player?.bellows)return prior;
    const air=machinery(context);
    return prior?.length?prior.concat(air):air;
  }};
}

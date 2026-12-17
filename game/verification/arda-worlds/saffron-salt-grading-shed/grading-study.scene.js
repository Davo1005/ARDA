// Isolated grading exhibit. Intercept Saffron's scene URL while leaving the base world available.
import {worldScene as tideworks} from "/assets/worlds/saffron-tideworks/scene.js?grading-base";
import {box,face,instance,mesh,strut} from "/assets/depot/geometry.js";
import study from "./route-study.json" with {type:"json"};

const colors={timber:"#7e674e",edge:"#ba9b69",iron:"#334d51",weathered:"#63807a",
  brass:"#c39352",rack:"#45615e",bed:"#385754",lip:"#a58457",paper:"#f0deb2",
  wideWire:"#b2aa86",fineWire:"#a5ac9b",coarse:"#f6edcf",medium:"#eee9d3",fine:"#eae6cc",
  facet:"#c9ccaf",cool:"#a7b9ac",shadow:"#263f3f",cleavage:"#fbf2d8",hopper:"#899b8b"};
const material=k=>"grade-"+k;
const materials=Object.fromEntries(Object.entries(colors).map(([k,color])=>[material(k),{color}]));
const glyphs={A:["010","101","111","101","101"],C:["011","100","100","100","011"],
 D:["110","101","101","101","110"],E:["111","100","110","100","111"],F:["111","100","110","100","100"],
 I:["1","1","1","1","1"],M:["10001","11011","10101","10001","10001"],N:["1001","1101","1011","1001","1001"],
 O:["010","101","101","101","010"],R:["110","101","110","101","101"],S:["011","100","010","001","110"],U:["101","101","101","101","010"]};

function lettering(m,word,center,y,z,cell){
  const size=[...word].reduce((n,ch)=>n+glyphs[ch][0].length+1,0)-1;
  let x=center-size*cell/2;
  for(const ch of word){
    const glyph=glyphs[ch];
    for(const [r,row] of glyph.entries())for(const run of row.matchAll(/1+/g)){
      const l=x+run.index*cell,h=l+run[0].length*cell,t=y+(2.5-r)*cell;
      face(m,material("paper"),[[l,t,z],[h,t,z],[h,t-cell,z],[l,t-cell,z]]);
    }
    x+=(glyph[0].length+1)*cell;
  }
}

function inclined(x,y,z,sin){
  const cos=Math.sqrt(1-sin*sin);
  return (u,v,height)=>[x+u,y+v*sin+height*cos,z+v*cos-height*sin];
}
function rectangle(m,color,at,x,y,w,h,depth){
  face(m,material(color),[at(x-w/2,y-h/2,depth),at(x+w/2,y-h/2,depth),
    at(x+w/2,y+h/2,depth),at(x-w/2,y+h/2,depth)]);
}
function slat(m,color,at,x,y,w,h,bottom,top){
  const p=[[-w/2,-h/2],[w/2,-h/2],[w/2,h/2],[-w/2,h/2]].map(([a,b])=>[a+x,b+y]);
  rectangle(m,color,at,x,y,w,h,top);
  for(let i=0;i<4;i++)face(m,material(color),[at(...p[i],top),at(...p[(i+1)%4],top),
    at(...p[(i+1)%4],bottom),at(...p[i],bottom)]);
}
function noise(n,seed){
  const value=Math.sin(n*192.713+seed*13.457)*43758.5453;
  return value-Math.floor(value);
}

function crystal(m,finish,at,x,v,width,angle,h,step){
  const c=Math.cos(angle),s=Math.sin(angle);
  const p=(u,w,d)=>at(x+c*u-s*w,v+s*u+c*w,d);
  const lateral=width*.5,top=width*.72,tilt=.17*Math.sin(angle*8.7),bottom=h;
  const square=angle>.18?[[-lateral,-lateral],[lateral,-lateral],[lateral,.21*lateral],[.32*lateral,lateral],[-lateral,lateral]]:
    [[-lateral,-lateral],[lateral,-lateral],[lateral,lateral],[-lateral,lateral]];
  const upper=(u,v)=>p(u,v,bottom+top+tilt*v);
  // Broken corners leave the square edge available for measurement. A slight lean catches the light.
  face(m,material(finish),square.map(([a,b])=>upper(a,b)));
  for(let i=0;i<square.length;i++){
    const a=square[i],b=square[(i+1)%square.length];
    face(m,material(i%2?"cool":"facet"),[upper(...a),upper(...b),p(...b,bottom),p(...a,bottom)]);
  }
  if(step){
    const raised=(a,b)=>p(a*width,b*width,bottom+top+tilt*b*width+.001);
    face(m,material("cleavage"),[raised(-.38,-.39),raised(.14,-.39),raised(.14,-.32),raised(-.38,-.32)]);
  }
}

function drawer(m,x,z,grade,word,nx,ny,lo,hi,seed){
  const at=inclined(x,1.285,z,.55),w=.78,h=.48;
  slat(m,"bed",at,0,0,w,h,-.046,0);
  for(const sign of [-1,1]){
    slat(m,"edge",at,sign*(w/2+.015),0,.030,h+.063,-.044,.060);
    slat(m,"lip",at,0,sign*(h/2+.014),w,.028,-.044,.055);
  }
  // Separate cubic grains settle on a shallow oval; loose grains feather the edges.
  const length=nx*ny,golden=Math.PI*(3-Math.sqrt(5));
  for(let i=0;i<length;i++){
    const phase=i*golden+(noise(i,seed+1)-.5)*.11;
    const r=Math.sqrt((i+.5)/length),wave=1+.072*Math.sin(3*phase+.4)+.042*Math.cos(5*phase);
    const sx=grade==="fine"?.255:.288,sv=grade==="fine"?.124:.151;
    const u=sx*r*wave*Math.cos(phase)+(noise(i,seed+2)-.5)*sx/nx;
    const v=-.046+sv*r*wave*Math.sin(phase)+(noise(i,seed+3)-.5)*sv/ny;
    const size=lo+(hi-lo)*noise(i,seed+5);
    crystal(m,grade,at,u,v,size,(noise(i,seed+6)-.5)*1.55,0,grade==="coarse"&&i%3===0);
  }
  for(const side of [-1,1])strut(m,material("iron"),[x+side*.29,1.057,z-.303],[x+side*.29,1.153,z-.187],.025);
  const labelZ=z-.319;
  box(m,material("iron"),x,1.062,labelZ,.655,.156,.035);
  lettering(m,word,x,1.062,labelZ-.021,word==="MEDIUM"?.017:.018);
  for(const sign of [-1,1])
    strut(m,material("timber"),[x+sign*.31,.885,z+.20],[x+sign*.31,1.376,z+.171],.046);
}

function screen(m,x,centerY,z,cols,rows,opening,wire,coarse){
  const at=inclined(x,centerY,z,.56),pitch=opening+wire;
  const w=cols*pitch+wire,h=rows*pitch+wire,finish=coarse?"wideWire":"fineWire";
  for(let i=0;i<=cols;i++)rectangle(m,finish,at,-w/2+wire/2+i*pitch,0,wire,h,.004);
  for(let j=0;j<=rows;j++)rectangle(m,finish,at,0,-h/2+wire/2+j*pitch,w,wire,.006);
  for(const sign of [-1,1]){
    slat(m,coarse?"brass":"weathered",at,sign*(w/2+.026),0,.052,h+.093,-.028,.026);
    slat(m,"iron",at,0,sign*(h/2+.023),w,.046,-.042,.026);
  }
  return {front:at(0,-h/2,0),back:at(0,h/2,0),width:w};
}
function twoDeckSieve(m,x,z){
  const top=screen(m,x,1.564,z,14,9,.043,.006,true);
  const lower=screen(m,x,1.154,z,37,24,.015,.0035,false);
  for(const side of [-1,1]){
    const sx=x+side*.476;
    for(const sign of [-1,1]){
      const sz=z+sign*.282;
      box(m,material("iron"),sx,.783,sz,.057,1.51,.067);
      box(m,material("brass"),sx,.066,sz,.111,.063,.110);
      for(const deck of [lower,top]){
        const pt=sign>0?deck.back:deck.front;
        strut(m,material("weathered"),[sx,pt[1]-.087,sz],[x+side*(deck.width/2+.037),pt[1],pt[2]],.025);
      }
    }
    strut(m,material("weathered"),[sx,.46,z-.282],[sx,1.37,z+.282],.028);
  }
  // The hopper discharges above the coarse screen. The bottom pan catches grains passing both decks.
  const upper=[[-.278,z+.077],[.278,z+.077],[.278,z+.392],[-.278,z+.392]];
  const throat=[[-.125,z+.135],[.125,z+.135],[.125,z+.23],[-.125,z+.23]];
  for(let i=0;i<4;i++){
    const a=upper[i],b=upper[(i+1)%4],c=throat[(i+1)%4],d=throat[i];
    face(m,material("hopper"),[[x+a[0],1.953,a[1]],[x+b[0],1.953,b[1]],
      [x+c[0],1.73,c[1]],[x+d[0],1.73,d[1]]]);
    strut(m,material("brass"),[x+a[0],1.953,a[1]],[x+b[0],1.953,b[1]],.019);
  }
  for(const side of [-1,1])strut(m,material("weathered"),[x+side*.476,1.43,z+.282],
    [x+side*.278,1.94,z+.355],.029);
  const pan=inclined(x,.80,z,.19);slat(m,"hopper",pan,0,0,.75,.47,-.027,0);
  for(const side of [-1,1])slat(m,"iron",pan,side*.365,0,.020,.47,-.026,.034);
  strut(m,material("iron"),[x-.477,1.264,z],[x-.59,1.264,z],.038);
  strut(m,material("brass"),[x-.579,1.264,z],[x-.579,1.165,z-.063],.026);
  strut(m,material("timber"),[x-.579,1.165,z-.063],[x-.675,1.165,z-.063],.041);
}

export function buildGradingLine(bench){
  const m=mesh("saffron-salt-grading-study"),x=bench.x,z=bench.z;
  const part=(color,u,y,v,w,h,d)=>box(m,material(color),x+u,y,z+v,w,h,d);
  // A common rear panel leaves the real openings of both sieve baskets readable against oxidised iron.
  part("timber",0,1.318,.556,bench.w-.10,1.72,.097);
  part("rack",0,1.319,.500,bench.w-.18,1.62,.021);
  for(const sign of [-1,1])part("edge",0,1.318+sign*.834,.484,bench.w-.11,.045,.041);
  const tableCentre=.986,w=3.44;
  for(const u of [-.57,2.55])for(const v of [-.485,.414]){
    part("timber",u,.422,v,.116,.78,.105);part("iron",u,.060,v,.145,.072,.134);
  }
  part("timber",tableCentre,.741,-.446,w-.20,.17,.094);
  for(let j=0;j<4;j++)part(j%2?"edge":"timber",tableCentre,.842,-.42+j*.252,w,.083,.25);
  twoDeckSieve(m,x-1.54,z-.123);
  drawer(m,x+.04,z-.163,"coarse","COARSE",7,4,.052,.071,13);
  drawer(m,x+1.08,z-.163,"medium","MEDIUM",14,7,.020,.029,22);
  drawer(m,x+2.11,z-.163,"fine","FINE",26,13,.006,.010,38);
  return m;
}
const bench=study.addedBlocks.find(b=>b.id==="salt-grading-line");
const exhibit=buildGradingLine(bench);
const decorate=scene=>({...scene,materials:{...scene.materials,...materials},meshes:[...scene.meshes,exhibit],
  instances:[...scene.instances,instance(exhibit.id,0,0,0)]});
export const worldScene=decorate(tideworks);
if(tideworks.prepareBackground)worldScene.prepareBackground=async()=>decorate(await tideworks.prepareBackground());


import {face,instance,mesh} from "../../depot/geometry.js";

const ink="spInk",dusk="spDusk",blue="spBlue",sky="spSky",ice="spIce",snow="spSnow",
  red="spRed",rust="spRust",gold="spGold",sun="spSun",wool="spWool",pine="spPine";
const colours={
  [ink]:"#102335",[dusk]:"#1b3b50",[blue]:"#25678a",[sky]:"#52bace",
  [ice]:"#a3dedc",[snow]:"#fff4d3",[red]:"#ed4936",[rust]:"#a52c2f",
  spNight:"#010309",spCopper:"#b86d46",
  [gold]:"#ffbd36",[sun]:"#ffe277",[wool]:"#f3b172",[pine]:"#186664"
};

// The local horizontal axis always runs left to right for an observer in
// the street. The face normal points out of the host wall.
function paint(model,[x,y,z],nx,nz,spacing=.00076){
  function patch(mat,layer,points){
    const depth=spacing*layer;
    const vertices=points.map(([u,h])=>[x-nz*u+nx*depth,y+h,z+nx*u+nz*depth]);
    const [a,b,c]=points;
    if((b[0]-a[0])*(c[1]-a[1])>(b[1]-a[1])*(c[0]-a[0]))vertices.reverse();
    face(model,mat,vertices);
  }
  function rect(mat,a,b,d,w,h){
    const i=w/2,j=h/2;
    patch(mat,d,[[a-i,b-j],[a+i,b-j],[a+i,b+j],[a-i,b+j]]);
  }
  function line(mat,a,b,c,e,d,w){
    const r=w/(2*Math.hypot(c-a,e-b)),i=r*(e-b),j=r*(a-c);
    patch(mat,d,[[a+i,b+j],[c+i,e+j],[c-i,e-j],[a-i,b-j]]);
  }
  function disk(mat,a,b,d,r,n=14){
    patch(mat,d,Array.from({length:n},(_,i)=>{
      const t=i*2*Math.PI/n;
      return [a+r*Math.cos(t),b+r*Math.sin(t)];
    }));
  }
  return {patch,rect,line,disk};
}

function trim(p,w,h){
  p.rect(ink,0,0,0,w,h);
  p.rect(gold,0,0,1,w-.078,h-.078);
  p.rect(dusk,0,0,2,w-.124,h-.124);
  for(const s of [-1,1])for(const t of [-1,1]){
    p.disk(ink,s*(w*.5-.12),t*(h*.5-.12),3,.068,8);
    p.disk(snow,s*(w*.5-.12),t*(h*.5-.12),4,.029,6);
  }
}

// Six brass rods cross the hub, just like the catch on the first-aid chest.
function badge(p,x,y,r,d){
  p.disk(ink,x,y,d,r,24);
  p.disk(gold,x,y,d+1,r*.924,24);
  p.disk(dusk,x,y,d+2,r*.807,24);
  for(let i=0;i<6;i++){
    const a=Math.PI*i/6,u=.84*r*Math.cos(a),v=.84*r*Math.sin(a);
    p.line(sun,x-u,y-v,x+u,y+v,d+3,r*.069);
  }
  p.disk(ink,x,y,d+4,r*.508);
  p.disk(blue,x,y,d+5,r*.436);
  p.rect(snow,x,y,d+6,r*.608,r*.187);
  p.rect(snow,x,y,d+7,r*.187,r*.608);
}

// A winter relief on the bakery. Two mill hands in different coats carry
// the same covered litter, with their nearer hands wrapped over the poles.
function bearer(p,x,coat,shade,skin,step){
  const y=-.346;
  const shape=(mat,d,pts)=>p.patch(mat,d,pts.map(([a,b])=>[x+a,y+b]));
  for(const side of [-1,1]){
    const stride=step*side,far=side<0;
    const knee=x+.148*stride+.16,ankle=x+.506*stride;
    const mat=far?ink:dusk;
    p.line(mat,x+.098*side,-.735,knee,-1.253,far?8:11,.303);
    p.line(mat,knee,-1.19,ankle,-1.865,far?9:12,.252);
    p.line(far?blue:sky,knee+.045,-1.324,ankle+.031,-1.713,far?10:13,.049);
    p.rect(ink,ankle+.07,-1.878,14,.467,.162);
    p.rect(snow,ankle+.076,-1.967,15,.487,.039);
  }
  shape(shade,16,[[-.423,-.455],[-.314,.436],[-.138,.581],[.233,.557],[.4,-.455]]);
  shape(coat,17,[[-.317,-.31],[-.246,.368],[.23,.509],[.343,-.31]]);
  // The medics sew their wayfinding arrow into the front bearer's coat.
  // The point follows the bearers’ gaze. Stay above the pole and under the scarf.
  if(coat===sky){
    shape(ink,18,[[-.283,-.152],[-.225,.397],[.242,.437],[.321,-.152]]);
    shape("spNight",19,[[-.241,-.116],[-.202,.361],[.202,.384],[.291,-.116]]);
    shape(snow,20,[[-.209,.038],[-.209,.216],[.018,.216],[.018,.038]]);
    shape(snow,21,[[.016,-.089],[.016,.35],[.274,.125]]);
    for(let i=0;i<3;i++)p.line(gold,x-.187+i*.132,y-.135,x-.112+i*.132,y-.135,22,.019);
  }else{
    // The rear bearer has a row of brass buttons and a folded lapel.
    shape(rust,18,[[-.149,.371],[.203,.436],[.066,.128]]);
    shape(ink,19,[[.014,.413],[.208,.433],[.067,.237]]);
    p.line(rust,x+.066,y+.18,x+.084,y-.144,19,.046);
    for(let i=0;i<3;i++){
      p.disk(ink,x+.077,y+.139-i*.13,20,.051,8);
      p.disk(gold,x+.077,y+.151-i*.13,21,.032,8);
    }
  }
  shape(skin,18,[[-.134,.679],[-.118,.965],[.281,.99],[.318,.654],[.165,.538]]);
  shape(skin,19,[[.295,.87],[.415,.742],[.289,.725]]);
  p.rect(ink,x+.228,y+.836,20,.069,.037);
  shape(ink,20,[[-.221,.714],[-.236,1.047],[-.081,1.245],[.16,1.249],[.311,1.02],[-.03,.835]]);
  p.line(coat,x-.226,y+.931,x+.339,y+1.011,21,.129);
  p.line(shade,x-.192,y+.993,x+.301,y+1.066,22,.031);
  p.line(snow,x-.177,y+.961,x-.06,y+.979,23,.023);
  p.line(ink,x+.201,y+.755,x+.296,y+.77,20,.019);
  p.line(snow,x-.21,y+.55,x+.252,y+.504,22,.148);
  shape(sun,19,[[-.19,.61],[-.74,.788],[-.582,.547],[-.231,.438]]);
  p.line(shade,x-.218,y+.37,x-.366,y+.026,22,.229);
  p.line(coat,x-.354,y+.026,x-.132,y-.202,23,.196);
  p.line(snow,x-.284,y+.388,x-.34,y+.255,24,.064);
  p.disk(ink,x-.124,y-.224,31,.129,9);
  p.line(gold,x-.191,y-.177,x-.088,y-.253,32,.039);
}

// The press watches from the winter sun. The mill hands have painted
// the shutter open around its red lens as they carry their friend out.
function shutter(p){
  const x=-.6,y=1.165;
  for(let i=0;i<12;i++){
    const a=i*Math.PI/6,u=Math.cos(a),v=Math.sin(a);
    p.line(gold,x+.462*u,y+.462*v,x+.591*u,y+.591*v,6.5,.069);
  }
  p.disk(gold,x,y,7,.481,24);
  p.disk(rust,x,y,8,.431,24);
  p.patch(ink,9,[[x-.676,y],[x-.302,y+.264],[x+.302,y+.264],[x+.676,y],[x+.302,y-.264],[x-.302,y-.264]]);
  p.patch(sun,10,[[x-.539,y],[x,y+.243],[x+.539,y],[x,y-.243]]);
  p.disk(ink,x,y,11,.259,18);
  p.disk(red,x,y,12,.193,18);
  p.disk("spNight",x,y,13,.097);
  p.disk(snow,x-.063,y+.066,14,.044,9);
}

function rescue(p){
  trim(p,6.6,4.6);
  p.rect(blue,0,.39,3,6.14,3.27);
  p.disk(gold,-.6,1.03,4,.879,32);
  p.disk(sun,-.6,1.03,5,.736,28);
  for(let i=0;i<3;i++)p.rect(blue,-.6,.38+.151*i,6,1.763,.043);
  shutter(p);
  for(const [a,b,h] of [[-3.068,-1.79,1.497],[-1.98,-.33,.727],[-.632,1.07,1.455],[.946,3.064,1.832]]){
    const u=(a+b)*.5;
    p.patch(pine,7,[[a,-.58],[u,h],[b,-.58]]);
    p.patch(ice,8,[[u,h],[u+(b-u)*.245,h-(h+.58)*.245],[u-.144,h-.279]]);
  }
  for(const [x,y] of [[-2.86,1.62],[-1.74,1.71],[.72,1.626],[2.775,1.418],[2.421,.713]]){
    p.rect(snow,x,y,9,.141,.031);
    p.rect(snow,x,y,10,.03,.151);
  }
  p.rect(ice,0,-1.669,6,6.14,.86);
  p.rect(snow,0,-1.912,7,6.14,.37);
  // Moonlit drifts break up the strip of ice behind the two sets of boots.
  p.patch(blue,7,[[-3.07,-1.47],[-3.07,-1.239],[-.56,-1.239]]);
  p.patch(blue,7,[[.523,-1.239],[3.07,-1.239],[3.07,-1.553]]);
  p.patch(snow,7,[[-1.73,-1.727],[.83,-1.396],[2.94,-1.727]]);
  for(const x of [-1.56,1.721]){
    p.line(blue,x-.73,-1.555,x+.14,-1.555,8,.046);
    p.line(blue,x-.43,-1.638,x+.31,-1.638,8,.028);
  }
  bearer(p,-1.77,red,rust,wool,1);
  bearer(p,1.942,sky,blue,"spCopper",-1);
  p.rect(ink,0,-.606,26,5.09,.246);
  p.rect(sun,0,-.588,27,4.98,.073);
  p.patch(ink,25,[[-1.38,-.498],[-1.232,-.091],[-.661,.118],[.245,.042],[1.252,-.193],[1.427,-.498]]);
  p.patch(red,26,[[-1.28,-.486],[-1.102,-.128],[-.61,.053],[.287,-.027],[1.191,-.238],[1.334,-.486]]);
  // A wrapped worker lies face up with a folded scarf under the head.
  p.disk(ink,-1.036,-.019,27,.267);
  p.disk(wool,-1.025,-.013,28,.213);
  p.patch(wool,29,[[-1.055,.152],[-.96,.298],[-.901,.149]]);
  p.line(ink,-1.113,.143,-1.138,.063,30,.03);
  p.line(snow,-1.259,.112,-1.148,-.189,31,.096);
  p.line(ice,-1.246,-.151,-.807,-.166,32,.119);
  p.line(snow,-.712,-.448,-.784,-.044,28,.107);
  p.line(snow,.934,-.472,.883,-.183,27,.098);
  badge(p,0,-.25,.287,28);
}

function press(p){
  trim(p,6.3,2.56);
  // The machine's four vacant sockets align with the broken die overhead.
  p.rect(ink,0,-.58,4,5.91,.775);
  for(let i=0;i<4;i++){
    const x=(i-1.5)*1.404;
    p.rect(ice,x,-.583,5,1.22,.538);
    p.rect(blue,x,-.585,6,1.083,.402);
    p.rect(ink,x,-.544,7,1.083,.316);
    for(const s of [-1,1])p.rect(gold,x+.493*s,-.59,8,.047,.213);
  }
  p.line(ink,-1.769,.797,1.063,.398,4,.417);
  p.line(ice,-1.769,.797,1.063,.398,5,.261);
  p.line(blue,-1.55,.755,1.041,.376,6,.091);
  p.patch(ink,7,[[.241,.548],[1.467,.308],[1.509,-.136],[.179,.094]]);
  p.patch(gold,8,[[.291,.483],[1.397,.266],[1.413,-.067],[.256,.148]]);
  for(let i=0;i<5;i++)p.line(ink,.407+i*.195,.441-i*.034,.311+i*.195,.176-i*.037,9,.088);
  p.disk(red,1.04,.371,10,.189);
  p.rect(snow,1.04,.371,11,.239,.057);
  badge(p,-1.884,.567,.533,9);
  for(let i=0;i<3;i++){
    const a=.57+.27*i;
    p.line(red,2.01,.191,2.02+.808*Math.cos(a),.194+.808*Math.sin(a),5,.075);
  }
}

function way(p){
  trim(p,11.56,1.972);
  for(const i of [-1,0,1])badge(p,i*4.387,0,.861,5);
  for(const s of [-1,1]){
    for(let i=0;i<4;i++){
      const u=s*2.177+(i-1.5)*.567;
      for(const t of [-1,1])p.line(i%2?gold:snow,u-.181,0,u+.196,t*.474,4,.158);
    }
  }
}

export function withSpokeline(scene,layout){
  const m=mesh("spokeline-cues");
  m.decoration=true;
  const at=id=>layout.blocks.find(b=>b.id===id);
  const bakery=at("boulangerie"),east=at("market-east-south");
  // The large mural is visible from the workshop across the yard.
  rescue(paint(m,[bakery.x,2.78,bakery.z+bakery.d/2+.002],0,1,.00138));
  way(paint(m,[bakery.x-bakery.w/2-.002,1.889,bakery.z],-1,0));
  press(paint(m,[east.x+east.w/2+.002,2.182,east.z-.17],1,0));
  for(const s of [-1,1]){
    const wall=at(s<0?"market-south":"market-north");
    const route=paint(m,[wall.x,.397,wall.z+s*(wall.d/2+.016)],0,s);
    for(const edge of [-1,1])route.rect(dusk,0,edge*.167,1,13.318,.027);
    route.rect(gold,0,0,1,13.309,.058);
    for(let i=-4;i<=4;i++){
      const u=i*1.512;
      route.disk(s>0?"spNight":ink,u,0,2,.23);
      for(const t of [-1,1])route.line(snow,u+.093*s,0,u-.067*s,.151*t,3,.055);
    }
    if(s<0)for(let i=-2;i<=2;i++){
      const pane=paint(m,[7.05+i*2.3,3.34,-7.245],0,-1);
      pane.rect(ink,0,0,1,.781,1.644);
      for(const t of [-1,1])pane.rect(gold,0,t*.694,2,.577,.063);
      badge(pane,0,0,.358,4);
    }
  }
  const finishes=Object.fromEntries(Object.entries(colours).map(([k,color])=>[k,{color}]));
  return {...scene,materials:{...scene.materials,...finishes},meshes:[...scene.meshes,m],
    instances:[...scene.instances,instance(m.id,0,0,0)]};
}

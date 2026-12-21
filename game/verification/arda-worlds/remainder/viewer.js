"use strict";

// Coordinates in the game run along Z. Start with the left side toward the camera.
const $=id=>document.getElementById(id);
const canvas=$("view");
const gl=canvas.getContext("webgl2",{alpha:true,antialias:false,preserveDrawingBuffer:true});
const vertex=`#version 300 es
layout(location=0) in vec3 p;
layout(location=1) in vec3 normal;
layout(location=2) in vec4 finish;
uniform vec2 angle;
uniform vec2 size;
uniform vec2 offset;
out vec3 n;
out vec4 tint;
out vec3 pos;
vec3 orbit(vec3 v){
  float a=angle.x,b=angle.y;
  vec3 u=vec3(cos(a)*v.x+sin(a)*v.z,v.y,-sin(a)*v.x+cos(a)*v.z);
  return vec3(u.x,cos(b)*u.y-sin(b)*u.z,sin(b)*u.y+cos(b)*u.z);
}
void main(){
  vec3 q=orbit(p);
  gl_Position=vec4(q.xy*size,-q.z*.85,1.-.26*q.z);
  gl_Position.xy+=offset*gl_Position.w;
  n=orbit(normal);tint=finish;pos=p;
}`;
const fragment=`#version 300 es
precision highp float;
in vec3 n;
in vec4 tint;
in vec3 pos;
out vec4 color;
float hash(vec2 p){
  vec3 a=fract(p.xyx*vec3(.1031,.1030,.0973));
  a+=dot(a,a.yzx+33.33);
  return fract((a.x+a.y)*a.z);
}
void main(){
  vec3 N=normalize(n);
  if(N.z<0.)N=-N;
  vec3 albedo=tint.rgb;
  int mat=int(tint.a+.5);
  float grain=hash(floor((pos.xy+pos.z*vec2(.58,.73))*2048.))-.5;
  float rim=pow(1.-clamp(N.z,0.,1.),3.);
  float sky=clamp(.5+.5*N.y,0.,1.);
  float sun=max(0.,dot(N,normalize(vec3(-.57,.86,.52))));
  float strip=pow(max(0.,dot(N,normalize(vec3(-.19,.58,.8)))),21.);
  float edge=pow(max(0.,dot(N,normalize(vec3(.53,.77,.35)))),15.);
  float glint=.33*strip+.29*edge+.19*rim+.07*sky;
  vec3 light=mix(vec3(.42,.44,.49),vec3(.86,.9,.95),sky)+vec3(.54,.5,.44)*sun;
  if(mat==2){
    float curl=sin(28.*pos.x+12.*pos.y)+.3*sin(48.*pos.x);
    float line=pos.y*930.+pos.z*248.+curl*3.;
    albedo*=1.+.09*sin(line)+.06*sin(.47*line)+.12*grain;
    glint*=.47;
  }else if(mat==3){
    albedo=mix(vec3(.025,.055,.09),vec3(.14,.52,.59),pow(.5+.5*sin(60.*pos.y+42.*pos.x),3.));
    glint+=.15*rim;
  }else if(mat==0){
    float brush=hash(floor(pos.xy*vec2(95.,1830.)))-.5;
    albedo+=.018*brush+.008*sin(pos.y*340.+pos.x*6.);
    glint*=.68+.35*albedo.g;
  }else glint*=mat==1?.3:.48;
  color=vec4(albedo*light+vec3(.93,.97,1.)*glint+.025*grain,1.);
}`;

// Short depth probes darken seams and the inside edges of sights.
const screen=`#version 300 es
out vec2 uv;
void main(){
  uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
  gl_Position=vec4(uv*2.-1.,0.,1.);
}`;
const composite=`#version 300 es
precision highp float;
in vec2 uv;
uniform sampler2D image;
uniform highp sampler2D depths;
uniform vec2 radius;
out vec4 color;
void main(){
  color=texture(image,uv);
  if(color.a<.5)return;
  float z=texture(depths,uv).r;
  float shade=0.;
  for(int i=0;i<12;i++){
    float a=2.39996*float(i);
    vec2 v=vec2(cos(a),sin(a))*radius*(.17+.08*float(i));
    float diff=z-texture(depths,uv+v).r;
    shade+=smoothstep(.0006,.003,diff)*(1.-smoothstep(.018,.057,diff));
  }
  color.rgb*=1.-shade*.043;
}`;

function renderer(g){
  function program(v,f){
    const prog=g.createProgram();
    for(const [kind,source] of [[g.VERTEX_SHADER,v],[g.FRAGMENT_SHADER,f]]){
      const shader=g.createShader(kind);
      g.shaderSource(shader,source);
      g.compileShader(shader);
      if(!g.getShaderParameter(shader,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(shader));
      g.attachShader(prog,shader);
    }
    g.linkProgram(prog);
    if(!g.getProgramParameter(prog,g.LINK_STATUS))throw Error(g.getProgramInfoLog(prog));
    return prog;
  }
  const mesh=program(vertex,fragment),post=program(screen,composite);
  const fb=g.createFramebuffer(),rgba=g.createTexture(),depth=g.createTexture();
  const vao=g.createVertexArray(),buffer=g.createBuffer();
  const location=(p,k)=>g.getUniformLocation(p,k);
  g.bindVertexArray(vao);
  g.bindBuffer(g.ARRAY_BUFFER,buffer);
  for(const [index,num,offset] of [[0,3,0],[1,3,12],[2,4,24]]){
    g.enableVertexAttribArray(index);
    g.vertexAttribPointer(index,num,g.FLOAT,false,40,offset);
  }
  g.bindVertexArray(null);
  let count=0,extent=.5,pointsForFit=[];
  function texture(tex,format,kind,type,attachment,unit){
    g.activeTexture(g.TEXTURE0+unit);
    g.bindTexture(g.TEXTURE_2D,tex);
    g.texImage2D(g.TEXTURE_2D,0,format,canvas.width,canvas.height,0,kind,type,null);
    for(const key of [g.TEXTURE_MIN_FILTER,g.TEXTURE_MAG_FILTER])g.texParameteri(g.TEXTURE_2D,key,g.NEAREST);
    for(const key of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,key,g.CLAMP_TO_EDGE);
    g.framebufferTexture2D(g.FRAMEBUFFER,attachment,g.TEXTURE_2D,tex,0);
  }
  function draw(){
    if(!count||canvas.hidden)return;
    const width=Math.max(1,Math.min(2600,canvas.clientWidth*2));
    const height=Math.max(1,Math.round(width*canvas.clientHeight/canvas.clientWidth));
    g.bindFramebuffer(g.FRAMEBUFFER,fb);
    if(canvas.width!==width||canvas.height!==height){
      canvas.width=width;canvas.height=height;
      texture(rgba,g.RGBA8,g.RGBA,g.UNSIGNED_BYTE,g.COLOR_ATTACHMENT0,0);
      texture(depth,g.DEPTH_COMPONENT24,g.DEPTH_COMPONENT,g.UNSIGNED_INT,g.DEPTH_ATTACHMENT,1);
      if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error("Framebuffer");
    }
    // Keep the muzzle and butt visible even when a long model is turned
    // upright. Apply the user's zoom only after fitting this camera angle.
    const ca=Math.cos(yaw),sa=Math.sin(yaw),cb=Math.cos(pitch),sb=Math.sin(pitch);
    let xmax=0,ymax=0;
    for(const [x,y,z] of pointsForFit){
      const u=ca*x+sa*z,v=-sa*x+ca*z;
      const inv=1/(1-.26*(sb*y+cb*v));
      xmax=Math.max(xmax,Math.abs(u)*inv);
      ymax=Math.max(ymax,Math.abs(cb*y-sb*v)*inv);
    }
    const scale=Math.min(width*.84,height*.82/extent,.46*width/xmax,.45*height/ymax)*zoom;
    g.viewport(0,0,width,height);
    g.enable(g.DEPTH_TEST);
    g.depthFunc(g.LEQUAL);
    g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
    g.useProgram(mesh);
    g.uniform2f(location(mesh,"offset"),...offset);
    g.uniform2f(location(mesh,"angle"),yaw,pitch);
    g.uniform2f(location(mesh,"size"),scale*2/width,scale*2/height);
    g.bindVertexArray(vao);
    g.drawArrays(g.TRIANGLES,0,count);
    g.bindVertexArray(null);
    g.bindFramebuffer(g.FRAMEBUFFER,null);
    g.disable(g.DEPTH_TEST);
    g.useProgram(post);
    g.uniform1i(location(post,"image"),0);
    g.uniform1i(location(post,"depths"),1);
    g.uniform2f(location(post,"radius"),.011*scale/width,.011*scale/height);
    g.drawArrays(g.TRIANGLES,0,3);
  }
  function prepare([points,colors,faces,variants],index){
    const lo=[Infinity,Infinity,Infinity],hi=lo.map(v=>-v);
    for(const v of points)for(let i=0;i<3;i++){
      lo[i]=Math.min(lo[i],v[i]);hi[i]=Math.max(hi[i],v[i]);
    }
    const length=hi[2]-lo[2];
    extent=(hi[1]-lo[1])/length;
    const center=lo.map((x,i)=>(x+hi[i])/2);
    const vertices=points.map(([x,y,z])=>[(z-center[2])/length,(y-center[1])/length,(center[0]-x)/length]);
    pointsForFit=vertices;
    const packed=[];
    for(const fi of variants[index]){
      const [ci,...indices]=faces[fi], [rgb,kind]=colors[ci];
      const a=vertices[indices[0]];
      for(let j=2;j<indices.length;j++){
        const b=vertices[indices[j-1]],c=vertices[indices[j]];
        const [x,y,z]=b.map((v,i)=>v-a[i]),[u,v,w]=c.map((k,i)=>k-a[i]);
        const nx=y*w-z*v,ny=z*u-x*w,nz=x*v-y*u;
        const d=Math.hypot(nx,ny,nz);
        if(!d)continue;
        for(const p of [a,b,c])packed.push(...p,nx/d,ny/d,nz/d,(rgb>>16)/255,((rgb>>8)&255)/255,(rgb&255)/255,kind);
      }
    }
    count=packed.length/10;
    g.bindBuffer(g.ARRAY_BUFFER,buffer);
    g.bufferData(g.ARRAY_BUFFER,new Float32Array(packed),g.STATIC_DRAW);
    draw();
  }
  return {prepare,draw};
}

const weapons=models.weapons;
let offset=[0,0],current,serial=0,lastGeometry,drag=null,frame=null;
let yaw=-.18,pitch=.15,zoom=1,engine;
const url=slot=>"../ratchet/catalog/"+slot+".webp";
const extras={
  33:["trigger",["before","Մինչև լիցքավորումը"],["loading","Լիցքավորելիս"],["after","Լիցքավորումից հետո"],["dry","Դատարկ պահունակ"]],
  27:["scope",["reserve","Վերջին պաշարը"],["empty","Դատարկ պահունակ"],["interrupt","Կապի ընդհատում"],["returned","Վերամիացում"],["reaimed","3× նշանոց"],["reloading","Լիցքավորելիս"],["partial","Լիցքավորումից հետո"],["dry","Պաշարը սպառված է"]],
  19:["../beacon/magazine",["shot-27","Մինչև լիցքավորումը"],["loading","Լիցքավորելիս"],["load-27","Լիցքավորումից հետո"],["dry","Դատարկ պահունակ"]]
};
function evidence(){
  const slot=current.slot;
  const scene=$("scene").value;
  for(const [i,team] of ["cyan","amber"].entries()){
    const a=document.querySelectorAll("figure a")[i];
    a.href=a.firstElementChild.src=scene==="game"
      ?"equipment/"+team+"-"+slot+".jpg":extras[slot][0]+"/"+team+"-"+scene+".png";
    a.firstElementChild.alt=current.name+" · "+team;
  }
  const notes=scene==="game"?"Նկարները խաղից են։ Տեսքի ընտրությունը փոխում է միայն վերևի մոդելը։":
    slot===33?"Երևանի առանձին փորձի ժամանակ 2 փամփուշտին ավելացավ ևս 8-ը։":
    slot===27?"Նշանոցով փորձի ժամանակ վերջին 3 փամփուշտը մնացել էր պաշարում։":
    "Երևանում M4A4-ի վերջին լիցքավորումը պահունակի 3 փամփուշտին ավելացրեց ևս 6-ը։";
  $("caption").textContent=notes+" Սեղմիր նկարը՝ մեծացնելու համար։";
}
function redraw(){
  $("ratio").value=Math.round(zoom*100)+"%";
  if(!frame&&engine)frame=requestAnimationFrame(()=>{frame=null;engine.draw()});
}
function zoomBy(delta){
  zoom=Math.max(.7,Math.min(2.8,zoom+delta));
  if(zoom<=1)offset=[0,0];
  $("pan").hidden=zoom<=1;
  $("pan").setAttribute("aria-pressed","false");redraw();
}
function reset(a=-.18,b=.15){
  yaw=a;pitch=b;zoom=1;zoomBy(0);
}
function turn(a,b){
  yaw+=a;pitch=Math.min(1.54,Math.max(-1.54,pitch+b));redraw();
}
function fallback(){
  engine=null;
  canvas.hidden=true;
  $("still").hidden=false;
  const img=$("still").querySelector("img"),i=$("finish").selectedIndex;
  img.src=url(current.slot);
  img.style.transform="translate("+(-(i%3)*100/3)+"%,"+(-Math.floor(i/3)*25)+"%)";
  document.querySelector(".toolbar").hidden=true;
}
async function display(){
  const id=++serial;
  delete canvas.dataset.ready;
  const i=$("finish").selectedIndex;
  try{
    if(!engine)return fallback();
    if(!lastGeometry||lastGeometry.slot!==current.slot){
      const raw=Uint8Array.from(atob(current.payload),c=>c.charCodeAt(0));
      const input=new Blob([raw]).stream().pipeThrough(new DecompressionStream("gzip"));
      const data=await new Response(input).json();
      if(id!==serial)return;
      lastGeometry={slot:current.slot,data};
    }
    engine.prepare(lastGeometry.data,i);
    canvas.dataset.ready=current.slot+"-"+i;
  }catch(e){console.error(e);fallback()}
}
function select(slot){
  current=weapons.find(m=>m.slot===slot);
  for(const b of $("list").children)b.setAttribute("aria-pressed",Number(b.dataset.slot)===slot);
  $("title").textContent=current.name;
  $("modelId").textContent="ARDA   /   "+String(order.indexOf(slot)+1).padStart(2,"0")+" / 17";
  $("finish").replaceChildren(...current.labels.map((v,i)=>new Option(v,i)));
  $("scene").replaceChildren(new Option("Խաղի կադրեր","game"),
    ...(extras[slot]||[]).slice(1).map(([id,text])=>new Option(text,id)));
  if(extras[slot])$("scene").value=slot===27?"reaimed":"loading";
  const [left,reserve]=transfers[slot];
  $("before").textContent=left+" + "+reserve;
  $("after").textContent=(left+reserve)+" + 0";
  $("count").textContent=transfers[slot][3]*3;
  if(location.hash!=='#'+slot)location.replace('#'+slot);
  reset();display();evidence();
}
const order=[33,19,27,22,29,30,24,26,28,32,34,21,18,20,23,25,31];
for(const slot of order){
  const m=weapons.find(w=>w.slot===slot);
  const b=document.createElement("button");
  b.dataset.slot=slot;
  const item=document.createElement("div");
  item.className="preview";
  const img=new Image();img.src=url(slot);img.alt="";
  item.append(img);b.append(item,m.name);
  b.onclick=()=>{
    select(slot);
    if($("studio").getBoundingClientRect().top<0)$("studio").scrollIntoView({block:"start"});
  };
  $("list").append(b);
}
$("scene").onchange=evidence;
$("finish").onchange=display;
$("minus").onclick=()=>zoomBy(-.15);
$("plus").onclick=()=>zoomBy(.15);
$("side").onclick=()=>reset(0,0);
$("flip").onclick=()=>turn(Math.PI,0);
$("reset").onclick=()=>reset();
$("pan").onclick=()=>{$("pan").setAttribute("aria-pressed",$("pan").getAttribute("aria-pressed")!=="true")};
canvas.onpointerdown=e=>{
  if(drag||e.button!==0)return;
  drag={x:e.clientX,y:e.clientY,id:e.pointerId};
  canvas.setPointerCapture(e.pointerId);
};
canvas.onpointermove=e=>{
  if(!drag||drag.id!==e.pointerId)return;
  const dx=(e.clientX-drag.x)/canvas.clientWidth,dy=(drag.y-e.clientY)/canvas.clientHeight;
  if(zoom>1&&(e.shiftKey||$("pan").getAttribute("aria-pressed")==="true")){
    offset=[dx,dy].map((v,i)=>Math.max(-.94,Math.min(.94,offset[i]+v*2)));redraw();
  }else turn(dx*5,dy*3);
  drag.x=e.clientX;drag.y=e.clientY;
};
canvas.onlostpointercapture=()=>drag=null;
canvas.onkeydown=e=>{
  const directions={ArrowLeft:[-.14,0],ArrowRight:[.14,0],ArrowUp:[0,.14],ArrowDown:[0,-.14]};
  if(Object.hasOwn(directions,e.key)){e.preventDefault();turn(...directions[e.key])}
  else if(e.key==="Home"){e.preventDefault();reset()}
};
canvas.ondblclick=()=>reset();
canvas.addEventListener("webglcontextlost",fallback);
new ResizeObserver(redraw).observe(canvas);
if(gl&&typeof DecompressionStream!=="undefined"){
  try{engine=renderer(gl)}catch(e){console.error(e)}
}
const start=Number(location.hash.slice(1));
select(weapons.some(m=>m.slot===start)?start:33);
const active=$("list").querySelector('[aria-pressed=true]');
if(start&&active.offsetLeft>$("list").clientWidth)$("list").scrollLeft=active.offsetLeft-$("list").offsetLeft;

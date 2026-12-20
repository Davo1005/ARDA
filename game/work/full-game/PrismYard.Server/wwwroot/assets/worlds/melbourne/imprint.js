// A courier's portable proof press on the east end of the broadcast case.
// Local u runs right (+Z), v up, h toward the courier. One division is 6 mm.
const world=(u,v,h)=>[1.23+.006*h,1.33+.006*v,12.25+.006*u];
const wells=[-86,0,86];
export const imprintSites={
  choose:wells.flatMap((x,i)=>[-14,0,14].map(dx=>[...world(x+dx,-54,15),i])),
  ready:[-9,0,9].map(dx=>[...world(113+dx,38,30),0])
};
const black=[8,19,32],navy=[20,36,62],iron=[48,66,77],steel=[122,158,156],
  pine=[13,68,74],teal=[9,122,120],mint=[113,240,203],sky=[36,153,177],
  wood=[75,40,33],copper=[165,82,43],brass=[208,134,63],orange=[255,133,65],
  gold=[255,207,87],flax=[250,221,158],paper=[255,241,207],ivory=[255,252,236],
  red=[248,71,40],rust=[159,48,38];
const tau=Math.PI*2;
const ease=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)};

// A clipping plane under the rolling nip lets the print emerge on the
// return stroke without recolouring the paper ahead of the cylinder.
function pen(faces,project=world,limit=Infinity,rightOf=false){
  function polygon(color,h,points){
    if(limit!==Infinity){
      const cut=[];
      let a=points[points.length-1];
      for(const b of points){
        if((a[0]<limit)!==(b[0]<limit)){
          const f=(limit-a[0])/(b[0]-a[0]);
          cut.push([limit,a[1]+(b[1]-a[1])*f]);
        }
        if((b[0]<limit)!==rightOf)cut.push(b);
        a=b;
      }
      if(cut.length<3)return;
      points=cut;
    }
    faces.push({color,points:points.map(([x,y])=>project(x,y,h))});
  }
  function rect(c,h,x,y,w,b){
    const l=x-w*.5,r=x+w*.5,t=y+b*.5,d=y-b*.5;
    polygon(c,h,[[l,d],[r,d],[r,t],[l,t]]);
  }
  function line(c,h,x,y,X,Y,w){
    const a=.5*w/Math.hypot(X-x,Y-y),u=(Y-y)*a,v=(x-X)*a;
    polygon(c,h,[[x+u,y+v],[X+u,Y+v],[X-u,Y-v],[x-u,y-v]]);
  }
  function oval(c,h,x,y,w,b=w,n=16,a=0){
    const s=Math.sin(a),k=Math.cos(a);
    polygon(c,h,Array.from({length:n},(_,i)=>{
      const dx=Math.cos(i*tau/n)*w,dy=Math.sin(i*tau/n)*b;
      return [x+dx*k-dy*s,y+dy*k+dx*s];
    }));
  }
  function star(c,h,x,y,r){
    oval(c,h,x,y,r*.30,r,4);
    oval(c,h+.05,x,y,r*.81,r*.24,4);
  }
  return {polygon,rect,oval,line,star};
}

// Bevelled castings with a raised face, visible edges and real corner depth.
function casting(f,x,y,w,b,h,depth,front,edge,lip){
  const X=w/2,Y=b/2;
  const ring=(s,z)=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([i,j])=>world(x+i*(X-s),y+j*(Y-s),z));
  const back=ring(0,h-depth),top=ring(Math.min(.8,w*.13,b*.13),h);
  for(let j=0;j<4;j++){
    const next=(j+1)%4;
    f.push({color:j===2?lip:edge,points:[back[j],back[next],top[next],top[j]]});
  }
  f.push({color:front,points:top});
}

function bed(f,p){
  const {rect,line,oval}=p;
  casting(f,0,1,307,181,0,14,wood,black,brass);
  casting(f,0,1,300,175,2,2,iron,copper,flax);
  rect(black,2.2,0,1,289,167);
  casting(f,0,-56,288,48,7,5,wood,black,brass);
  for(const x of [-138,138]){
    for(const y of [-74,-36,81]){
      oval(black,8,x,y,3.6,3.6,8);
      oval(brass,8.2,x,y,2.9,2.9,6);
      line(wood,8.4,x-1.7,y-1,x+1.7,y+1,.9);
    }
    for(let k=0;k<5;k++)oval(copper,7.5,x,-64+4*k,3,1,4);
  }
  for(const y of [-28,79]){
    casting(f,-17,y,243,8,7,5,copper,wood,flax);
    for(let i=-22;i<=22;i++)rect(i%4?wood:flax,7.3,-17+i*5,y,1.1,i%4?2.9:5);
    rect(steel,7.5,-17,y+3,234,1);
  }
  for(const x of [-132,98]){
    casting(f,x,25,9,99,8,5,pine,black,steel);
    rect(teal,8.4,x,26,2,90);
  }
  for(const s of [-1,1]){
    for(let i=0;i<6;i++)line(copper,4,112+i*4,24+s*41,115+i*4,24+s*34,1.5);
  }
}

function symbol(p,i,x,y,h,r,c){
  const {oval,line,polygon}=p;
  if(i===0){
    polygon(c,h,[[x-r,y-r],[x-r*.8,y+r*.28],[x+r,y+r],[x+r*.55,y-r*.47]]);
    line(mint,h+.14,x-r,y-r,x+r*.51,y+r*.48,r*.18);
  }else if(i===1){
    polygon(c,h,[[x-r*1.4,y],[x,y+r*.95],[x+r*1.4,y],[x,y-r*.95]]);
    oval(paper,h+.14,x,y,r*.59);
    oval(c,h+.27,x,y,r*.37);
  }else{
    for(let k=0;k<10;k++){
      const a=k*tau/10;
      oval(c,h,x+Math.cos(a)*r,y+Math.sin(a)*r,r*.24,r*.095,6,a);
    }
    oval(c,h+.1,x,y,r*.64);
  }
}

function inks(f,p,stage,t,loaded){
  for(const [i,x] of wells.entries()){
    const bad=(stage==='mint'&&i===0)||(stage==='red'&&i===1);
    const good=loaded&&i===2;
    const shake=bad?Math.sin(t*.029)*(1-ease(t/720)):0;
    const c=[mint,red,gold][i],dark=[teal,rust,brass][i];
    const u=x+shake*3;
    p.oval(black,8,x+2,-57,38,18,24);
    p.oval(wood,9,u,-56,36,18,24);
    p.oval(good?ivory:brass,11,u,-54,36,18,24);
    p.oval(flax,12,u,-53,34,16.7,24);
    p.oval(dark,13,u,-53,32,15.5,24);
    p.oval(c,14,u,-54,31,14.4,24);
    p.oval(ivory,14.1,u-19,-47,5.4,1.3,8,.28);
    p.oval(dark,14.2,u+17,-62,6,1.3,9,.26);
    symbol(p,i,u,-54,15,9.7,black);
    if(good||bad){
      p.oval(black,16,u+25,-45,9);
      if(bad){
        for(const s of [-1,1])p.line(ivory,16.4,u+20,-45+s*5,u+30,-45-s*5,3);
      }else{
        p.line(mint,16.3,u+20,-44,u+24,-49,3);
        p.line(mint,16.4,u+23,-49,u+30,-40,3);
      }
    }
  }
}

// A three-pass proof with a blank for the sunrise. Little windows echo the
// same four colours that register at the corners of the printing bed.
function blank(p){
  const {rect,line,oval,polygon,star}=p;
  rect(wood,0,1,-1,206,94);
  rect(paper,.2,0,0,205,93);
  rect(navy,.4,0,0,197,85);
  rect(teal,.6,0,1,191,77);
  for(const x of [-1,1])for(const y of [-1,1]){
    line(black,.8,x*95,y*44,x*100,y*44,1);
    line(black,.8,x*100,y*44,x*100,y*39,1);
  }
  for(const [x,y,w] of [[-83,26,23],[-68,17,19],[53,24,34],[79,18,18],[-71,8,9],[71,28,10]]){
    line(mint,.8,x-w*.45,y,x+w*.45,y,1.1);
    line(sky,.86,x-w*.31,y-3,x+w*.59,y-3,.7);
  }
  for(const [x,y,s] of [[-57,30,3.2],[84,28,3.8],[61,13,2.4],[-78,14,2]])star(ivory,.9,x,y,s);
  for(let i=0;i<20;i++){
    const a=i*tau/20;
    oval(mint,1,27*Math.cos(a),4+27*Math.sin(a),1.9,.68,6,a);
  }
  oval(pine,1.14,0,4,23.5,23.5,40);
  oval(teal,1.18,0,4,21.6,21.6,40);
  for(let i=0;i<12;i++){
    const a=i*tau/12;
    const x=Math.cos(a),y=Math.sin(a);
    line(flax,1.22,x*14,4+y*14,x*19,4+y*19,1.6);
  }
  oval(flax,1.3,0,4,11,11,22);
  oval(teal,1.36,0,4,9,9,20);
  // Broadcast mast and twin braces, fragmenting carrier signal.
  for(const s of [-1,1]){
    line(navy,1.4,-74+s*4,4,-74+s*13,-26,3);
    line(navy,1.5,-74+s*4,-2,-74-s*11,-20,2.8);
  }
  oval(navy,1.55,-74,5,16,11,8);
  symbol(p,1,-74,5,1.65,9,red);
  for(let j=0;j<5;j++){
    const y=14-j*5;
    rect(navy,2,-46,y,22,4.2);
    rect(red,2.1,-46,y,21,2.6);
    rect(j%2?red:paper,2,-31,y,3,2.6);
  }
  for(const [i,c] of [mint,gold,red,paper].entries()){
    const a=i*tau/4;
    polygon(c,2.25,[[0,-39],...Array.from({length:6},(_,k)=>{
      const t=a+k*tau/20;
      return [Math.cos(t)*3,-39+Math.sin(t)*3];
    })]);
    for(const s of [-1,1])rect(c,2.3,s*(8+i*6),-39,5,1.6);
  }
}

function underprint(p){
  const {line,rect,oval}=p;
  // The dark windows keep the same rhythms as the lit skyline on the last
  // pass. Drop out the lights by the water to leave the harbour sleeping.
  for(const s of [-1,1]){
    for(let k=0;k<8;k++){
      const x=s*(90-k*10),y=roof(k,s);
      rect(pine,2.4,x,(y-32)/2,10.4,y+32);
      rect(navy,2.5,x,y-.45,10,.9);
      for(let m=y-4;m>-27;m-=7){
        rect(teal,2.6,x-2,m,2.7,3.5);
        if(m<-16)rect(navy,2.7,x+2.2,m,2.3,3.5);
      }
    }
  }
  rect(pine,2.8,0,-31,190,7);
  for(let i=-8;i<=8;i++)rect(teal,2.9,i*11,-30-(i*i)%4,6,.85);
  // Fine guide lines left on the stone by the printer. Leave the circular
  // reserve open in the middle where the sun belongs.
  const guide=[91,193,170];
  for(const path of [
    [[-33,11],[-39,17],[-32,16],[-41,25],[-34,24],[-46,36],[-4,22],[1,16]],
    [[-32,9],[-24,6],[-16,5]],
    [[9,18],[15,31],[39,34],[29,15],[25,14]],
    [[16,10],[22,14],[28,13],[30,10],[40,6],[29,6],[22,2],[18,-4],[9,-8]],
    [[-9,-10],[-36,-17],[-28,-3],[-45,6],[-30,4]]
  ]){
    for(let j=1;j<path.length;j++)line(guide,3,...path[j-1],...path[j],.93);
  }
  oval(guide,3.1,25,9.5,1.7);
}

function roof(k,s){return -14+((k*11+s*2+7)%17)}

function sunrise(p){
  const {rect,line,oval,polygon,star}=p;
  for(let i=0;i<24;i++){
    const a=i*tau/24;
    oval(gold,2.4,Math.cos(a)*32,4+Math.sin(a)*32,2.5,.66,4,a);
  }
  oval(orange,2.45,0,4,28.6,28.6,40);
  oval(gold,2.5,0,4,27.2,27.2,40);
  for(let i=0;i<5;i++)rect(orange,2.57,0,-15+4*i,36+i*4,1.6);
  // Split skyline at the harbour, cranes and a tiny ferry on the reflections.
  for(const s of [-1,1]){
    for(let k=0;k<8;k++){
      const x=s*(90-k*10),y=roof(k,s);
      rect(navy,2.6,x,(y-32)/2,10.4,y+32);
      for(let m=y-4;m>-27;m-=7){
        rect(k%2?gold:mint,2.7,x-2,m,2.7,3.5);
        if(m<-16)rect(k%3?mint:gold,2.8,x+2.2,m,2.3,3.5);
      }
    }
    line(navy,2.9,s*64,-12,s*64,10,3.3);
    line(navy,2.92,s*64,10,s*43,-1,2.4);
    line(black,2.94,s*55,4,s*55,-10,1.1);
    star(gold,3,s*64,10,3.2);
  }
  rect(pine,3,-.1,-31,190,7);
  for(let i=-12;i<=12;i++)rect(i%3?sky:mint,3.06,i*7.45,-30-(i*i)%4,4.9,.9);
  polygon(red,3.15,[[-12,-26],[13,-26],[8,-30],[-8,-30]]);
  rect(ivory,3.2,0,-24,11,3.6);
  rect(navy,3.25,-2,-23.8,4,1.4);
  // White courier swift: forked tail, high asymmetrical wing, a second
  // wing that trails in shadow, and broken bars above the leading edge.
  polygon(black,3.3,[[-47,7],[13,-4],[-28,-3]]);
  polygon(black,3.3,[[-28,-3],[13,-4],[-36,-17]]);
  polygon(mint,3.4,[[-47,7],[7,-2],[-26,-6]]);
  polygon(ivory,3.5,[[-38,-16],[-16,0],[12,-3]]);
  polygon(navy,3.56,[[-4,1],[15,31],[39,34],[29,15],[10,-5]]);
  polygon(mint,3.65,[[-4,1],[16,29],[39,34],[26,15],[10,-5]]);
  for(const [x,y] of [[34,30],[37,22],[34,16]])line(teal,3.74,10,6,x,y,1.2);
  polygon(navy,3.8,[[-29,-5],[-15,4],[18,12],[30,10],[18,-4],[0,-11],[-13,-10]]);
  polygon(paper,3.9,[[-28,-4],[19,11],[27,10],[18,-2],[0,-9],[-12,-8]]);
  polygon(ivory,4,[[-25,-3],[0,6],[23,12],[10,-2],[-4,-5]]);
  oval(ivory,4.05,23,8,8.5,6.7,18,.3);
  polygon(red,4.1,[[29,10],[40,6],[29,6]]);
  oval(black,4.2,25,9.5,2.25);
  oval(ivory,4.3,25.7,10.1,.72);
  // Each primary feather is a separate tapered cut.
  polygon(navy,4.4,[[-4,-4],[-33,23],[-46,36],[-2,22],[10,5]]);
  polygon(ivory,4.5,[[-5,-2],[-30,20],[-44,35],[-4,21],[9,5]]);
  for(let j=0;j<4;j++){
    const x=-43+j*2,y=32-j*7;
    polygon(j%2?paper:ivory,4.6+j*.14,[[x,y],[x+18,y-3],[1,1],[-9,-3]]);
    line(teal,4.68+j*.14,x+4,y-4,-10,0,1);
  }
  for(const [x,y,a] of [[-59,19,.45],[-50,26,-.4],[-54,-8,-.4],[46,13,.6],[42,21,-.4]])
    oval(red,5.3,x,y,5.2,1.2,4,a);
  star(flax,5.4,49,21,4.6);
  star(paper,5.4,-49,15,3.4);
}

function drive(p,pull,ready){
  const {line,oval}=p;
  const x=113,y=-7,a=pull*2.14;
  const pin=(r,t)=>[x+Math.sin(t)*r,y+Math.cos(t)*r];
  for(let i=0;i<16;i++){
    const t=i*tau/16-a*1.5;
    line(steel,8,...pin(13,t),...pin(19,t),4.6);
  }
  oval(black,9,x,y,17);
  oval(brass,9.2,x,y,15);
  oval(navy,9.4,x,y,13.4);
  for(let i=0;i<6;i++){
    const t=i*tau/6-a*1.5;
    line(copper,10,...pin(2,t),...pin(14,t),3.5);
    line(gold,10.2,...pin(3,t),...pin(13,t),1);
  }
  // Brass crank and the turned beech hand grip both pivot on the axle.
  const tip=pin(45,a);
  line(black,23,x,y,...tip,7.8);
  line(brass,23.2,x,y,...tip,5.9);
  line(gold,23.4,x,y,...tip,2);
  oval(navy,24,x,y,7,7,12);
  oval(brass,24.2,x,y,5.5,5.5,8);
  oval(paper,24.4,x,y,2.5,2.5,6);
  const along=r=>[tip[0]+Math.cos(a)*r,tip[1]-Math.sin(a)*r];
  line(black,25,...along(-13),...along(13),12);
  line(ready?gold:copper,26,...along(-12),...along(12),10);
  line(ready?ivory:flax,27,...along(-10),...along(10),2.8);
  for(const s of [-1,1]){
    oval(wood,28,...along(s*13),6.6);
    oval(red,29,...along(s*13),5.3);
    oval(paper,30,...along(s*13),1.9);
  }
  if(ready){
    for(const dy of [0,8]){
      for(const s of [-1,1])line(gold,21,135+s*5,30+dy,135,25+dy,3.4);
    }
  }
}

// A turned inking cylinder travels across the form on rack-and-pinion
// bearings. Split the circumference into visible longitudinal facets.
function cylinder(f,p,x,angle){
  for(const y of [-28,79]){
    casting(f,x,y,18,11,20,12,pine,navy,mint);
    p.oval(black,20.5,x,y,4.3);
    p.oval(brass,21,x,y,3.5,3.5,8);
    p.line(wood,21.3,x-2*Math.cos(angle),y-2*Math.sin(angle),x+2*Math.cos(angle),y+2*Math.sin(angle),1.1);
  }
  for(const [y,Y,r,cols] of [
    [-26,77,4,[copper,brass,gold,flax,brass]],
    [-20,71,7.5,[wood,copper,brass,gold,orange]],
    [-23,-18,8.1,[black,iron,steel,paper,iron]],
    [69,74,8.1,[black,iron,steel,paper,iron]]
  ]){
    const pt=(k,v)=>world(x-r*Math.cos(k*Math.PI/9),v,21.5+r*Math.sin(k*Math.PI/9));
    for(let j=0;j<9;j++){
      f.push({color:cols[Math.floor(j/2)],points:[pt(j,y),pt(j+1,y),pt(j+1,Y),pt(j,Y)]});
    }
  }
  for(let j=0;j<4;j++){
    const a=angle+j*tau/4;
    if(Math.cos(a)>0){
      const X=x+7.5*Math.sin(a);
      p.line(flax,29.3,X,-17,X,68,1.1*Math.cos(a));
    }
  }
}

export const imprintDuration=4200;
export function imprintFaces(camera,eye,{active,player}){
  const state=player?.imprint;
  if(active||!state)return;
  const {stage}=state;
  const t=state.still||stage==='proof'?imprintDuration:Math.max(0,state.elapsed??0);
  const printing=stage==='print'||stage==='proof';
  const loaded=printing||stage==='ready';
  const out=printing?ease(t/1300):0;
  const back=printing?ease((t-1300)/1400):0;
  const lift=printing?ease((t-2700)/950):0;
  const pull=out-back;
  const x=94-222*pull;
  const faces=[],p=pen(faces);
  bed(faces,p);
  inks(faces,p,stage,t,loaded);
  drive(p,pull,stage==='ready');
  // Two paper grippers rock down on the outward stroke. Their jaws
  // release before the feedboard swings the finished sheet toward us.
  const clamp=printing?out-ease((t-2450)/250):0;
  for(const s of [-1,1]){
    const y=25.5+52*s;
    for(const u of [-81,47]){
      const v=y-s*(2+6*clamp);
      casting(faces,u,v,17,6.5,16,8,iron,black,steel);
      p.line(flax,16.3,u-6,v,u+6,v,1);
    }
  }
  const tilt=lift*.18;
  const sheet=(u,v,h)=>world(-17+u,25+v*Math.cos(tilt)-h*Math.sin(tilt)-lift*7,
    8.5+(v+47)*Math.sin(tilt)+h*Math.cos(tilt)+lift*21);
  const page=pen(faces,sheet);
  blank(page);
  if(back<1)underprint(back===0?page:pen(faces,sheet,x+17,true));
  if(back>0)sunrise(pen(faces,sheet,back===1?Infinity:x+17));
  cylinder(faces,p,x,pull*222/7.5);
  if(printing&&t>3650&&t<imprintDuration){
    const shine=(t-3650)/(imprintDuration-3650);
    const y=Math.sin(Math.PI*shine);
    for(const [u,v,r] of [[-12,7,6],[9,-3,3],[20,14,4]])
      page.star(ivory,6,u-56+112*shine,v+8*shine,r*y);
  }
  return faces;
}

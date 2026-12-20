// A relief on the front of the drying rack. The artist's coordinates are
// centimetres, positive u to the visitor's right, positive depth toward them.
const x=-25.322,z=-19.025,yaw=4.023461,s=Math.sin(yaw),c=Math.cos(yaw);
function world(u,v,h){
  const d=5.20-h*.01;
  return [x+d*s+u*.01*c,1.33+v*.01,z+d*c-u*.01*s];
}
const wells=[-88,0,88], stitches=[1,3,2];
export const glazeSites={
  seal:[[...world(0,6,15),0]],
  choose:wells.flatMap((u,i)=>[-19,0,19].map(dx=>[...world(u+dx,-60,6),i]))
};

const shade=[28,25,36], edge=[18,39,56], ink=[9,44,63], lapis=[15,64,96],
  sea=[21,113,130], jade=[31,160,152], mint=[114,213,189],
  clay=[146,56,34], red=[197,62,36], orange=[237,110,42], amber=[251,162,55],
  gold=[249,195,94], straw=[255,221,142], milk=[255,241,195], light=[255,253,223],
  brass=[180,111,54], wood=[83,44,37], iron=[50,69,82], steel=[101,128,137];
const ease=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)};
const mix=(a,b,t)=>a+(b-a)*t;

// Each hinged panel and loose inlay has its own local basis. Keep the outlines
// convex so Canvas and WebGL can both triangulate them from the first vertex.
function tools(faces,point=world){
  function patch(color,h,points){
    faces.push({points:points.map(([u,v])=>point(u,v,h)),color});
  }
  function rect(col,h,u,v,w,b){
    patch(col,h,[[u,v],[u+w,v],[u+w,v+b],[u,v+b]]);
  }
  function oval(col,h,u,v,w,b,n=18,angle=0){
    const a=Math.cos(angle),d=Math.sin(angle);
    patch(col,h,Array.from({length:n},(_,i)=>{
      const t=i*2*Math.PI/n,X=Math.cos(t)*w,Y=Math.sin(t)*b;
      return [u+X*a-Y*d,v+X*d+Y*a];
    }));
  }
  function line(col,h,u,v,X,Y,w){
    const k=.5*w/Math.hypot(X-u,Y-v),a=(Y-v)*k,b=(u-X)*k;
    patch(col,h,[[u-a,v-b],[X-a,Y-b],[X+a,Y+b],[u+a,v+b]]);
  }
  function star(col,h,u,v,size){
    oval(col,h,u,v,size,size*.34,4);
    oval(col,h+.02,u,v,size*.31,size*1.23,4);
  }
  return {patch,rect,oval,line,star};
}

function porcelain(p){
  const {rect,oval,patch,line,star}=p;
  rect(shade,0,-155,-84,310,173);
  rect(brass,.3,-153,-82,306,169);
  rect(wood,.6,-151,-80,302,165);
  rect(gold,.9,-142,-42,284,125);
  rect(ink,1,-140,-40,280,121);
  rect(jade,1.18,-134,-34,268,109);
  rect(lapis,1.35,-132,-32,264,105);
  for(const side of [-1,1]){
    for(let i=0;i<9;i++){
      const u=side*(8+15*i);
      oval(i%2?orange:mint,1.36,u,77,6,2.3,4);
      oval(i%2?mint:gold,1.36,u,-37,6,2,4);
    }
    for(const y of [-30,0,30,60])oval(gold,1.42,side*137,y+12,2,6,4);
    for(const y of [-74,-39,4,45,78]){
      oval(edge,1,side*147,y,3.1,3.1,10);
      oval(gold,1.12,side*147,y+.6,2.1,2,8);
    }
  }
  // Painted sun, stepped mountain ridges and snowfields.
  for(let i=0;i<24;i++){
    const a=2*Math.PI*i/24;
    oval(straw,1.55,57+35*Math.cos(a),33+35*Math.sin(a),2.7,.9,4,a);
  }
  oval(orange,1.6,57,33,32.5,32.5,40);
  oval(gold,1.7,57,33,30,30,40);
  for(const [u,y,l] of [[-90,53,13],[-74,48,25],[97,53,17],[87,49,13],[-116,62,12]]){
    line(mint,1.8,u,y,u+l,y,1);
  }
  for(const [u,y,a] of [[-80,37,45],[-53,22,42],[93,26,35],[13,29,48]]){
    patch(sea,1.9,[[u-a,-9],[u,y],[u+a,-9]]);
    patch(mint,2,[[u-a*.36,y-(y+9)*.36],[u,y],[u+a*.26,y-(y+9)*.26],[u+2,y-7]]);
    patch(milk,2.05,[[u-a*.18,y-(y+9)*.18],[u,y],[u+a*.15,y-(y+9)*.15]]);
  }
  rect(ink,2.1,-132,-32,264,28);
  for(const side of [-1,1]){
    // Apricot branches frame the central tile.
    const stem=(x,y,X,Y,w)=>line(jade,2.35,side*x,y,side*X,Y,w);
    stem(89,-31,111,-9,2.5);stem(111,-9,120,33,2);
    stem(116,14,102,25,1.6);stem(120,33,111,53,1.5);
    for(const [x,y,a] of [[99,-14,1.5],[109,1,2.5],[123,12,.85],[107,20,1.2],[119,45,.78],[111,37,2.53],[121,-8,.2]]){
      oval(mint,2.42,x*side,y,8,3,8,side*a);
      line(sea,2.48,x*side,y,side*(x+6*Math.cos(a)),y+6*Math.sin(a),1);
    }
    for(const [x,y,r] of [[110,55,8],[100,25,5.2],[111,-10,6.3]]){
      for(let k=0;k<5;k++){
        const a=k*2*Math.PI/5;
        oval(k%2?red:orange,2.52,side*x+r*.63*Math.cos(a),y+r*.63*Math.sin(a),r*.61,r*.39,9,a);
      }
      oval(straw,2.6,side*x,y,r*.36,r*.36,12);
    }
    for(let i=0;i<5;i++)oval(sea,2.3,side*(29+i*14),-24,6.3,2.5,6,side*.4);
  }
  for(const [x,y,s] of [[-49,60,4],[-9,49,2.6],[90,61,2],[-119,7,3],[-25,65,1.6],[71,-19,3.6]])star(straw,2.68,x,y,s);
  line(brass,2.72,-50,-21,71,-21,2.8);
  line(straw,2.74,-50,-20,71,-20,1);
}

function hoopoe(p,raise,blink){
  const {patch,line,oval}=p;
  for(const u of [4,21]){
    line(amber,3,u,0,u-3,-14,2.6);
    line(gold,3,u-3,-14,u+2,-20,2.4);
    line(gold,3,u,-18,u+10,-20,1.6);
  }
  // Tail socket and two surviving black-and-ivory flight feathers.
  for(const side of [-1,1]){
    const y=14+side*13;
    patch(shade,3,[[-95,y+5],[-77,y+8],[-13,12],[-73,y-7]]);
    line(milk,3.1,-81,y+6,-79,y-4,4);
    line(milk,3.15,-69,y+5-side*2,-67,y-5-side*2,3);
  }
  oval(gold,3.2,-57,14,40,8.5,14);
  oval(shade,3.3,-57,14,39,7.5,14);
  for(const u of [-77,-64,-51])line(brass,3.4,u,10,u+2,18,1.4);
  // Hoopoe crest. Each tapered plume has a dark tip with a cream rim.
  for(let i=0;i<7;i++){
    const a=(112+11*i)*Math.PI/180;
    const point=(r,w)=>[45+Math.cos(a)*r-Math.sin(a)*w,37+Math.sin(a)*r+Math.cos(a)*w];
    const r=32+(i%3)*2;
    patch(i%2?orange:amber,3.6,[[44,37],point(r,-3),point(r,3)]);
    oval(milk,3.68,...point(r,0),4.3,3.2,9,a);
    oval(ink,3.76,...point(r+.6,0),3.2,2.3,9,a);
  }
  oval(clay,3.9,8,12,39,20,32,.21);
  oval(amber,4,9,13,39,19,32,.21);
  oval(milk,4.08,16,9,26,13,24,.27);
  oval(orange,4.16,36,24,15,24,22,-.58);
  oval(amber,4.2,45,36,15,13,22,.24);
  patch(ink,4.24,[[54,38],[72,35],[84,30],[70,32],[54,33]]);
  patch(shade,4.3,[[70,32],[84,30],[95,22],[83,27]]);
  line(straw,4.32,56,37,72,34.5,1.2);
  oval(milk,4.34,48,38,6,5,18);
  oval(ink,4.4,49,38,4.1,Math.max(.5,4*(1-blink)),16);
  if(blink<.35)oval(light,4.45,50.2,39.4,1.1,1.1,9);
  for(let k=0;k<3;k++)oval(red,4.4,36+4*k,29-k,2,.85,7,-.5);
  // The wing pivots about the shoulder when the repaired tail seats.
  const a=-raise*.51,cs=Math.cos(a),sn=Math.sin(a);
  const pt=(u,v)=>[22+cs*(u-22)-sn*(v-18),18+sn*(u-22)+cs*(v-18)];
  for(let j=0;j<4;j++){
    const y=5+j*6;
    const quill=(t,b)=>pt(mix(-41-j*3,17,t),mix(y,19,t)+b);
    const band=(col,h,t0,t1)=>patch(col,h,[quill(t0,-3),quill(t1,-4.2),quill(t1,4.8),quill(t0,3)]);
    const h=4.6+j*.17;
    patch(ink,h,[quill(-.03,0),quill(.17,-4),quill(1,-5),quill(1,5),quill(.17,4)]);
    band(milk,h+.05,.12,.21);band(milk,h+.07,.37,.49);
    band(j%2?jade:sea,h+.09,.65,.84);
  }
  oval(ink,5.38,...pt(6,22),20,9,20,a-.07);
  oval(sea,5.46,...pt(8,23),17,7,18,a-.07);
  for(let i=0;i<3;i++)oval(mint,5.52,...pt(i*7,23),3,1.4,7,a+.38);
}

function feather(faces,u,v,h,angle,count,selected){
  const co=Math.cos(angle),si=Math.sin(angle);
  const {patch,line}=tools(faces,(x,y,z)=>world(u+x*co-y*si,v+y*co+x*si,h+z));
  const leaf=[[-36,0],[-24,-6],[2,-7],[23,-4],[35,0],[12,6],[-21,6]];
  patch(shade,0,leaf);
  patch(selected?gold:amber,.2,[[-35,0],[-20,5.9],[11,5.8],[34,0]]);
  patch(selected?orange:clay,.26,[[-35,0],[-23,-5],[1,-6.4],[33,0]]);
  line(straw,.35,-31,0,32,0,1);
  for(let j=0;j<count;j++){
    const x=(j-(count-1)/2)*12;
    line(wood,.46,x-3,-6,x+1,6,5);
    line(milk,.52,x-2,-5.7,x+2,5.6,3);
  }
}

function shutters(faces,t){
  // Two equal leaves on each side fold together, their inner tips running
  // along the rail. At full travel the two halves sit edge-on by the posts.
  const a=t*Math.PI*.495,co=Math.cos(a),si=Math.sin(a);
  for(const side of [-1,1]){
    for(const inner of [false,true]){
      const project=(x,y,h)=>{
        const u=inner?136-x:x;
        return world(side*(136-u*co+h*si*(inner?-1:1)),y,10+x*si+h*co);
      };
      const {rect,line,oval,patch}=tools(faces,project);
      rect(edge,0,0,-78,68,159);
      rect(iron,.2,2,-75,64,153);
      for(let k=0;k<7;k++){
        const y=k*20-63;
        rect(edge,.35,6,y,56,13);
        rect(steel,.4,6,y+10,56,3);
        rect(iron,.46,8,y+3,52,6);
      }
      rect(brass,.54,1,-77,2,157);
      for(const x of [6,62])for(const y of [-71,74])oval(straw,.68,x,y,1.8,1.8,7);
      if(inner){
        patch(shade,1,[[0,-39],[47,4],[0,48]]);
        patch(brass,1.2,[[0,-33],[41,4],[0,42]]);
        patch(edge,1.4,[[0,-30],[38,4],[0,39]]);
        patch(orange,1.5,[[0,-12],[14,-8],[32,4],[14,17],[0,20]]);
        for(const [r,col] of [[14,shade],[8,red],[4,light]]){
          patch(col,2.7-r*.07,Array.from({length:13},(_,j)=>[r*Math.sin(j*Math.PI/12),4+r*Math.cos(j*Math.PI/12)]));
        }
        line(gold,1.9,5,26,14,21,2);
      }
    }
  }
}

export function glazeFaces(camera,eye,{active,player}){
  const state=player?.glaze;
  if(active||!state)return;
  const {stage,still,elapsed}=state;
  const t=still?6000:Math.max(0,elapsed);
  const open=stage==="seal"?0:stage==="choose"?ease(t/1380):1;
  const won=stage==="whole", flight=won?ease(t/2140):0;
  const wrong=stage==="one"?0:stage==="two"?2:-1;
  const wave=Math.sin(Math.PI*flight);
  const faces=[],p=tools(faces);
  porcelain(p);
  const lift=won?Math.sin(Math.PI*ease((t-1900)/1460)):0;
  const blink=won?Math.sin(Math.PI*ease((t-2660)/260)):0;
  hoopoe(p,lift,blink);
  for(const [i,u] of wells.entries()){
    const bad=wrong===i;
    p.rect(bad?red:brass,1.6,u-41,-74,82,28);
    p.rect(bad?clay:edge,1.8,u-39,-72,78,24);
    p.line(straw,2,u-37,-48,u+37,-48,.8);
    const shake=bad?Math.sin(t*.024)*(1-ease(t/800)):0;
    if(i===1 && won){
      feather(faces,mix(0,-60,flight)+wave*14,mix(-60,14,flight)+wave*9,
        6+wave*28,-wave*.58,3,true);
    }else feather(faces,u+shake*4,-60,5,shake*.1,stitches[i],false);
    if(bad)for(const sign of [-1,1])p.line(milk,7,u+25,-60+sign*6,u+35,-60-sign*6,2);
  }
  if(won){
    for(const [i,u] of [-72,-60,-48].entries()){
      const amount=ease((t-2020-i*240)/330);
      if(amount)p.star(light,8,u,14,9*Math.sin(Math.PI*amount)+1.4*amount);
    }
    const flash=ease((t-2820)/1220);
    if(flash>0&&flash<1){
      const x=-102+204*flash;
      for(const [dx,dy] of [[0,0],[15,14],[-10,-7]])
        p.star(light,8,x+dx,13+dy+flash*16,Math.sin(Math.PI*flash)*(dx?3:6));
    }
  }
  shutters(faces,open);
  return faces;
}

import {box,face,mesh,strut} from "../../depot/geometry.js";

export const ferryMaterials={
  ferryPaint:{color:"#e7cdae"}, ferryCream:{color:"#f9e8c5"}, ferryGreen:{color:"#24584e"},
  ferryAqua:{color:"#668e84"}, ferryGold:{color:"#d8ab58"}, ferryBlue:{color:"#304d5d"},
  ferryNumber:{color:"#f2d29c"}, ferryFlap:{color:"#253e44"}, ferryOak:{color:"#a06d49"},
  ferryGrain:{color:"#c89159"}, ferryGlass:{color:"#729593"}, ferryRed:{color:"#a24f3d"}
};

const glyph={
  A:["010","101","111","101","101"], B:["110","101","110","101","110"],
  D:["110","101","101","101","110"], E:["111","100","110","100","111"],
  F:["111","100","110","100","100"], G:["011","100","101","101","011"],
  H:["101","101","111","101","101"], I:["111","010","010","010","111"],
  J:["001","001","001","101","010"], K:["101","101","110","101","101"],
  L:["100","100","100","100","111"], M:["10001","11011","10101","10001","10001"],
  N:["1001","1101","1011","1001","1001"], O:["010","101","101","101","010"],
  P:["110","101","110","100","100"], R:["110","101","110","101","101"],
  S:["011","100","010","001","110"], T:["111","010","010","010","010"],
  V:["101","101","101","101","010"], X:["101","101","010","101","101"],
  "0":["111","101","101","101","111"], "1":["010","110","010","010","111"],
  "2":["110","001","010","100","111"], "3":["110","001","010","001","110"],
  "4":["101","101","111","001","001"], "5":["111","100","110","001","110"],
  "9":["111","101","111","001","111"], ":":["0","1","0","1","0"], " ":["0","0","0","0","0"]
};

export function ferryOffice(layout){
  const model=mesh("stockholm-ferry-office");
  // The quay door sits on local v=0. The waiting porch opens to the right.
  const originX=-12.65, originZ=-17.85;
  const world=([u,y,v])=>[originX-v,y,originZ+u];
  const part=(mat,u,y,v,w,h,d)=>box(model,mat,...world([u,y,v]),d,h,w);
  const plank=(mat,l,r,b,t,n,f)=>part(mat,(l+r)/2,(b+t)/2,(n+f)/2,r-l,t-b,f-n);
  const beam=(mat,a,b,w,d=w)=>strut(model,mat,world(a),world(b),w,d);
  const polygon=(mat,points)=>face(model,mat,points.map(world));
  const front=(mat,l,b,r,t,v)=>polygon(mat,[[l,b,v],[l,t,v],[r,t,v],[r,b,v]]);
  const find=id=>layout.blocks.find(b=>b.id===id);
  function fromBlock(id,mat,bottom,top){
    const block=find(id);
    box(model,mat,block.x,(bottom+top)/2,block.z,block.w,top-bottom,block.d);
  }
  function letters(word,cx,y,scale,v,color){
    const chars=[...word].map(c=>({name:c,rows:glyph[c==="Å"||c==="Ä"?"A":c]}));
    const width=chars.reduce((sum,c)=>sum+c.rows[0].length+1,-1)*scale;
    let left=cx-width/2;
    for(const {name,rows} of chars){
      for(const [j,row] of rows.entries())for(const run of row.matchAll(/1+/g)){
        const x=left+run.index*scale,y0=y+(4-j)*scale;
        front(color,x,y0,x+run[0].length*scale,y0+scale,v);
      }
      if(name==="Å"){
        front(color,left+1.02*scale,y+5.14*scale,left+2.00*scale,y+5.43*scale,v);
        front(color,left+.76*scale,y+5.42*scale,left+1.11*scale,y+5.93*scale,v);
        front(color,left+1.91*scale,y+5.42*scale,left+2.25*scale,y+5.93*scale,v);
        front(color,left+1.03*scale,y+5.91*scale,left+1.99*scale,y+6.19*scale,v);
      }
      if(name==="Ä")for(const col of [.13,2.02])
        front(color,left+col*scale,y+5.30*scale,left+(col+.83)*scale,y+6.02*scale,v);
      left+=(rows[0].length+1)*scale;
    }
  }
  // Tongue-and-groove painted boards, window casings and a tiled sill face the water.
  for(const [l,r] of [[-2.65,-.84],[1.04,2.65]]){
    plank("ferryPaint",l,r,0,1.04,0,.175);
    plank("ferryPaint",l,r,2.32,2.94,0,.175);
    for(const u of [l+.075,r-.075])part("ferryGreen",u,1.68,.087,.15,1.28,.175);
    part("ferryGlass",(l+r)/2,1.68,.088,r-l-.26,1.3,.033);
    part("ferryCream",(l+r)/2,1.68,.031,.048,1.32,.068);
    part("ferryCream",(l+r)/2,1.85,.027,r-l-.15,.045,.059);
    plank("ferryGreen",l,r,.928,1.052,-.038,.18);
    for(let u=l+.12;u<r-.06;u+=.16)part("ferryAqua",u,.502,-.008,.010,.80,.015);
    for(const h of [.125,.829])part("ferryGreen",(l+r)/2,h,-.012,r-l,.045,.048);
  }
  plank("ferryPaint",-.84,1.04,2.46,2.94,0,.175);
  for(const u of [-.847,1.047])part("ferryGreen",u,1.24,-.012,.091,2.48,.11);
  fromBlock("ferry-south-wall","ferryPaint",0,2.94);
  fromBlock("ferry-back-wall","ferryCream",0,2.94);
  fromBlock("ferry-porch-front","ferryPaint",0,2.94);
  fromBlock("ferry-porch-back","ferryPaint",0,2.94);
  plank("ferryPaint",2.475,2.65,2.36,2.94,1.22,3.04);
  for(const v of [1.216,3.045])part("ferryGreen",2.56,1.19,v,.21,2.38,.075);
  for(const u of [-2.45,2.45]){
    const intervals=u<0?[[.17,5.38]]:[[.17,1.20],[3.08,5.38]];
    for(const [n,f] of intervals){
      part("ferryAqua",u,.407,(n+f)/2,.064,.795,f-n);
      for(let v=n+.13;v<f;v+=.17)part("ferryGreen",u-Math.sign(u)*.039,.407,v,.014,.78,.012);
      part("ferryGreen",u,.834,(n+f)/2,.103,.075,f-n+.03);
    }
  }
  for(let i=0;i<15;i++){
    const u=-2.64+(i+.5)*5.28/15;
    part(i%3===0?"honey":"ferryGrain",u,.006,2.78,.346,.021,5.53);
  }
  part("ferryCream",0,2.975,2.78,5.28,.07,5.56);
  const reach=2.91,n=-.33,f=5.78;
  for(const side of [-1,1]){
    polygon("olderCopper",[[side*reach,3.04,n],[0,3.87,n],[0,3.87,f],[side*reach,3.04,f]]);
    for(let v=n;v<=f;v+=.62)beam("copper",[side*reach,3.057,v],[0,3.887,v],.028);
    part("ferryGreen",side*reach,3.014,(n+f)/2,.13,.19,f-n);
    for(const end of [n,f])beam("ferryCream",[side*reach,3.048,end],[0,3.878,end],.093);
  }
  for(const v of [.015,5.527]){
    polygon("ferryAqua",[[-2.66,2.94,v],[0,3.74,v],[2.66,2.94,v]]);
  }
  for(let i=-5;i<=5;i++){
    const u=i*.33,top=3.66-.286*Math.abs(u);
    part("ferryCream",u,(top+3.01)/2,-.025,.028,top-3.01,.036);
  }
  part("ferryBlue",0,2.735,-.108,3.13,.405,.115);
  front("ferryGold",-1.50,2.558,1.50,2.582,-.173);
  letters("BILJETTER",0,2.654,.042,-.176,"ferryCream");
  // A ringed copper medallion shows the ferry stack and wake high in the gable.
  function disc(mat,u,y,v,r){
    polygon(mat,Array.from({length:24},(_,i)=>[u+Math.cos(i*Math.PI/12)*r,y+Math.sin(i*Math.PI/12)*r,v]));
  }
  disc("ferryGold",0,3.261,-.056,.282);disc("ferryBlue",0,3.261,-.065,.243);
  polygon("ferryCream",[[-.185,3.249,-.071],[.178,3.249,-.071],[.102,3.171,-.071],[-.102,3.171,-.071]]);
  front("ferryCream",-.106,3.260,.084,3.299,-.071);
  front("ferryGold",-.047,3.302,-.004,3.368,-.071);
  front("ferryAqua",-.13,3.13,.111,3.143,-.071);
  // Bevelled counter, wicket and open ticket hatch, with the master roll behind the glass.
  fromBlock("ferry-ticket-counter","ferryOak",0,.93);
  part("ferryGrain",-1.225,.995,4.21,2.49,.09,.86);
  front("ferryGreen",-2.45,.138,-.012,.865,3.767);
  for(const u of [-2.31,-1.63,-.93,-.235]){
    front("ferryAqua",u-.089,.204,u+.089,.778,3.762);
  }
  for(const u of [-2.44,-.035])part("ferryOak",u,1.875,4.215,.120,1.68,.13);
  part("ferryOak",-1.23,2.56,4.214,2.49,.136,.17);
  part("ferryGlass",-1.23,2.112,4.205,2.31,.71,.064);
  part("ferryGold",-1.23,1.755,4.198,2.31,.061,.095);
  for(const u of [-2.13,-1.51,-.89,-.3])part("ferryGold",u,2.13,4.16,.022,.70,.029);
  part("ferryBlue",-1.23,2.131,4.149,1.66,.236,.036);
  letters("BILJETTER",-1.23,2.063,.0265,4.124,"ferryCream");
  // Hand press: side plates carry a numbered paper roll and the rocker cuts one ticket.
  part("ferryBlue",-1.42,1.070,4.005,.50,.045,.37);
  part("ferryGreen",-1.42,1.199,4.00,.415,.29,.29);
  for(const u of [-1.60,-1.24]){
    part("ferryGold",u,1.375,4.058,.027,.216,.148);
  }
  for(let i=0;i<16;i++){
    const a=i*Math.PI/8,b=(i+1)*Math.PI/8;
    const rim=(u,t)=>[u,1.403+.099*Math.sin(t),4.025+.099*Math.cos(t)];
    polygon(i%4===0?"ferryCream":"ferryNumber",[rim(-1.57,a),rim(-1.57,b),rim(-1.27,b),rim(-1.27,a)]);
    polygon("ferryOak",[[-1.269,1.403,4.025],rim(-1.269,a),rim(-1.269,b)]);
  }
  part("ferryGold",-1.42,1.361,3.99,.45,.041,.32);
  part("ferryFlap",-1.42,1.235,3.849,.207,.043,.012);
  polygon("ferryCream",[[-1.50,1.235,3.843],[-1.34,1.235,3.843],[-1.34,1.13,3.779],[-1.50,1.13,3.779]]);
  beam("ferryGold",[-1.24,1.27,4.04],[-1.113,1.454,4.03],.023);
  part("ferryRed",-1.106,1.465,4.03,.059,.056,.10);
  front("ferryBlue",-1.545,1.147,-1.295,1.192,3.845);
  for(let i=0;i<4;i++)front("ferryBlue",-1.495+i*.033,1.143,-1.477+i*.033,1.150,3.777);
  for(let i=0;i<3;i++)part(i===1?"ferryAqua":"ferryCream",-1.96,1.063+i*.013,3.979,.27,.011,.18);
  // Edition cards and a painted island route are visible through the open service hatch.
  part("ferryOak",-1.39,1.54,5.32,1.78,.69,.064);
  front("ferryCream",-2.247,1.228,-.533,1.852,5.282);
  front("ferryAqua",-2.198,1.292,-.573,1.807,5.274);
  for(const [x,y,rx,ry] of [[-2.02,1.40,.16,.061],[-1.78,1.64,.235,.070],[-1.63,1.45,.126,.048],
    [-1.37,1.63,.16,.043],[-1.13,1.474,.195,.083],[-.88,1.72,.195,.057],[-.699,1.51,.087,.041]]){
    const ring=Array.from({length:10},(_,i)=>{const a=i*Math.PI/5,r=1+.14*Math.sin(3*a+x);
      return [x+rx*Math.cos(a)*r,y+ry*Math.sin(a)*r,5.268]});
    polygon("ferryCream",ring);
  }
  const soundings=[[-2.14,1.327],[-1.88,1.515],[-1.53,1.49],[-1.30,1.71],[-.94,1.61],[-.674,1.726]];
  for(let i=1;i<soundings.length;i++){
    const [x,y]=soundings[i-1],[xx,yy]=soundings[i];
    beam("ferryRed",[x,y,5.260],[xx,yy,5.260],.014);
  }
  // Three destination strips have individual enamel flap cells and brass hinge pins.
  fromBlock("ferry-board-cabinet","ferryOak",0,2.55);
  front("ferryGreen",.059,.167,2.43,2.49,4.153);
  front("ferryGold",.105,1.023,2.385,2.260,4.146);
  front("ferryBlue",.139,1.053,2.351,2.235,4.139);
  letters("AVGÅNGAR",1.237,1.979,.036,4.132,"ferryCream");
  const rows=[["VAXHOLM","09:15"],["GRINDA","10:30"],["SANDHAMN","11:45"]];
  for(const [i,[name,time]] of rows.entries()){
    const y=1.739-i*.277;
    front("ferryFlap",.19,y-.023,1.549,y+.198,4.126);
    front("ferryFlap",1.588,y-.023,2.291,y+.198,4.126);
    letters(name,.87,y+.02,.0285,4.119,"ferryCream");
    letters(time,1.94,y+.02,.0298,4.119,"ferryNumber");
    for(const u of [.217,1.514,1.618,2.257])part("ferryGold",u,y+.083,4.119,.026,.024,.016);
  }
  // Tapered pendant shades light the counter and the sheltered waiting seat.
  function pendant(u,v,hook,h){
    beam("iron",[u,hook,v],[u,h+.114,v],.023);
    part("ferryGold",u,h+.077,v,.244,.068,.244);
    part("lampGlass",u,h,v,.25,.105,.25);
  }
  pendant(-1.0,2.26,2.94,2.43);
  pendant(1.00,2.26,2.94,2.43);

  const verandaFront=-.10,verandaBack=3.48,verandaEdge=5.16;
  polygon("olderCopper",[[2.59,2.91,verandaFront],[verandaEdge,2.56,verandaFront],
    [verandaEdge,2.56,verandaBack],[2.59,2.91,verandaBack]]);
  polygon("ferryCream",[[2.59,2.86,verandaBack],[verandaEdge,2.51,verandaBack],
    [verandaEdge,2.51,verandaFront],[2.59,2.86,verandaFront]]);
  for(let v=verandaFront;v<=verandaBack;v+=.6)beam("copper",[2.60,2.932,v],[verandaEdge,2.578,v],.031);
  for(const id of ["ferry-porch-east-post","ferry-porch-west-post"]){
    fromBlock(id,"ferryGreen",0,2.545);fromBlock(id,"ferryGold",1.975,2.048);
  }
  part("ferryGreen",verandaEdge,2.508,(verandaFront+verandaBack)/2,.111,.125,verandaBack-verandaFront);
  for(const v of [.027,3.28])beam("ferryGreen",[5.00,1.965,v],[4.40,2.588,v],.065);
  for(let i=0;i<10;i++)part(i%3?"honey":"ferryGrain",2.65+(i+.5)*.248,.006,1.65,.241,.021,3.31);
  const bench=find("ferry-porch-bench"),cu=bench.z-originZ,cv=originX-bench.x;
  for(const side of [-1,1]){
    for(const du of [-.17,.17])part("ferryGreen",cu+du,.218,cv+side*.585,.070,.434,.080);
    beam("ferryGreen",[cu+.160,.408,cv+side*.588],[cu+.204,.963,cv+side*.588],.054);
  }
  for(const du of [-.158,-.051,.056,.163])part("ferryOak",cu+du,.451,cv,.098,.054,bench.w);
  for(const y of [.68,.855])part("ferryOak",cu+.19,y,cv,.050,.13,bench.w);
  pendant(3.75,.86,2.72,2.30);
  return model;
}

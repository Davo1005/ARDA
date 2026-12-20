import {panel} from "../../depot/panel.js";

const black="rgBlack",ink="rgIndigo",sea="rgTeal",jade="rgMint",red="rgVermilion",
  copper="copper",brass="gold",gold="rgGold",fire="rgOrange",page="rgPaper",white="rgIvory";

// All ticket coordinates are in millimetres. Mirror the support on the far
// side so the swift travels to the reader's right from either pavement.
export function punchmark(m,x,z,side){
  const point=([u,v,h])=>[x+side*(1.3725+h*.001),1.07+v*.001,z+side*u*.001];
  const shell=panel(m,point,-1);
  // Keep the outline and all four corners of the old 25 mm copper plate.
  // A shallow bevel seats the paper inside the metal return.
  const ring=(w,h,d)=>[[-w,-h,d],[w,-h,d],[w,h,d],[-w,h,d]];
  const outer=ring(415,400,0),inner=ring(399,384,-4.8);
  for(let i=0;i<4;i++){
    const j=(i+1)%4;
    shell.patch(i===2?brass:copper,[outer[i],outer[j],inner[j],inner[i]]);
  }
  shell.patch(copper,inner);
  const p=panel(m,([u,v,k])=>point([u,v,-4.8+k*.22]),-1);
  const shape=(c,k,pts)=>p.patch(c,pts.map(([u,v])=>[u,v,k]));
  const rect=(c,k,u,v,w,h)=>p.rect(c,u,v,k,w,h);
  const disk=(c,k,u,v,r,n=12)=>p.disk(c,u,v,k,r,n);
  const line=(c,k,u,v,U,V,w)=>p.brace(c,u,v,U,V,w,k);
  function corners(c,k,u,v,w,h,b){
    shape(c,k,[[-w+b,-h],[w-b,-h],[w,-h+b],[w,h-b],[w-b,h],[-w+b,h],[-w,h-b],[-w,-h+b]]
      .map(([a,d])=>[u+a,v+d]));
  }
  function punch(u,v,r,k){
    disk(brass,k,u,v,r+2,8);
    disk(black,k+1,u,v+1,r,8);
    disk(copper,k+2,u,v-1,r*.72,8);
  }
  corners(black,1,0,-5,372,358,26);
  corners(page,2,0,0,366,352,27);
  corners(ink,3,0,65,343,263,16);
  corners(sea,4,0,77,327,213,12);
  for(const s of [-1,1]){
    for(const t of [-1,1]){
      disk(ink,1,s*371,t*357,13,8);
      disk(gold,2,s*371,t*357,8,8);
      line(copper,3,s*371-4,t*357-4,s*371+4,t*357+4,3);
    }
    // Thumb notches and a broken perforation above the transfer stub.
    disk(copper,4,s*367,-219,21);
    for(let i=1;i<8;i++)rect(brass,4,s*(i*44-13),-219,25,4);
    for(let i=0;i<4;i++)punch(s*(79+i*66),309,8,4);
  }
  // The relay's cancellation. Signal bands cut the sun below the wings.
  disk(fire,5,5,91,179,40);
  disk(gold,6,5,91,164,40);
  for(let j=0;j<4;j++){
    const y=158-53*j;
    rect(ink,7,0,y,622,32);
    rect(red,8,0,y+2,622,18);
  }
  for(const s of [-1,1]){
    shape(ink,9,[[s*322,98],[s*265,145],[s*200,98],[s*265,51]]);
    disk(page,10,s*265,98,31);
    disk(black,11,s*265,98,23);
    disk(red,12,s*265,98,12);
    line(gold,13,s*287,127,s*249,76,8);
  }
  // Two wings break out of the cancellation. Die cuts in the longer
  // primaries pick up dark copper from the plate behind the paper.
  shape(ink,9,[[-56,70],[48,204],[215,260],[120,96],[33,60]]);
  shape(jade,10,[[-46,74],[54,196],[199,248],[115,99],[31,71]]);
  line(sea,11,65,135,169,221,9);
  shape(black,10,[[-232,41],[18,73],[75,15],[-112,-6]]);
  shape(black,10,[[-112,-6],[75,15],[-175,-70]]);
  shape(white,11,[[-211,38],[-5,55],[-51,16]]);
  shape(jade,11,[[-154,-53],[-44,37],[30,19]]);
  shape(ink,12,[[-136,9],[14,113],[134,133],[166,95],[83,10],[-12,-21]]);
  shape(page,13,[[-113,13],[19,108],[132,123],[152,96],[81,19],[-11,-8]]);
  shape(white,14,[[-95,20],[19,108],[137,127],[77,53]]);
  disk(page,15,131,107,37,20);
  shape(white,16,[[63,80],[105,127],[135,138],[148,122],[127,97]]);
  shape(fire,16,[[160,119],[214,95],[160,99]]);
  disk(black,17,140,113,9.5);
  disk(white,18,143,116,3.6,8);
  shape(ink,14,[[5,39],[-177,168],[-252,265],[-20,198],[61,104]]);
  shape(white,15,[[-3,38],[-157,171],[-230,250],[-25,189],[48,106]]);
  for(let i=0;i<4;i++){
    const u=-228+20*i,v=238-43*i;
    shape(i%2?page:white,16,[[u,v],[u+96,v-18],[12,68],[-37,52]]);
    line(sea,17,u+3,v-4,u+99,v-26,5);
    punch(u+51,v-23,7,18);
  }
  for(const [x,y] of [[-277,208],[236,197],[176,-40]]){
    shape(white,13,[[x-5,y],[x,y-19],[x+5,y],[x,y+19]]);
    shape(white,14,[[x-15,y],[x,y-4],[x+15,y],[x,y+4]]);
  }
  // The fine print follows a three-stop route from bound pages to the tram.
  rect(gold,5,0,-169,384,5);
  for(const x of [-70,70])for(const s of [-1,1])line(page,6,x+7,-169,x-3,-169+s*10,5);
  for(const s of [-1,0,1]){
    disk(s===0?gold:jade,6,s*136,-169,16,8);
    disk(ink,7,s*136,-169,7,8);
  }
  for(const s of [-1,1]){
    shape(page,6,[[-243,-155],[-243+s*33,-145],[-243+s*33,-174],[-243,-183]]);
    rect(gold,6,244+s*19,-183,7,9);
  }
  corners(gold,7,244,-157,32,20,6);
  for(const s of [-1,1])rect(ink,8,244+s*12,-153,18,15);
  for(const [i,c] of [sea,ink,red,gold].entries())rect(c,3,-105+i*70,-283,69,66);
  for(const s of [-1,1]){
    punch(s*198,-282,19,4);
    for(let i=0;i<6;i++)rect(ink,4,s*(240+17*i),-282,i%3===1?10:5,68);
  }
}

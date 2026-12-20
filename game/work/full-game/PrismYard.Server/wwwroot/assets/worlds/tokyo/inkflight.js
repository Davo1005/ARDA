import {panel} from "../../depot/panel.js";

// Woodblocks in the drying room. The little proofs and the long impression
// use the same cuts for the kingfisher, the sealed letter and the glass eye.
const night="postShadow", sea="postBlue", light="postClear", ivory="postIvory";
const gold="postGold", orange="postReject", red="wagasaRim", blue="wagasaPatchLight";
const ink="flRubber", paper="wagasaCream", clay="postWax", steel="wagasaScreenEdge";

function block(model,project,facing) {
  const p=panel(model,project,facing);
  function shape(c,z,...points) {
    p.patch(c,points.map(([x,y])=>[x,y,z]));
  }
  function line(c,z,w,...points) {
    for(let i=1;i<points.length;i++)p.brace(c,...points[i-1],...points[i],w,z);
  }
  return {...p,shape,line};
}

function letter({rect,shape,disk},x,y,w,z) {
  const h=w*.31, l=x-w/2, r=x+w/2;
  rect(ink,x,y,z,w*1.09,h*2.25);
  rect(paper,x,y,z+1,w,2*h);
  shape(ivory,z+2,[l,y-h],[x,y+h*.31],[r,y-h]);
  shape(clay,z+3,[l,y+h],[r,y+h],[x,y-h*.41]);
  shape(ivory,z+4,[l,y+h],[r,y+h],[x,y-h*.19]);
  disk(orange,x,y-h*.11,z+5,w*.107,10);
  disk(gold,x,y-h*.11,z+6,w*.05,4);
}

function sentry({shape,rect,disk},x,y,u,z) {
  const tip=x+u, base=x-u, top=y+.46*u;
  shape(ink,z,[base,y],[x,top],[tip,y],[x,y-.46*u]);
  shape(light,z+1,[x-.84*u,y],[x,top-.1*u],[x+.84*u,y],[x,y-.36*u]);
  disk(sea,x,y,z+2,u*.34,12);
  disk(night,x,y,z+3,u*.245,10);
  rect(light,x,y,z+4,.097*u,.38*u);
}

// A long beak, a white collar and a second blue flight feather visible
// beyond the raised wing. The beak ends at (226, 0), above the silk cord.
function kingfisher(p,z) {
  const {shape,disk,line}=p;
  const cut=(c,d,...pts)=>shape(c,z+d,...pts);
  cut(blue,0,[-69,22],[-3,180],[35,201],[35,19]);
  cut(sea,1,[-45,19],[15,140],[49,167],[31,27]);
  cut(night,1,[-109,-46],[-213,-97],[-143,-116],[-39,-67]);
  cut(light,2,[-114,-56],[-219,-82],[-161,-94]);
  cut(orange,2,[-121,-57],[37,32],[85,-40],[0,-98]);
  cut(red,3,[-121,-57],[-52,-65],[0,-98]);
  cut(paper,4,[-52,-65],[66,-27],[0,-98]);
  cut(ivory,5,[28,-33],[58,29],[86,-45],[54,-66]);
  cut(sea,6,[26,41],[74,89],[116,69],[137,13]);
  cut(light,7,[26,41],[74,89],[49,46]);
  cut(light,7,[74,89],[116,69],[100,64]);
  cut(night,8,[57,40],[116,69],[137,13],[100,-14]);
  cut(orange,9,[57,40],[106,0],[59,-28]);
  cut(ivory,10,[59,-28],[113,3],[86,-45]);
  cut(ink,10,[119,30],[226,0],[105,6]);
  cut(gold,11,[105,6],[226,0],[100,-5]);
  disk(gold,102,37,z+11,13,12);
  disk(ink,103,37,z+12,8.5,10);
  disk(ivory,106,40,z+13,3,6);
  cut(sea,12,[-119,-63],[-200,167],[-82,126],[38,11]);
  cut(light,13,[-200,167],[-82,126],[-42,86],[-116,109]);
  cut(blue,14,[-200,167],[-119,-63],[-92,10]);
  cut(night,15,[-185,137],[-101,3],[-149,70]);
  cut(light,16,[-119,-63],[-96,-11],[38,11]);
  for(let n=0;n<3;n++){
    const x=-128+31*n, y=83-17*n;
    line(ivory,z+17,7,[x,y],[x+32,y-41]);
  }
  line(gold,z+18,3,[214,1],[216,-53],[186,-81]);
  line(gold,z+18,3,[216,-53],[246,-81]);
  letter(p,216,-113,107,z+19);
}

function umbrella(p) {
  const {line,shape,disk}=p;
  line(gold,4,13,[4,116],[4,-148],[-16,-169],[-46,-157],[-51,-132]);
  const tips=[[-233,-14],[-175,26],[-92,37],[4,43],[100,37],[183,26],[241,-14]];
  const crown=[4,166];
  for(let i=0;i<6;i++){
    const a=tips[i],b=tips[i+1];
    shape(i%2?orange:red,5,crown,a,b);
    line(paper,6,5,a,b);
    line(gold,7,4,a,crown);
  }
  disk(ivory,4,166,8,12,8);
  letter(p,104,-76,128,9);
}

export function dryingProof(model,index,x,low,front,top) {
  // Keep the ink inside the existing tilted sheet, a little forward of
  // its higher bottom corner. Leave the brass clamp and paper edge bare.
  const mid=(2.43+low+.045)/2;
  const p=block(model,([u,v,d])=>{
    const y=mid+v*.001;
    const t=(y-low-.045)/(2.43-low-.045);
    return [x+u*.001,y,front+(top-front)*t-.0015-d*.00018];
  },-1);
  const {rect,disk,line,shape}=p;
  rect(index===3?sea:night,0,0,0,582,619);
  rect(index%2?orange:gold,-222,250,1,66,43);
  for(let j=0;j<=index;j++)rect(paper,211-29*j,250,2,17,31);
  const tide=index%2?gold:light;
  for(const s of [-1,1])line(tide,4,6,[s*243,-179],[s*243,-239],[s*142,-239]);
  if(index===0){
    shape(sea,2,[-50,15],[50,15],[174,-204],[-174,-204]);
    for(const s of [-1,1])line(light,3,4,[0,105],[s*189,-201]);
    sentry(p,0,108,186,5);
    letter(p,0,-107,203,10);
  }else if(index===1){
    disk(orange,0,50,2,153,20);
    for(let i=0;i<3;i++)rect(gold,-128+87*i,58-i*47,3,154,9);
    shape(blue,4,[-231,-134],[-112,72],[17,-134]);
    shape(sea,5,[-87,-134],[122,106],[227,-134]);
    letter(p,0,-87,223,7);
  }else if(index===2){
    disk(gold,20,10,1,185,24);
    kingfisher(p,2);
  }else if(index===3){
    for(let i=0;i<6;i++)line(light,2,6,[-176+i*73,197],[-201+i*73,151]);
    umbrella(p);
  }else{
    disk(gold,-69,55,2,129,18);
    shape(orange,3,[-203,-94],[-119,78],[-88,-94]);
    shape(red,4,[-71,-94],[69,103],[195,-94]);
    shape(ink,5,[-216,-165],[-216,-94],[218,-94],[173,-165]);
    letter(p,103,36,170,6);
    line(ivory,13,7,[-196,129],[-159,114],[-118,146]);
    line(paper,13,6,[-44,180],[-20,163],[32,190]);
  }
  rect(orange,0,-244,4,82,9);
}

// Below the paper windows the long block reads from the pilot's lamp on
// the left to a search beam on the right. Millimetres about the centre.
export function riverPrint(model,shop) {
  const middle=(shop.x0+shop.x1)/2;
  const project=([u,v,d])=>[middle-u*.001,1.292+v*.001,shop.z0+.1225+d*.00022];
  const p=block(model,project,1);
  const {rect,line,shape,disk}=p;
  // Overlap the broad sheets front to back. The window sill begins at 1.90 m.
  rect(night,0,0,2,5370,1046);
  rect(gold,0,0,1,5392,1066);
  rect(ink,0,0,0,5460,1120);
  for(const s of [-1,1]){
    rect(red,s*2693,0,4,53,1090);
    rect(paper,s*2696,0,5,11,1090);
    for(const t of [-1,1]){
      rect(gold,s*2693,535*t,6,95,51);
      disk(orange,s*2585,423*t,25,34,6);
      disk(gold,s*2585,423*t,26,16,4);
    }
    line(steel,3,7,[s*2440,432],[s*1960,432]);
    for(let i=0;i<4;i++)rect(gold,s*(2450-66*i),-438,8,38,12);
  }
  disk(orange,-324,16,3,450,36);
  disk(gold,-324,16,4,399,36);
  for(const [x,y,w] of [[-922,156,760],[-1017,192,342],[-587,60,350],[450,251,631],[320,278,282],[1273,172,512]]){
    rect(red,x,y,5,w,14);
  }
  for(const [x,r,y] of [[-1560,480,245],[-1011,511,331],[739,444,162],[1126,496,326],[1590,400,155],[2250,370,291]]){
    shape(sea,6,[x-r,-151],[x,y],[x+r,-151]);
    shape(blue,7,[x-r,-151],[x,y],[x-r*.27,-151]);
    for(const s of [-1,1])shape(paper,8,[x+s*r*.24,y-(y+151)*.24],[x,y],[x-18,y-57]);
  }
  rect(sea,0,-293,9,5170,327);
  for(const s of [-1,1]){
    for(let n=0;n<6;n++){
      const x=s*(351+385*n), y=-154-46*(n%3);
      line(blue,10,12,[x-146,y],[x+119,y]);
      line(ivory,11,7,[x-32,y-93],[x+167,y-93]);
      line(light,12,6,[x-160,y-152],[x-67,y-152]);
    }
  }
  // The sorting tower searches the water. Its three lamps also appear
  // as a broken reflection beyond the letter.
  shape(blue,13,[1649,234],[1741,113],[973,-307],[635,-246]);
  line(light,14,9,[1664,208],[625,-248]);
  line(light,14,7,[1695,120],[969,-303]);
  for(let i=0;i<3;i++)rect(light,826+53*i,-309-37*i,15,212-i*32,8);
  shape(ink,14,[1486,-176],[1678,217],[1916,217],[2095,-176]);
  shape(steel,15,[1538,-176],[1706,167],[1710,-176]);
  shape(sea,15,[1820,-176],[1809,200],[1871,184],[2014,-176]);
  for(const x of [1734,1808,1882])rect(orange,x,-78,16,24,86);
  line(steel,16,45,[1443,186],[1645,389],[1932,389],[2142,186]);
  sentry(p,1798,174,398,17);
  for(const s of [-1,1]){
    line(gold,22,14,[1798+s*414,243],[1798+s*414,117],[1798+s*363,72]);
  }
  // Low ferry, one seated courier and the raised signal lantern.
  shape(ink,14,[-2411,-89],[-1042,-89],[-1225,-279],[-2184,-279]);
  shape(red,15,[-2196,-264],[-2411,-89],[-1892,-218],[-1354,-264]);
  line(gold,16,24,[-2405,-89],[-1054,-89]);
  line(ink,15,27,[-2216,-88],[-2137,237],[-1414,237],[-1265,-88]);
  shape(red,16,[-2351,174],[-2135,319],[-1592,319],[-1323,174]);
  shape(orange,17,[-2351,174],[-2135,319],[-2177,174]);
  line(paper,17,15,[-2351,174],[-1323,174]);
  for(const x of [-2151,-2049,-1947])rect(gold,x,38,18,63,152);
  shape(blue,18,[-1758,-76],[-1688,87],[-1560,66],[-1491,-76]);
  shape(orange,19,[-1657,-76],[-1612,24],[-1563,8],[-1508,-76]);
  disk(paper,-1604,101,19,51,12);
  shape(gold,20,[-1744,119],[-1630,175],[-1481,119]);
  line(ivory,20,40,[-1581,40],[-1448,-12],[-1328,86]);
  line(ink,21,18,[-1447,-86],[-1201,306],[-1027,306]);
  line(clay,22,10,[-1329,90],[-1197,306],[-1027,306]);
  disk(paper,-1332,81,23,23,8);
  disk(ink,-1585,101,21,8,6);
  line(gold,22,10,[-1030,302],[-1030,169]);
  disk(orange,-1030,148,23,92,16);
  disk(ivory,-1030,148,24,57,14);
  for(const i of [-1,0,1])line(gold,25,11,[-908,150+i*53],[-819,150+i*96]);

  const bird=block(model,([u,v,d])=>project([u*2.23-42,v*2.23+5,d]),1);
  kingfisher(bird,26);
  for(const [x,y] of [[-745,331],[782,344],[655,392]]){
    line(ivory,17,10,[x-56,y+16],[x,y-7],[x+61,y+31]);
  }
}

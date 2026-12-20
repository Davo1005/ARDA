// The station porters fly their mail over the machine's cable checkpoint.
// Work in angular units with Y up. The photograph has a much denser vertical
// scale than the cylindrical projection. Draw through the join on both ends.
export function paintValley(ctx, width, height, slope) {
  const ratio = height * 2 * Math.PI / (width * slope);
  for (const origin of [0, width]) {
    ctx.save();
    ctx.translate(origin, height);
    ctx.scale(1, -ratio);
    viaduct(ctx);
    ctx.restore();
  }
}

function viaduct(c) {
  const iron="#494853", shade="#3c3b4b", stone="#96776b", sun="#e8aa78",
    steel="#6c6770", brass="#e2a054", bone="#ffe1a0", jade="#276776";
  const rect=(ink,x,y,w,h)=>{c.fillStyle=ink;c.fillRect(x,y,w,h);};
  function shape(ink,points) {
    c.fillStyle=ink;
    c.beginPath();
    for(const [x,y] of points)c.lineTo(x,y);
    c.closePath();
    c.fill();
  }
  function line(ink,weight,...points) {
    c.strokeStyle=ink;
    c.lineWidth=weight;
    c.beginPath();
    for(const [x,y] of points)c.lineTo(x,y);
    c.stroke();
  }
  function cable(ink,w,x,y,cx,cy,u,v) {
    c.beginPath();
    c.moveTo(x,y);
    c.quadraticCurveTo(cx,cy,u,v);
    c.strokeStyle=ink;
    c.lineWidth=w;
    c.stroke();
  }
  function disk(ink,x,y,r) {
    c.fillStyle=ink;
    c.beginPath();
    c.arc(x,y,r,0,Math.PI*2);
    c.fill();
  }

  // Roofs and cypresses of the lower workshops recede into the dust.
  c.globalAlpha=.78;
  for(let i=0;i<43;i++) {
    const x=-223+10.3*i, rise=Math.min(1,i/7,(42-i)/7);
    const h=(9+(i*13%19))*rise;
    if(h<1)continue;
    const w=8+i*3%6;
    rect(i%3?"#b18170":"#8d7470",x,0,w,h);
    rect("#715d61",x,0,w*.31,h);
    shape("#77575a",[[x-1,h],[x+3,h+3],[x+w-3,h+3],[x+w+1,h]]);
    line(sun,.8,[x+3,h+3],[x+w-3,h+3],[x+w+1,h]);
    for(let j=0;j<3;j++)rect((i+j)%4?steel:bone,x+3.5+j*2.5,h-4,1.15,2);
    if(i%4===2){
      const y=h+9;
      shape("#54585b",[[x-3,0],[x-4,y*.65],[x-1,y],[x+1,y*.6],[x+1,0]]);
    }
  }
  c.globalAlpha=.90;
  shape(iron,[[-222,-1],[-156,18],[-156,-1]]);
  shape(iron,[[156,-1],[156,18],[218,-1]]);
  // Cut the openings as negative space so the original valley shows through.
  for(let j=-6;j<6;j++) {
    const x=j*26;
    c.save();
    c.beginPath();
    c.rect(x,0,26,18);
    c.clip();
    c.fillStyle=stone;
    c.beginPath();
    c.moveTo(x,-1);
    c.lineTo(x+3,-1);
    c.lineTo(x+3,4);
    c.bezierCurveTo(x+3,17,x+23,17,x+23,4);
    c.lineTo(x+23,-1);
    c.lineTo(x+26,-1);
    c.lineTo(x+26,18);
    c.lineTo(x,18);
    c.closePath();
    c.fill();
    c.restore();
    rect(shade,x,0,1.5,16);
    rect(sun,x+2,0,.9,8);
    rect(steel,x-4,12,8,1.5);
    rect(sun,x-4,13.5,8,.6);
  }
  rect(shade,-158,16.6,316,2.2);
  rect(sun,-158,18.8,316,.8);
  for(let x=-155;x<156;x+=6)rect(shade,x,19,1,2.6);
  rect(iron,-155,21,310,.75);

  // The two dead ends still hang from the old traction poles.
  for(const x of [-139,-102,-65,74,111,148]) {
    rect(iron,x,19,1.6,21);
    rect(iron,x-3,37,8,1.3);
    line(iron,.8,[x,33],[x-3,37]);
    rect(sun,x+1,20,.6,19);
    if(x!==-65&&x!==148)cable(shade,.85,x,39,x+18,33,x+37,39);
  }
  cable(shade,1,-65,39,-48,38,-40,24);
  cable(shade,1,74,39,58,35,55,23);
  for(const [x,y] of [[-40,24],[55,23]])rect(brass,x-1,y-1.5,2,3);

  // Riveted gantry, four braced bays and a red iris under a steel hood.
  c.save();
  c.translate(34,0);
  for(const side of [-1,1]) {
    line(shade,3.5,[side*15,18],[side*6,68]);
    line(stone,1,[side*15+1.4,18],[side*6+1.4,68]);
    line(iron,.8,[side*6,72],[side*53,20]);
    line(iron,1,[side*9,74],[side*9,86]);
    disk("#eb7254",side*9,86,1.4);
    rect(shade,side*13-4,15,8,9);
  }
  for(let j=0;j<4;j++) {
    const y=23+10*j,w=13-j*1.8;
    rect(iron,-w,y,w*2,1.4);
    for(const s of [-1,1])line(iron,1.4,[s*w,y],[-s*(w-1.8),y+10]);
  }
  rect(shade,-14,61,28,4);
  rect(iron,-12,65,24,10);
  shape(shade,[[-18,77],[-11,81],[10,81],[17,77],[12,74],[-13,74]]);
  line(sun,1.25,[-17,77],[-11,81],[10,81],[16,77]);
  rect("#ce6049",-12,65,1.5,9);
  rect("#ce6049",10.5,65,1.5,9);
  shape("#ec6551",[[-10,70],[0,75],[10,70],[0,65]]);
  disk("#5c3d49",0,70,4);
  disk("#ffb079",0,70,2.3);
  disk("#ffecb1",.5,70.5,1.1);
  c.restore();

  // The kite is held at the western signal cabin. Two tails trail away
  // from the glass eye, with the same gold paper as the porters' letters.
  rect(iron,-112,20,17,10);
  rect(brass,-109,24,6,4);
  rect(bone,-106,24,1,4);
  shape(shade,[[-116,30],[-107,34],[-101,34],[-91,30]]);
  cable("#745657",.73,-104,32,-55,48,-34,96);
  c.save();
  c.translate(-34,96);
  c.rotate(-.32);
  cable(jade,1.9,0,-14,-8,-30,-19,-28);
  cable(jade,1.5,-19,-28,-30,-24,-35,-35);
  cable("#b85943",1.35,0,-14,-4,-35,-23,-36);
  shape(jade,[[0,13],[13,3],[0,-16],[-13,3]]);
  shape("#274656",[[0,13],[0,-16],[-13,3]]);
  line(brass,1.65,[0,13],[13,3],[0,-16],[-13,3],[0,13]);
  shape(bone,[[-10,5],[-3,3],[0,0],[4,4],[10,5],[3,-2],[0,-7],[-3,-2]]);
  disk(bone,0,7,1.6);
  c.restore();
  c.globalAlpha=.74;
  for(const [x,y,w] of [[-92,72,5],[-103,77,3.2],[-95,82,3.8],[-80,76,3]]) {
    line(iron,1,[x-w,y+1],[x-.5*w,y],[x,y-2],[x+.4*w,y],[x+w,y+.7]);
  }
}

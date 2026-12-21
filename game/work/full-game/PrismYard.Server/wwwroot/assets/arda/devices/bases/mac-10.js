import { face } from "../../../depot/geometry.js";
import { exterior, grip, shape } from "./exterior.js";
import { aperture, bevel, hood, mark, pin, sleeve, steel, stroke, top } from "./service-detail.js";

const art=exterior("mac-10",{
  ...steel, skinPanel:"#50565c", skinTrim:"#737c82", skinFront:"#37393e",
  graphite:"#222428", polymer:"#353233", polymerHighlight:"#55504c", polymerShade:"#201f20",
  metal:"#484f56", satin:"#697178", worn:"#899399", nickel:"#bbc1bf",
  gunmetal:"#343a41", blue:"#293137", darkBlue:"#1a2027", rubberLip:"#414246",
  fabricWebbing:"#806a45", weave:"#967e52", fabricThread:"#dabc85", fabricPiping:"#463721",
  fabricShadow:"#5d492e", brass:"#ae8653", brassEdge:"#d3b977", chalk:"#ece0c9"
});

// Two fine wire arms, with a separate shoulder web inside the return bend.
// The open slot is visible between the arms from the player's viewpoint.
for (const side of [-1,1]) {
  shape(art,[[-21.48,3.15],[-20.42,3.15],[-19.78,6.36],[-9.8,6.36],
    [-9.8,7.41],[-19.85,7.41],[-20.71,12.97],[-21.73,12.97],[-21.01,6.9]],
    .83,"gunmetal","metal",side*1.91);
  shape(art,[[-19.89,6.76],[-19.64,5.93],[-15.45,4.47],[-10.16,4.45],
    [-10.16,5.4],[-15.47,5.38]],.77,"metal","graphite",side*1.82);
  shape(art,[[-21.63,12.87],[-20.82,12.86],[-19.42,8.43],[-14.17,7.29],
    [-14.28,6.56],[-20.18,7.79]],.66,"blue","metal",side*1.83);
}
bevel(art,[[-22.03,2.91,4.13,2.24,.31],[-20.69,2.94,4.13,2.24,.3]],"inset");
bevel(art,[[-22.08,12.06,13.23,2.22,.27],[-21.83,11.91,13.42,2.41,.4],
  [-20.55,12.08,13.36,2.25,.31]],"inset","metal");
pin(art,2.38,-20.48,6.91,.52);
stroke(art,2.36,"brushed",.17,[[-19.77,7.16],[-12.96,7.16]]);

// Boxy folded shell with chamfered corners, raised upper channel and a
// stepped lower flange. The narrow bevels catch light as the view turns.
bevel(art,[[-12.29,3.91,11.82,2.49,.54],[-11.52,3.53,12.36,2.78,.51],
  [11.83,3.54,12.35,2.78,.51],[13.01,4.12,11.82,2.64,.4]]);
bevel(art,[[-12.63,4.12,11.93,2.67,.44],[-12.08,3.84,12.05,2.79,.46]],"inset","metal");
bevel(art,[[-11.68,3.21,5.71,2.9,.39],[10.37,3.22,5.71,2.9,.39],
  [12.78,4.13,5.7,2.79,.35]],"inset","graphite");
bevel(art,[[-12.12,11.81,12.69,2.66,.26],[11.77,11.82,12.69,2.66,.26]],"satin","inset");
for (const p of [-1,1]) {
  shape(art,[[-11.61,6.8],[-10.94,5.67],[10.72,5.67],[11.41,6.8]],
    .29,"inset","bevel",p*2.78);
}
stroke(art,2.88,"brushed",.09,[[-11.16,11.57],[11.87,11.57]]);
stroke(art,2.93,"seam",.18,[[-11.26,5.49],[11.48,5.49]]);
mark(art,2.81,"recess",[[.11,8],[.26,10.93],[9.46,10.93],[9.72,7.97]]);
mark(art,2.84,"metal",[[.65,8.27],[.64,10.61],[8.04,10.61],[8.41,8.28]]);
stroke(art,2.88,"bevel",.18,[[.77,10.44],[8.03,10.44]]);
stroke(art,2.89,"seam",.23,[[1.43,8.81],[8.02,8.81]]);
for (let i=0;i<3;i++) {
  const y=8.66+i*.78;
  stroke(art,2.84,"inset",.39,[[-9.54,y],[-4.75,y]]);
  stroke(art,2.87,"bevel",.11,[[-9.54,y+.19],[-4.84,y+.19]]);
}
for (const [z,y,r] of [[-10.33,4.66,.59],[-8.66,6.32,.35],[-3.78,4.71,.77],
  [3.63,4.46,.4],[9.84,4.61,.45],[11.46,8.69,.68]]) pin(art,3.08,z,y,r);
for (const side of [-1,1]) {
  shape(art,[[-6.43,3.56],[-6.36,4.15],[-3.77,5.09],[-3.58,4.33],
    [-5.87,3.41]],.4,"graphite","bevel",3.23*side);
}
stroke(art,3.33,"indicator",.26,[[-4.74,5.34],[-4.88,5.64]]);
stroke(art,3.31,"stamp",.24,[[-2.74,5.11],[-2.39,5.47]]);

// Broad stippled backstrap and a straight extended magazine.
grip(art,[[-8.45,-.97,3.39,2.26],[-8.07,-.98,3.55,2.46,"graphite"],
  [-7.63,-1.09,3.41,2.4,"inset"],[-.16,-.72,3.27,2.37],
  [1.84,-.54,3.09,2.31],[3.91,-.51,3.67,2.53,"graphite"]]);
mark(art,2.44,"polymerShade",[[-3.56,-7.01],[-3.04,1.07],[1.49,1.07],[1.05,-7.01]]);
for(let row=0;row<8;row++) {
  const y=-6.61+row*.93;
  for (let col=0;col<5;col++) {
    const z=-3.08+col*.81+row*.059+row%2*.16;
    mark(art,2.46,"polymerHighlight",[[z,y],[z+.24,y+.25],[z+.49,y],[z+.24,y-.26]]);
  }
}
pin(art,2.49,-1.01,-2.92,.45);
shape(art,[[-3.68,-8.14],[1.99,-8.1],[1.57,-16.84],[-4.13,-16.87]],4.02,"inset","graphite");
bevel(art,[[-4.41,-17.56,-16.36,2.24,.31],[1.79,-17.56,-16.36,2.24,.31]],"metal","inset");
for (const z of [-2.95,.97]) {
  stroke(art,2.05,"seam",.27,[[z,-8.54],[z-.33,-16.12]]);
  stroke(art,2.07,"bevel",.14,[[z+.24,-8.54],[z-.1,-16.12]]);
}
for(let i=0;i<4;i++) pin(art,2.1,-1.03-i*.07,-9.69-i*1.88,.28);
shape(art,[[1.84,-.94],[6.84,-.95],[7.54,-.33],[8.17,3.7],[9.15,3.74],
  [8.43,-.73],[7.21,-1.78],[1.77,-1.78]],1.67,"metal","graphite");
shape(art,[[3.84,3.56],[5.24,3.64],[4.66,1.61],[5.18,.76],[6.09,.31],
  [5.29,-.04],[4.21,.41],[3.61,1.47]],.92,"graphite","bevel");

// Woven front loop with individual stitches and a rolled lower edge.
bevel(art,[[9.77,1.95,4.46,1.69,.42],[12.28,1.86,4.69,1.86,.57]],"graphite","metal");
shape(art,[[10.47,2.78],[12.13,2.81],[12.36,-3.3],[13.64,-6.31],[13.37,-7.19],
  [12.76,-7.6],[11.47,-7.32],[10.12,-3.87],[10.01,-3.18]],2.31,"fabricWebbing","fabricPiping");
shape(art,[[12,2.61],[12.81,2.45],[14.18,-3.21],[14.23,-4.64],[13.57,-7.24],[12.89,-7.49],
  [13.62,-4.55],[13.55,-3.87]],2.07,"weave","fabricPiping");
stroke(art,1.18,"weave",.52,[[11.32,1.69],[11.43,-3.19],[12.79,-7.09]]);
for(let i=0;i<10;i++) {
  const y=1.81-i*.89, z=10.87+Math.max(0,i-5)*.29;
  stroke(art,1.21,"fabricThread",.08,[[z,y],[z+.04,y-.41]]);
}
pin(art,1.92,11.14,2.47,.41);

// Rear aperture, central paddle and raised sight guards.
top(art,12.71,"recess",[[-6.84,-.71],[5.94,-.71],[5.94,.71],[-6.84,.71]]);
for (const sign of [-1,1]) {
  top(art,12.73,"brushed",[[-6.84,sign*.69],[5.94,sign*.69],[5.94,sign*.86],[-6.84,sign*.86]]);
  shape(art,[[-11.77,12.19],[-11.39,15.71],[-10.71,16.28],[-9.68,16.23],
    [-8.44,12.61]],.36,"inset","metal",sign*1.98);
}
aperture(art,-10.31,14.7,1.43,.51,.83);
bevel(art,[[-11.09,12.51,13.81,1.22,.27],[-9.43,12.61,13.96,1.23,.28]],"graphite","metal");
bevel(art,[[.17,12.31,14.87,1.13,.47],[2.37,12.31,14.87,1.13,.47]],"inset","metal");
// The round, knurled paddle has a bevelled shoulder and a dark
// sighting groove. Sharing ring corners keeps the silhouette inexpensive.
const rim=[[14.09,1.66],[14.48,2.11],[15.42,2.11],[15.72,1.86]].map(([y,r])=>
  Array.from({length:20},(_,i)=>{
    const a=i*Math.PI/10, radius=r-(i%2?.09:0);
    return art.mesh.vertices.push([radius*Math.cos(a)*.008,y*.008,(1.23+radius*Math.sin(a))*.008])-1;
  }));
art.mesh.faces.push({material:"graphite",indices:rim[0]});
for(let i=0;i<20;i++){
  const j=(i+1)%20;
  for(let k=0;k<3;k++){
    const m=["blue",i%2?"gunmetal":"metal",i%2?"satin":"bevel"];
    art.mesh.faces.push({material:m[k],indices:[rim[k][i],rim[k+1][i],rim[k+1][j],rim[k][j]]});
  }
}
art.mesh.faces.push({material:"graphite",indices:[...rim[3]].reverse()});
top(art,15.751,"recess",[[-.53,-.48],[2.99,-.48],[2.99,.48],[-.53,.48]]);
for(const s of [-1,1])
  top(art,15.769,"brushed",[[-.37,s*.5],[2.83,s*.5],[2.77,s*.64],[-.29,s*.64]]);
hood(art,10.94,16.31);
sleeve(art,9.31,[[12.73,1.84],[13.65,1.84],[13.82,1.21],[14.51,1.21],
  [14.67,1.61],[17.83,1.61,"bevel"],[18,1.33]],"metal","seam",12);
for(const z of [14.49,15.17,15.85,16.53,17.21]) {
  sleeve(art,9.31,[[z,1.68],[z+.28,1.68]],"inset","graphite",12);
}

// Rolled steel edges catch warm reflected light on the wire frame.
// The return stays open with no web obscuring the rear of the receiver.
for(const side of [-1,1]){
  const x=side*1.91;
  top(art,7.448,"bevel",[[-19.56,x-.24],[-12.8,x-.24],[-12.76,x+.16],[-19.61,x+.1]]);
  top(art,7.46,"nickel",[[-17.63,x-.25],[-14.97,x-.25],[-14.71,x-.14],[-17.49,x-.16]]);
  top(art,13.431,"satin",[[-21.72,side*.94],[-20.86,side*.94],[-20.79,side*1.75],[-21.65,side*1.78]]);
  top(art,13.446,"gunmetal",[[-21.44,side*1.07],[-20.99,side*1.07],[-20.96,side*1.62],[-21.41,side*1.6]]);
  shape(art,[[-21.48,11.69],[-21.63,12.14],[-20.52,12.56],[-20.13,11.69],
    [-20.34,11.03],[-21.39,11.01]],1.05,"graphite","gunmetal",x);
  shape(art,[[-14.64,4.25],[-12.18,4.23],[-12.18,7.59],[-14.5,7.59],
    [-14.76,7.16]],1.15,"blue","metal",x);
}
stroke(art,2.364,"satin",.12,[[-21.41,12.04],[-20.72,7.61]]);
stroke(art,2.364,"bevel",.124,[[-21.12,3.73],[-20.55,6.48]]);
stroke(art,2.229,"satin",.115,[[-19.13,5.89],[-15.47,4.73],[-14.68,4.71]]);
stroke(art,2.359,"darkBlue",.29,[[-19.53,6.68],[-14.76,6.68]]);
stroke(art,2.362,"nickel",.085,[[-19.48,7.33],[-18.08,7.33]]);
pin(art,2.492,-20.91,11.78,.45);
pin(art,2.511,-13.54,5.94,.71);
function rear(z,material,points){
  face(art.mesh,material,points.map(([x,y])=>[x*.008,y*.008,z*.008]));
}
function disk(z,x,y,r,material){
  rear(z,material,Array.from({length:12},(_,i)=>
    [x+r*Math.cos(i*Math.PI/6),y+r*Math.sin(i*Math.PI/6)]));
}
for(const [z,y] of [[-22.108,12.67],[-22.061,3.56]]){
  rear(z,"rubber",[[-1.85,y-.37],[1.85,y-.37],[1.83,y+.37],[-1.82,y+.37]]);
  for(let j=-3;j<=3;j++){
    const x=j*.51;
    rear(z-.013,"rubberLip",[[x-.14,y-.29],[x+.06,y-.29],[x+.15,y+.31],[x-.06,y+.31]]);
  }
}
// Stamped rectangular end plate. The pivot and two small lower rivets
// sit within a dark recess, framed by the narrow polished return.
rear(-12.655,"satin",[[-2.27,5.09],[-1.83,4.63],[1.89,4.63],[2.31,5.09],
  [2.31,10.94],[1.98,11.43],[-2,11.43],[-2.27,11.08]]);
rear(-12.676,"blue",[[-2.09,5.13],[-1.74,4.81],[1.83,4.81],[2.12,5.15],
  [2.12,10.82],[1.87,11.23],[-1.91,11.23],[-2.09,10.99]]);
rear(-12.69,"gunmetal",[[-1.87,8.09],[1.89,8.09],[1.88,10.46],[1.49,10.97],
  [-1.51,10.97],[-1.86,10.52]]);
for(const [z,r,m] of [[-12.73,1.18,"graphite"],[-12.75,1.04,"bevel"],[-12.78,.89,"seam"],
  [-12.8,.68,"satin"],[-12.82,.49,"metal"]])
  disk(z,0,9.53,r,m);
rear(-12.841,"seam",[[-.42,9.66],[.38,9.2],[.47,9.43],[-.41,9.88]]);
for(const x of [-1.49,1.49]){
  disk(-12.706,x,10.33,.32,"seam");
  disk(-12.724,x,10.33,.21,"brushed");
  disk(-12.706,x,5.62,.36,"seam");
  disk(-12.724,x,5.62,.23,"metal");
}
for(let i=0;i<4;i++){
  const y=6.32+i*.42;
  rear(-12.735,"darkBlue",[[-1.1,y],[1.11,y],[1.11,y+.22],[-1.1,y+.22]]);
  rear(-12.756,"metal",[[-1.05,y+.23],[1.04,y+.23],[1.04,y+.34],[-1.05,y+.34]]);
}
const arc=(i,r)=>[r*Math.cos((i+.5)*Math.PI/8),14.7+r*Math.sin((i+.5)*Math.PI/8)];
for(let i=0;i<16;i++){
  rear(-10.759,i<7?"nickel":"gunmetal",[arc(i,1.43),arc(i,1.28),arc(i+1,1.28),arc(i+1,1.43)]);
}
for(const side of [-1,1]){
  rear(-11.472,"satin",[[side*1.82,14.92],[side*2.12,14.93],[side*2.13,15.71],[side*1.83,15.71]]);
  rear(-11.49,"chalk",[[side*1.88,15.19],[side*2.1,15.19],[side*2.12,15.6],[side*1.89,15.59]]);
  top(art,12.746,"gunmetal",[[-6.91,side*1.34],[8.11,side*1.34],[7.71,side*2.19],[-6.92,side*2.16]]);
  top(art,12.76,"satin",[[-7.64,side*1.36],[8.66,side*1.35],[8.21,side*1.52],[-7.72,side*1.47]]);
  top(art,12.767,"brushed",[[-7.58,side*2.08],[-2.31,side*2.06],[-2.67,side*2.19],[-7.41,side*2.23]]);
}
disk(-11.121,0,13.24,.45,"graphite");
disk(-11.138,0,13.24,.29,"bevel");
rear(10.641,"chalk",[[-.15,15.06],[.16,15.06],[.16,15.47],[-.16,15.47]]);
pin(art,2.192,-10.11,13.61,.39);
stroke(art,2.22,"satin",.147,[[-11.47,12.9],[-11.15,15.55],[-10.66,16.02]]);
// Silver edge along the rolled seam, darkened steel below. The long
// central cheeks remain free for each of the illustrated finishes.
stroke(art,2.883,"darkBlue",.3,[[-11.09,11.27],[-4.65,11.28],[10.93,11.29]]);
stroke(art,2.918,"nickel",.08,[[-10.91,11.63],[-8.41,11.65],[-6.26,11.64]]);
stroke(art,2.928,"metal",.15,[[-10.52,7.19],[-3.18,7.19],[-2.41,7.55]]);
stroke(art,2.941,"satin",.11,[[-10.32,5.89],[-5.43,5.91],[9.32,5.93]]);
stroke(art,2.912,"brushed",.116,[[-.08,10.89],[-.14,7.75],[9.69,7.75]]);
stroke(art,2.912,"satin",.32,[[.93,9.53],[7.51,9.52]]);
stroke(art,2.925,"nickel",.1,[[1.86,10.58],[6.18,10.56]]);
for(const z of [6.63,7.01,7.39,7.78])
  stroke(art,2.932,"gunmetal",.144,[[z,9.14],[z+.11,10.31]]);
for(const [z,w] of [[-4.1,.18],[-3.71,.24],[-3.31,.38],[-2.75,.14],[-2.37,.27],[-1.9,.29]])
  mark(art,2.912,"brushed",[[z,8.43],[z+w,8.43],[z+w,8.93],[z,8.93]]);
for(const z of [-6.09,-5.72,-5.35,-4.98])
  stroke(art,3.452,"metal",.14,[[z,3.63+(z+6.09)*.42],[z+.11,4.04+(z+6.09)*.43]]);
// Warm woven lanyard with two folded plies, a brass grommet and stitches.
stroke(art,1.204,"fabricShadow",.28,[[10.4,1.82],[10.22,-3.18],[11.78,-7.03]]);
stroke(art,1.215,"weave",.21,[[11.94,1.54],[12.04,-3.12],[13.29,-6.48]]);
stroke(art,1.078,"fabricThread",.096,[[12.87,1.51],[14,-3.54],[13.93,-4.64],[13.41,-6.82]]);
for(let i=0;i<9;i++){
  const y=1.61-i*.89,z=11.62+Math.max(0,i-5)*.33;
  stroke(art,1.239,"fabricThread",.101,[[z,y],[z+.08,y-.42]]);
}
for(const [x,r,m] of [[2.059,.53,"brass"],[2.071,.39,"brassEdge"],[2.087,.29,"seam"]])
  mark(art,x,m,Array.from({length:10},(_,i)=>[11.14+r*Math.cos(i*Math.PI/5),2.47+r*Math.sin(i*Math.PI/5)]));
stroke(art,2.529,"polymerHighlight",.129,[[-3.6,-7.12],[-3.08,1.22],[1.56,1.24],[1.21,-7.13],[-3.6,-7.12]]);
stroke(art,2.533,"polymerShade",.19,[[-3.59,-7.53],[1.19,-7.55]]);
stroke(art,2.078,"gunmetal",.19,[[-2.24,-8.73],[-2.55,-16.18]]);
stroke(art,2.281,"satin",.15,[[-4.19,-16.95],[1.47,-16.96]]);
stroke(art,.873,"satin",.11,[[2.72,-1.56],[7.11,-1.54],[8.19,-.63],[8.72,3.06]]);

// A pair of scalloped shoulders flanks the recessed centre of the round
// paddle. The matte centre stays darker than the worn outer edge.
for(const s of [-1,1]){
  const profile=[];
  for(let i=2;i<=8;i++){
    const a=Math.PI*i/10;
    profile.push([1.23+1.81*Math.cos(a),s*1.81*Math.sin(a)]);
  }
  profile.push([-.26,s*.68],[2.72,s*.68]);
  const edge=(y,i)=>[profile[i][1]*.008,y*.008,profile[i][0]*.008];
  for(let i=0;i<profile.length;i++){
    const j=(i+1)%profile.length;
    face(art.mesh,i===8?"graphite":"metal",[edge(15.7,i),edge(15.7,j),edge(15.96,j),edge(15.96,i)]);
  }
  top(art,15.96,"gunmetal",profile);
  top(art,15.978,"bevel",[[-.21,s*.74],[2.63,s*.74],[2.47,s*.88],[-.07,s*.88]]);
}
for(const s of [-1,1]){
  // Highlights run down the camera-facing return of the shoulder wire.
  const p=(x,y)=>[s*x*.008,y*.008,(-21.06-(y-6.9)*.72/6.07)*.008];
  face(art.mesh,"satin",[p(1.62,7.09),p(1.79,7.09),p(1.79,11.52),p(1.62,11.52)]);
  face(art.mesh,"blue",[p(1.95,7.62),p(2.23,7.62),p(2.23,11.37),p(1.95,11.37)]);
  rear(-12.762,"metal",[[s*1.71,7.61],[s*1.89,7.61],[s*1.86,9.78],[s*1.7,9.62]]);
  rear(-12.773,"brushed",[[s*.77,11.08],[s*1.73,11.08],[s*1.8,11.19],[s*.82,11.19]]);
}
stroke(art,2.367,"satin",.117,[[-21.01,3.67],[-20.68,5.42],[-20.55,6.37]]);
stroke(art,2.84,"blue",.136,[[-9.61,8.27],[-4.64,8.27],[-4.42,8.65]]);
stroke(art,2.988,"nickel",.1,[[-8.1,6.61],[-6.39,6.58],[-4.12,6.57]]);
stroke(art,2.254,"gunmetal",.24,[[-4.07,-16.93],[1.14,-16.96]]);
for(let i=0;i<7;i++){
  const y=-6.21+i*.92,z=-3.34+i*.067;
  stroke(art,2.536,"inset",.13,[[z,y],[z+.21,y+.14]]);
}

export default art;

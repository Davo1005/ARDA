import { exterior, grip, shape } from "./exterior.js";
import { aperture, bevel, hood, mark, pin, sleeve, steel, stroke, top } from "./service-detail.js";

const art=exterior("mac-10",{
  ...steel, skinPanel:"#42474c", skinTrim:"#606569", skinFront:"#37393e",
  graphite:"#28282b", polymer:"#2c2a2a", polymerHighlight:"#47423e", polymerShade:"#201f20",
  fabricWebbing:"#584938", weave:"#6b5b42", fabricThread:"#d7b67b", fabricPiping:"#322920"
});

// Two fine wire arms, with a separate shoulder web inside the return bend.
// The open slot is visible between the arms from the player's viewpoint.
for (const side of [-1,1]) {
  shape(art,[[-21.48,3.15],[-20.42,3.15],[-19.78,6.36],[-9.8,6.36],
    [-9.8,7.41],[-19.85,7.41],[-20.71,12.97],[-21.73,12.97],[-21.01,6.9]],
    .83,"metal","bevel",side*1.91);
  shape(art,[[-19.89,6.76],[-19.64,5.93],[-15.45,4.47],[-10.16,4.45],
    [-10.16,5.4],[-15.47,5.38]],.77,"metal","inset",side*1.82);
  shape(art,[[-21.63,12.87],[-20.82,12.86],[-19.42,8.43],[-14.17,7.29],
    [-14.28,6.56],[-20.18,7.79]],.66,"inset","metal",side*1.83);
}
bevel(art,[[-22.03,2.91,4.13,2.24,.31],[-20.69,2.94,4.13,2.24,.3]],"inset");
bevel(art,[[-22.01,12.09,13.36,2.25,.3],[-20.55,12.08,13.36,2.25,.31]],"inset");
pin(art,2.38,-20.48,6.91,.52);
stroke(art,2.36,"brushed",.17,[[-19.77,7.16],[-12.96,7.16]]);

// Boxy folded shell with chamfered corners, raised upper channel and a
// stepped lower flange. The narrow bevels catch light as the view turns.
bevel(art,[[-12.29,3.91,11.82,2.49,.54],[-11.52,3.53,12.36,2.78,.51],
  [11.83,3.54,12.35,2.78,.51],[13.01,4.12,11.82,2.64,.4]]);
bevel(art,[[-12.63,4.12,11.93,2.67,.44],[-12.08,3.84,12.05,2.79,.46]],"inset","metal");
bevel(art,[[-11.68,3.21,5.71,2.9,.39],[10.37,3.22,5.71,2.9,.39],
  [12.78,4.13,5.7,2.79,.35]],"inset","graphite");
bevel(art,[[-12.12,11.81,12.69,2.66,.26],[11.77,11.82,12.69,2.66,.26]],"metal","inset");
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
shape(art,[[10.47,2.78],[12.13,2.81],[12.46,-3.39],[13.52,-6.66],[13.01,-7.58],
  [11.56,-7.31],[10.05,-3.18]],2.31,"fabricWebbing","fabricPiping");
shape(art,[[12,2.61],[12.81,2.45],[14.15,-3.71],[13.34,-7.56],[12.88,-7.21],
  [13.49,-3.71]],2.07,"weave","fabricPiping");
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
aperture(art,-10.31,14.61,1.33,.66,.83);
bevel(art,[[-11.09,12.51,13.81,1.22,.27],[-9.43,12.61,13.96,1.23,.28]],"graphite","metal");
bevel(art,[[.17,12.31,14.87,1.13,.47],[2.37,12.31,14.87,1.13,.47]],"inset","metal");
bevel(art,[[-.93,14.38,15.52,1.47,.34],[-.23,14.44,15.74,1.98,.41],
  [2.79,14.44,15.74,1.98,.41],[3.42,14.38,15.52,1.47,.34]],"metal","graphite");
for(let i=0;i<4;i++) {
  const z=-.04+i*.76;
  top(art,15.76,"bevel",[[z,-1.36],[z+.16,-1.36],[z+.16,1.36],[z,1.36]]);
  stroke(art,2,"seam",.18,[[z,14.7],[z+.1,15.37]]);
}
hood(art,10.94,16.31);
sleeve(art,9.31,[[12.73,1.84],[13.65,1.84],[13.82,1.21],[14.51,1.21],
  [14.67,1.61],[17.83,1.61,"bevel"],[18,1.33]],"metal","seam",12);
for(const z of [14.49,15.17,15.85,16.53,17.21]) {
  sleeve(art,9.31,[[z,1.68],[z+.28,1.68]],"inset","graphite",12);
}
export default art;

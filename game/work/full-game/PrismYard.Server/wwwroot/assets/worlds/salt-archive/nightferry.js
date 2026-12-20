import {panel} from "../../depot/panel.js";

const night="bfNight",sky="bfBlue",ridge="bfSlate",lake="bfWater",surf="bfMint";
const ice="bfIce",paper="bfSalt",fold="bfFold",rust="bfClay",red="bfFlare",sun="bfSun",shade="bfWine";

// Two pinned prints from the same ledger. Read from the south aisle, then
// round the keeper's post. Each image is in millimetres from its centre.
function crossing(p,landed){
  const shape=(mat,d,...points)=>p.patch(mat,points.map(([x,y])=>[x,y,d]));
  p.rect(night,0,0,0,1980,1200);
  p.rect(sun,0,0,1,1934,1158);
  p.rect(sky,0,0,2,1918,1142);
  const light=landed ? 495 : -505;
  p.disk(landed ? fold : sun,light,172,3,304,24);
  for(const [x,y,r] of [[-831,346,16],[-279,438,13],[69,389,9],[246,501,11],[846,462,14]]){
    shape(ice,4,[x-r,y],[x,y+2*r],[x+r,y],[x,y-2*r]);
  }
  // On the far bank the scanner only reaches the other side of the ridge.
  const eye=landed ? -648 : 657;
  const edge=landed ? -949 : 294;
  shape(ridge,4,[eye-16,354],[eye+16,354],[eye+170,-97],[edge,-97]);
  for(const k of [-1,1]){
    p.brace(ice,eye-146,355,eye,355+66*k,13,5);
    p.brace(ice,eye,355+66*k,eye+146,355,13,5);
  }
  p.disk(night,eye,355,6,49,10);
  p.rect(ice,eye,355,7,17,63);
  for(const [x,h,w] of [[-729,197,230],[-408,48,248],[344,117,287],[659,223,300]]){
    shape(lake,4.6,[x-w,-110],[x,h],[x+w,-110]);
    shape(night,5.2,[x-42,-110],[x,h],[x+w,-110]);
    shape(paper,5.8,[x-w*.31,h-(h+110)*.31],[x,h],[x+w*.31,h-(h+110)*.31],[x,h-(h+110)*.19]);
  }
  p.rect(night,0,-338,5.45,1918,466);
  for(const [x,y,w] of [[-704,-163,460],[-819,-246,184],[-472,-346,375],[677,-195,485],[810,-288,225],[619,-404,372]]){
    p.rect(lake,x,y,6,w,12);
  }
  for(let i=0;i<4;i++)p.rect(i===0?fold:sun,light+(i%2?31:-39),-175-i*48,7,292-i*47,15);
  // The folds in the page become the sails and then the fox's ears.
  if(!landed){
    shape(fold,7,[-439,-93],[-82,373],[-99,-93]);
    shape(paper,8,[-439,-93],[-82,373],[-227,-93]);
    shape(rust,7,[-56,447],[281,-64],[-56,-85]);
    shape(red,8,[-56,447],[281,-64],[139,-21]);
    shape(sun,9,[-56,447],[162,115],[12,142]);
    p.rect(paper,-71,168,8,10,560);
    shape(red,8,[-74,456],[-259,518],[-181,460],[-222,413]);
    shape(shade,8,[-595,-123],[-311,-309],[267,-309],[482,-123]);
    shape(rust,9,[-595,-123],[-311,-309],[-16,-309]);
    shape(red,9,[-18,-309],[267,-309],[482,-123]);
    p.rect(fold,-56,-130,10,1078,18);
    // The keeper carries one lit cell, clear of the folded sail.
    p.brace(sun,350,-118,350,127,12,7);
    p.brace(sun,350,120,488,120,11,7);
    p.rect(fold,455,89,8,9,68);
    shape(red,8,[391,53],[517,53],[500,-55],[408,-55]);
    shape(sun,9,[391,53],[455,91],[517,53]);
    shape(paper,9,[421,34],[486,34],[478,-35],[435,-35]);
  }else{
    // A courier unfolds the log at the waterline. The two paper cheeks
    // meet at the same red crease as the sail on the outbound print.
    shape(rust,6,[-404,444],[-30,269],[-308,-67]);
    shape(rust,6,[395,444],[49,269],[303,-67]);
    shape(shade,7,[-365,370],[-196,227],[-310,87]);
    shape(shade,7,[358,370],[187,227],[307,87]);
    shape(red,8,[-375,64],[-146,304],[145,304],[375,64],[0,-242]);
    shape(rust,9,[-146,304],[145,304],[0,-195]);
    for(const k of [-1,1]){
      shape(paper,9.4,[k*389,78],[k*126,-4],[0,-233],[k*283,-103]);
      shape(night,10,[k*247,110],[k*77,58],[k*131,23],[k*176,38]);
      p.rect(ice,k*145,52,11,10,26);
      shape(fold,8,[k*506,-193],[0,-290],[0,-434],[k*372,-334]);
      shape(paper,9,[k*506,-193],[k*139,-172],[0,-264],[0,-302]);
      p.brace(shade,k*271,-208,k*78,-248,10,10);
    }
    shape(night,10,[-62,-121],[62,-121],[0,-186]);
    p.rect(rust,0,-356,10,21,158);
  }
  // A continuous thread joins the two scenes at the lantern.
  const line=landed ? [[-879,-420],[-652,-478],[-298,-407],[-12,-458],[395,-431],[874,-508]]
                    : [[-866,-441],[-487,-500],[-174,-383],[101,-470],[464,-403],[877,-464]];
  for(let i=1;i<line.length;i++)p.brace(sun,...line[i-1],...line[i],10,10);
  for(const [x,y] of line.slice(1,-1))shape(red,11,[x-27,y],[x,y+27],[x+27,y],[x,y-27]);
  for(const k of [-1,1])for(const j of [-1,1])p.rect(paper,k*943,j*553,9,16,16);
}

export function nightFerry(m,b){
  for(const side of [-1,1]){
    // Behind each page the drawer handles reach .487. Leave the reader,
    // the post and the two outside columns uncovered. The last ink layer
    // sits at .4989, inside the original .5 half-depth.
    const centre=side>0 ? -.85/8 : 0;
    const print=panel(m,([u,v,h])=>[centre-side*u/(1000*b.w),.508+v/(1000*b.h),side*(.489+h*.0009)],-1);
    crossing(print,side>0);
  }
}

import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const blue="seedCobalt",milk="seedPorcelain",sky="seedSlip",ink="flRubber";
const red="seedFault",gold="seedLacquer",clay="seedClay",leaf="seedLeaf",lime="seedVein";

// The two vessels use all three coordinates. The kiln painters trace the
// same fork in elevation so the chip still lines up with the left diamond.
const crack=[[0,.219,.34],[-.031,.166,.323],[.021,.129,.288],[-.015,.084,.234],[-.109,.154,.281]];
export const fracture=[[0,1],[1,2],[2,3],[1,4]].map(([a,b])=>[crack[a],crack[b]]);

function tile(p){
  p.rect(ink,0,0,.326,.974,1.048);
  p.rect(sky,0,0,.329,.926,1);
  p.rect(blue,0,0,.331,.89,.964);
  p.band(sky,0,0,.397,.41,.332,.334,32);
  p.disk(ink,0,0,.334,.396,32);
  for(const x of [-.386,.386]){
    for(const y of [-.407,.407])p.disk(milk,x,y,.335,.038,4);
  }
}

function bowl(p,growing){
  const line=growing?gold:clay;
  p.rect(blue,0,-.284,.337,.338,.055);
  p.patch(sky,[[-.28,-.17,.34],[.28,-.17,.34],[.165,-.257,.34],[-.165,-.257,.34]]);
  p.patch(milk,[[-.354,.022,.341],[.354,.022,.341],[.28,-.17,.341],[-.28,-.17,.341]]);
  for(const s of [-1,1]){
    p.rect(blue,s*.232,.002,.344,.24,.045);
    p.brace(blue,s*.123,.005,0,-.068,.044,.345);
    p.disk(blue,s*.137,-.113,.346,.038,4);
    if(!growing){
      p.brace(red,s*.083,.29,-s*.083,.124,.046,.35);
      p.rect("flSteel",s*.293,.204,.345,.163,.051);
      p.rect("flSteel",s*.232,.134,.346,.041,.11);
    }
  }
  for(const [[x,y],[u,v]] of fracture){
    p.brace(line,x*1.07,y*1.13-.304,u*1.07,v*1.13-.304,.027,.35);
    p.disk(line,x*1.07,y*1.13-.304,.351,.014,8);
  }
  if(!growing)return;
  for(const [u,v] of [[-.263,.117],[.261,.136],[-.119,.275],[.151,.235],[.022,.349]]){
    const x=u*.52,y=v*.52;
    p.patch(lime,[[0,-.047,.354],[x-.052,y,.354],[u,v,.354]]);
    p.patch(leaf,[[0,-.047,.355],[x+.052,y,.355],[u,v,.355]]);
  }
}

function brush(p){
  // A loaded brush hangs over the open pot.
  p.brace(clay,.268,.319,-.116,.066,.081,.34);
  p.brace(gold,.27,.299,-.078,.073,.017,.342);
  p.brace(sky,.021,.157,-.084,.087,.103,.344);
  p.patch(milk,[[-.055,.043,.346],[-.112,.13,.346],[-.209,.084,.346],[-.221,-.036,.346]]);
  p.patch(gold,[[-.221,-.036,.347],[-.209,.084,.347],[-.125,.028,.347]]);
  p.disk(gold,-.216,-.113,.35,.029,8);
  p.rect(milk,.068,-.209,.34,.345,.179);
  p.rect(sky,.068,-.176,.342,.399,.064);
  p.rect(gold,.068,-.13,.344,.37,.049);
  p.disk(blue,.068,-.222,.345,.057,4);
}

function bird(p){
  // The growers' seed carrier, cut from ivory and blue slip.
  p.patch(sky,[[-.331,.163,.339],[-.078,.058,.339],[-.164,-.052,.339]]);
  p.patch(milk,[[-.238,.074,.341],[.167,.118,.341],[.113,-.047,.341],[-.009,-.096,.341]]);
  p.disk(milk,.138,.128,.344,.105,12);
  p.disk(ink,.17,.147,.346,.021,8);
  p.patch(gold,[[.222,.154,.343],[.349,.079,.343],[.222,.083,.343]]);
  p.patch(blue,[[.038,.064,.347],[-.08,.038,.347],[-.229,.302,.347],[-.022,.189,.347]]);
  p.brace(sky,-.076,.104,-.163,.228,.021,.349);
  for(const [x,y] of [[.296,.016],[.257,-.084],[.194,-.165]])p.disk(gold,x,y,.349,.03,6);
  p.brace(leaf,-.286,-.216,.117,-.306,.019,.34);
  for(const s of [-1,1]){
    p.patch(lime,[[-.094,-.257,.342],[-.095+s*.074,-.169,.342],[-.095+s*.154,-.137,.342]]);
  }
}

// One tile either side of each grille. Keep the full relief inside the
// existing 375 mm half-depth, facing out from both sides of the crossing.
export function kilnStory(growing){
  const m=mesh(growing?"seedling-growers":"seedling-sorter");
  for(const side of [-1,1]){
    for(const sign of [-1,1]){
      const p=panel(m,([u,v,d])=>[-side*(sign*1.087+u),.94+v,side*d],side);
      tile(p);
      if((sign>0)===growing)bowl(p,growing);
      else if(growing)bird(p);
      else brush(p);
    }
  }
  return m;
}

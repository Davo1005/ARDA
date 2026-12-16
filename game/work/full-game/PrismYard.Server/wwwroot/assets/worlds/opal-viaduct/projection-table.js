import {box,face,mesh,strut} from "../../depot/geometry.js";

// The native north-facing view just in front of the roof objective (20.96, 4, 22.81),
// rendered at 1000 × 640 and cropped to (60,45)–(945,485). Adjacent samples of one colour
// share a strip on the receiving plane, so parallax follows the table.
const palette=["#d9d1b1","#b4c1ba","#b6b6a5","#aeb6ae","#aeb0a4","#abafa7","#a5ada8","#a1aaa3","#9ea79c","#9da8a8","#a4a393","#99a6a7","#95a3a6","#90a0a5","#8c9a9c","#869598","#829699","#808e85","#818c82","#7a9089","#7a8a85","#748a88","#82897c","#778883","#7f7d70","#6c807a","#516f67","#48625b"];
const imageRows=[
  "gggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggg",
  "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee",
  "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd",
  "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd",
  "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd",
  "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd",
  "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd",
  "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd",
  "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc",
  "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc",
  "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "bb9bbb9bb9bbb9bbb9bbbbbbbbbb9b9bbbb9bb9bbb9bbbbbb9bbb9bb9bbbbbbbbbbbbb9bbbb9bb9bb9bbbbbbb9bb9bbb9bbbbbbbbbb9bb9bbbb9b9bb",
  "999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999",
  "999999999999999999999999999999999999999999999999999999999999999999999999999999999999999996200025999999999999999999999999",
  "666669666696666966669666966666696696666966666966669666696666966696966669669666696666696620000000056696669696666966966669",
  "666666666666666666666666666666666666666666666666666666666666666666666666666666666666666000000000002666666666666666666666",
  "666666666666666666666666666666666666666666666666666666666666666666666666666666666666660000000000000566666666666666666666",
  "666666666666666666666666666666666666666666666666666666666666666666666666666666666666650000000000000066666666666666666666",
  "666666666666666666666666666666666666666666666666666666666666666666666666666666666666600000000000000056666666666666666666",
  "555555555555555555555555555555555555555555555555555555555555555555555555555555555555500000000000000025555555555555555555",
  "555555555555555555555555555555555555555555555555555555555555555555555555555555555555500000000000000025555555555555555555",
  "555555555555555555555555555555555555555555555555555555555555555555555555555555555555500000000000000005555555555555555555",
  "444444444444444444444444444444444444444444444444444444444444444444444444444444444444400000000000000024444444444444444444",
  "444444444444444444444444444444444444444444444444444444444444444444444444444444444444400000000000000024444444444444444444",
  "jjjjpjjjjjjpjjjjjpjjjjjjpjjjjjpjjjjjnljjjjjpjjjjjnjjjjjjpjjjjjpjjjjjjpjjjjjpjjjjjnjjffaamaaaaamaaaaafpjjjjjpjjjjjlpjjjjj",
  "jjjjpnjjjjjqjjljjqkknkkkqjljjjpjljjjpnjjjjkpnjjjjpjjjjjjpjjjjjpjjjjjnpjjjjlpjjjjjpljhhhaoaaahaphhhihhqjjjjjpjjjjjppnnkkk",
  "44ihma22ea2m22iaaoaaoaaao4m222h2i222aaiaaaammaaa4hf22222p22222n22222miaaaami4222he8222a0a000mamaaama4p48h22i28f44fiifaaa",
  "224474224224224228228222828222424222444222244222244222228222227222227422224422224422222222224272224228224224224224444222",
  "oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo",
  "oooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooooo",
  "88888888888ennnnn888888888888888888888888888nnnnne88888888888888888888888888knnnnf88888888888888888888888888fnnnnh888888",
  "88888888888ennnnn888888888888888888888888888nnnnne88888888888888888888888888knnnnf88888888888888888888888888fnnnnh888888",
  "88888888888ennnnn88888888884444a848888888888nnnnne8888888887444a888888888888knnnnf88888888884448888888888888fnnnnh888888",
  "a2278888888ennnnn8888888842224aaa22488888888nnnnne888888842224aaa42488888888knnnnf888888884222aaa42488888888fnnnnh888888",
  "qi424888888ennnnn888888842aorrrqpi4248888888nnnnne88888842amqqqqqoa228888888knnnnf888888422aoqrrrph424888888fnnnnh888888",
  "omma2488888ennnnn88888844orrqpooomma22888888nnnnne8888842mpomoommoqpa2488888knnnnf88888a2amokllpqrrqa2488888fnnnnh888888",
  "omooi248888ennnnn88888aaqrrpmmooommmma288888nnnnne88888aoomomoommmooqa278888knnnnf88888aamnllllllqrrrm248888fnnnnh88888a",
  "omoomh24888ennnnn8888aeqrrommmooommmoma48888nnnnne888aapmmmomoommmoooqa28888knnnnf8888afklllllllllprrrm2a888fnnnnh8888ae",
  "omoommaa888ennnnn8884aqrrpmmmmooommmoomaa888nnnnne8844pommmomoommmoomoqaa888knnnnf8882ellllllllllllprrria888fnnnnh8882al",
  "mmoommmaa88ennnnn8842prrqmmmmmooommmoooha888nnnnne882mommmmomoommmommmoqa888knnnnf882allllllllllllllqrrra888fnnnnh8844jl",
  "mmmmmmmmaa8ennnnn882irrrmmmmmmmoommmooomaa88nnnnne84apmmmmmmmoommmmmmmmqoa88knnnnf842hllllllllllllllnrrrqa88fnnnnh882ell",
  "mmmmmmmoh28ennnnn84arrrommmmmmmmmmmmmmmmm448nnnnne82pmmmmmmmmoommmmmmmmmra48knnnnf82allllllllllljjfeekrrri28fnnnnh844fgj",
  "77777777724ennnnn82mrrq777777777777777777448nnnnne4ah7777777788877777777no28knnnnf42jllllllllf71111113qrrq27fnnnnh822111",
  "31111111132ennnnn42qrre111111111111111111128nnnnn82m111111111111111111111q44knnnnf2alllllje637bdefjjllprrra4fnnnnh44edb6",
  "33311111112annnnn4arrr111111111111111111112annnnna4k111111111111111111111pi4knnnne2hllgb31bgllllllllllnrrrp2fnnnnh2ellll",
  "33333333312annnnn2orrp1111111111111111111124nnnnnaid11111111111111111111dpp2hnnnna4f733bfllllllllllllllqrrr4ennnnh2hllll",
  "jeb33333332annnnn2qrrf1111111111111111111114nnnnnao3111111111111111111cllnrahnnnna21bglllllllllllllllllprrraennnnh4lllll",
  "lllljfd7633annnnnarrr61111111111111111111114nnnnnap11111111111111111cjllllqahnnnneellllllllllllllllllllpqqrmennnnhalllll",
  "lllllllllllannnnnirrr11111111111111111111114nnnnnhn111111111111111bjllllllqmhnnnnfjlllllllllllllllllllllqqqpennnnhflllll",
  "lllllllllllennnnnorrqjfedb731111111111111114nnnnnif33333331111119jllllllljpohnnnnfllllllllllllllllllllllqqqqennnnhjlllll",
  "lllllllllllhnnnnnprrqllllllllgeb631111111114nnnnnp811111111119fllllllllg71ephnnnnhllllllllllllllllllllllqqqqhnnnnhllllll",
  "36befjllllljnnnnnqrrqllllllllllllljec6311115nnnnnp61111113bgllllllllle311epqhnnnnhllllllllllllllllllllllpqqqnnnnnhllllll",
  "1111113667bennnnnqrrplllllllllllllllllljgec8nnnnnp73666ejlllllllllgb113ellpqknnnnhlllllllllljfee88776333iqqqnnnnnh88eeff",
  "111111111118nnnnnqrqh67bcefjllllllllllllllllnnnnnpjllllllllllllje3116fllllhpnnnnnkllllllje63111111111111epqqpnnnnf111111",
  "111111111117eeeeemimf11111111367cegjlllllllfeeeeefkllllllllfd63111bjlllllljaeeeeeelje85111111111111111118eaefeeeea311111",
  "gec763311118ffffhppqf1111111111111111369cegffffffpllllje93111113djlllllllllkhffff83111111111111111113365fnnkhffffe311111",
  "lllllllljjgjnnnnnqqqf11111111111111111111113nnnnnp311111111116fllllllllllllnnnnnn81111111588efhknpppqqqqpnnnnnnnnkee8753",
  "llllllllllllnnnnnqqqpgec73111111111111111113nnnnnp311111113cjlllllllllllljennnnnn81115enpqqqqqqqqqqqqqqqpnnnnnnnnnqqqqqq",
  "llllllllllllnnnnnqqqplllllljfeb6631111111113nnnnnp31116dglllllllllllllf8313nnnnnnfekpqqqqqqqqqqqqqqqqqqqpnnnnnnnnnqqqqqq",
  "pppppppppppppppppqqqpppppppppppppppljfeeeddepppppqejppppppppppppppppje8888epppppppqqqqqqqqqqqqqqqqqqqqqqppppppppppqqqqqq",
  "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq",
  "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq",
  "rrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrr",
  "rrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrrr",
  "qqqqqqqqqqqqqqqrrrqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqrrrrq",
  "hhhhhhhhhhhhhprrrnhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhpqrr",
  "hhhhhhhhhhiprrrphhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhkp",
  "hhhhhhhhhprrrphhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh"
];
const alphabet="0123456789abcdefghijklmnopqrstuv";
const x=20.96,z=22.42,tau=2*Math.PI;

export const projectionMaterials={
  opticWalnut:{color:"#72503b"},opticEndgrain:{color:"#916548"},
  opticOxide:{color:"#363e3b"},opticBrass:{color:"#cbac70"},opticDarkBrass:{color:"#96774b"},
  opticIvory:{color:"#e8dfbf"},opticBlack:{color:"#262e30"},opticMirror:{color:"#a9c6c0"},
  opticGlass:{color:"#7caca8"}
};
for(let i=0;i<palette.length;i++)projectionMaterials["arcadePixel"+i]={color:palette[i]};

// Each profile describes a hollow turned part. Keeping the inner bore open
// lets the north objective, diagonal mirror and down tube share one light path.
function spun(model,axis,ox,oy,oz,profile,materials){
  const sides=32;
  const point=(radius,t,i)=>{
    const a=tau*i/sides,c=radius*Math.cos(a),s=radius*Math.sin(a);
    return axis==="y"?[ox+c,oy+t,oz+s]:[ox+c,oy+s,oz+t];
  };
  for(let j=1;j<profile.length;j++)for(let i=0;i<sides;i++){
    const [r,t]=profile[j-1],[nr,nt]=profile[j];
    face(model,materials[j-1],[point(r,t,i),point(nr,nt,i),point(nr,nt,i+1),point(r,t,i+1)]);
  }
}

function glass(model,axis,ox,oy,oz,radius,sag){
  const at=(r,t,i)=>{
    const a=tau*i/32;
    return axis==="z"?[ox+r*Math.cos(a),oy+r*Math.sin(a),oz+t]:
      [ox+r*Math.cos(a),oy+t,oz+r*Math.sin(a)];
  };
  for(let i=0;i<32;i++){
    face(model,i>9&&i<15?"opticMirror":"opticGlass",[at(radius,0,i),at(radius,0,i+1),
      at(radius*.69,sag*.65,i+1),at(radius*.69,sag*.65,i)]);
    face(model,i>9&&i<14?"opal":"blueGlass",[at(radius*.69,sag*.65,i),at(radius*.69,sag*.65,i+1),at(0,sag,0)]);
  }
}

function lightHead(m){
  // The flashing surrounds the existing .40 m roof opening. The lens looks
  // north at the preserved arcade. Its first-surface mirror turns light down.
  for(const sign of [-1,1]){
    box(m,"copper",x+sign*.276,3.464,z,.154,.026,.704);
    box(m,"copper",x,3.464,z+sign*.276,.399,.026,.154);
    box(m,"opticOxide",x+sign*.246,3.796,z,.068,.684,.557);
    box(m,"opticDarkBrass",x+sign*.286,3.939,z,.024,.074,.465);
  }
  box(m,"opticOxide",x,3.816,z-.263,.427,.710,.042);
  box(m,"opticOxide",x,4.237,z,.595,.082,.672);
  box(m,"opticBrass",x,4.193,z+.301,.554,.018,.049);
  const a=[x-.183,3.806,z-.194],b=[x+.183,3.806,z-.194],
        c=[x+.183,4.194,z+.194],d=[x-.183,4.194,z+.194];
  face(m,"opticMirror",[a,b,c,d]);
  for(const [p,q] of [[a,b],[b,c],[c,d],[d,a]])strut(m,"opticDarkBrass",p,q,.018);
  for(const side of [-1,1])box(m,"opticBlack",x+side*.222,3.806,z+.25,.047,.71,.044);
  box(m,"opticBlack",x,3.626,z+.25,.421,.339,.044);
  spun(m,"z",x,4,z,[[.208,.219],[.227,.240],[.227,.303],[.244,.318],[.244,.352],
    [.200,.352],[.182,.326],[.181,.240]],["opticBlack","bronze","opticDarkBrass","opticBrass","opticBrass","opticOxide","opticBlack"]);
  glass(m,"z",x,4,z+.331,.183,.018);

  // The telescope is ribbed below the ceiling. A focusing sleeve, knurled
  // clamp and glass outlet can all be seen from beside the receiving table.
  spun(m,"y",x,0,z,[[.175,3.49],[.175,3.275],[.205,3.25],[.205,3.19],[.154,3.177],
    [.154,3.006],[.171,2.992],[.171,2.926],[.133,2.914],[.133,2.784],[.169,2.761],
    [.169,2.710],[.108,2.710],[.098,2.742],[.105,3.49]],
    ["opticOxide","opticDarkBrass","opticBrass","bronze","opticOxide","opticDarkBrass","opticBrass",
     "bronze","opticBlack","opticDarkBrass","opticBrass","opticDarkBrass","opticBlack","opticBlack"]);
  for(let i=0;i<16;i++){
    const a=i*tau/16;
    strut(m,"opticDarkBrass",[x+.171*Math.cos(a),2.936,z+.171*Math.sin(a)],
      [x+.171*Math.cos(a+.058),2.983,z+.171*Math.sin(a+.058)],.011);
  }
  strut(m,"bronze",[x+.145,3.013,z],[x+.257,3.013,z],.034);
  box(m,"opticDarkBrass",x+.268,3.013,z,.039,.092,.086);
  glass(m,"y",x,2.730,z,.105,-.013);
}

// A person in the east aisle faces west. Source left lies on their right
// (+Z), and source top lies at the low, near edge (+X): a 180° inversion.
const plane=(u,v,lift=0)=>[x+.783-1.566*v,.431+.523*v+lift,z+.712-1.424*u];
function patch(m,mat,u0,v0,u1,v1,lift){
  face(m,mat,[plane(u0,v0,lift),plane(u1,v0,lift),plane(u1,v1,lift),plane(u0,v1,lift)]);
}

function receivingTable(m){
  // Pegged trestles and two stretchers support a tilting ebonised platen.
  for(const sx of [-1,1]){
    const xx=x+sx*.585;
    box(m,"opticWalnut",xx,.051,z,.172,.102,1.396);
    for(const sz of [-1,1]){
      const zz=z+sz*.546;
      box(m,"opticWalnut",xx,.199,zz,.135,.256,.143);
      box(m,"opticEndgrain",xx,.102,zz,.151,.051,.151);
    }
    box(m,"opticEndgrain",xx,.325,z,.147,.080,1.374);
  }
  for(const sz of [-1,1]){
    const zz=z+sz*.546;
    box(m,"opticWalnut",x,.211,zz,1.38,.083,.079);
    box(m,"opticBrass",x+.682,.211,zz,.020,.036,.042);
    box(m,"opticBlack",x,.372,z+sz*.649,1.60,.051,.118);
    // Each raking side member ends on its own standards above the trestle.
    const u=sz===1?.055:.945;
    strut(m,"opticEndgrain",plane(u,0,-.055),plane(u,1,-.055),.080);
    for(const v of [.07,.50,.93]){
      const p=plane(u,v,-.055);
      box(m,"opticWalnut",p[0],(.390+p[1])/2,p[2],.076,p[1]-.390,.078);
    }
    strut(m,"bronze",plane(u,.15,-.055),plane(u,.84,-.15),.029);
  }
  patch(m,"opticIvory",0,0,1,1,0);
  for(const u of [0,1])strut(m,"opticWalnut",plane(u,.004,.001),plane(u,.996,.001),.039);
  for(const v of [0,1])strut(m,"opticEndgrain",plane(0,v,.001),plane(1,v,.001),.042);
  for(let i=0;i<2;i++)for(let j=0;j<2;j++){
    const u=i?.890:.014,v=j?.973:.012;
    patch(m,"opticBrass",u,v,u+.096,v+.014,.009);
    patch(m,"opticBrass",i?.973:.014,j?.901:.012,i?.986:.027,j?.988:.099,.009);
  }
  // The small edge scale and stops establish the screen's usable rectangle.
  for(let i=0;i<=18;i++){
    const u=.19+.62*i/18;
    patch(m,"opticDarkBrass",u,.017,u+.0025,i%3?.025:.033,.006);
  }
  for(let row=0;row<imageRows.length;row++){
    const pixels=imageRows[row];
    const colToU=col=>.041+.918*col/pixels.length;
    const rowToV=r=>.051+.898*r/imageRows.length;
    for(let start=0;start<pixels.length;){
      let end=start+1;
      while(end<pixels.length&&pixels[end]===pixels[start])end++;
      patch(m,"arcadePixel"+alphabet.indexOf(pixels[start]),colToU(start),rowToV(row),colToU(end),rowToV(row+1),.004);
      start=end;
    }
  }
}

export function buildProjectionTable(){
  const model=mesh("opal-camera-obscura-optics");
  lightHead(model);
  receivingTable(model);
  return model;
}

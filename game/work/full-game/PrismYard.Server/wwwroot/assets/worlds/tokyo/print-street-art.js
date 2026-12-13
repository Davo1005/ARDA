// UX/UI 04. Metres in the station market. Each elevation's positive depth
// points out into the street. Physical doors and deck heights come from the map.
const cedarTile = new URL("./print-cedar.webp", import.meta.url).href;
const limeTile = new URL("./print-lime.webp", import.meta.url).href;
const cedar = color => ({color, surface:{kind:"limestone",tileUrl:cedarTile,metres:1.36,strength:.87,roughness:.82,specular:.11}});
const lime = color => ({color, surface:{kind:"limestone",tileUrl:limeTile,metres:1.84,strength:.84,roughness:.91,specular:.07}});
export const printStreetMaterials = {
  printCedar:cedar("#956e51"), printEnd:cedar("#514b41"), printWorn:cedar("#c69e74"),
  printLime:lime("#c2b49a"), printLimeShade:lime("#868a7e"), printGrit:lime("#a39986"),
  printBrick:lime("#a87460"), printMortar:lime("#c0a38a"), printCool:{color:"#53676b"},
  printNight:{color:"#3d4948"}, printWindow:{color:"#718d92",surface:{kind:"glass",cell:3,metres:1.72,strength:.22,roughness:.24,specular:.42}},
  printGlint:{color:"#aabbb7"}, printIvory:{color:"#f1dbad"}, printStock:{color:"#d7c79f"},
  printIndigo:{color:"#395c70"}, printSeal:{color:"#ac5c49"}, printTin:{color:"#8b9a96"},
  printBrass:{color:"#ba986b"}, printShadow:{color:"#514e44"}
};

function proof({sheet}, u, y, d, w, h, ink) {
  // The paper curls outward near its free end. The raised block-print motif
  // follows the same two planes and catches the side light above the rack.
  const point = (x,v,offset=0) => [u+x*w,y+v*h,d+Math.max(0,.42-v)*.17+offset];
  sheet("printIvory",[point(-.5,0),point(.5,0),point(.5,.42),point(-.5,.42)]);
  sheet("printStock",[point(-.5,.42),point(.5,.42),point(.5,1),point(-.5,1)]);
  const inkPoint = (x,v) => point(x,v,.008);
  for(const [low,high] of [[.13,.25],[.30,.39]]){
    sheet(ink,[inkPoint(-.41,low),inkPoint(.40,low),inkPoint(.40,high),
      inkPoint(.12,high-.04),inkPoint(-.04,high+.015),inkPoint(-.22,high-.025),inkPoint(-.41,high)]);
  }
  const sun=Array.from({length:14},(_,i)=>{
    const a=i*Math.PI/7;
    return inkPoint(.17+.12*Math.cos(a),.66+.12*w/h*Math.sin(a));
  });
  sheet("printSeal",sun);
}

export function archiveWindows(e) {
  const {board,beam,sheet} = e;
  // The service building faces the upper deck across the yard. Its front is
  // three deep openings with one rear wall, rather than glass on a solid box.
  board("printLimeShade",0,2.83,-6.32,15.30,5.66,.32);
  for(const side of [-1,1])board("printGrit",side*7.55,2.81,-3.14,.24,5.62,6.18);
  board("printNight",0,5.32,-3.09,15.30,.30,6.44);
  board("printGrit",0,.62,-3.03,15.30,1.24,6.35);
  for(const u of [-7.32,-2.45,2.45,7.32]){
    board("printBrick",u,2.77,-.18,.56,5.54,1.42);
    board("printMortar",u,.82,.545,.50,.065,.055);
    board("printEnd",u,2.72,-1.06,.48,5.15,.42);
    for(const y of [1.45,2.32,3.22,4.14])board("printGrit",u,y,.545,.50,.035,.045);
  }
  for(const [index,u] of [-4.88,0,4.88].entries()){
    board("printBrick",u,.61,.06,4.36,1.22,.78);
    board("printEnd",u,1.22,-.08,4.42,.13,1.32);
    board("printWorn",u,1.33,.04,4.52,.13,1.54);
    board("printNight",u,4.87,-.17,4.38,.56,1.05);
    board("printCedar",u,4.61,.15,4.43,.14,.62);
    board("printGrit",u,3.14,-5.97,4.36,3.72,.12);
    board("printWindow",u,4.00,-5.84,3.79,1.14,.13);
    for(const edge of [-1,1]){
      board("printEnd",u+edge*2.10,2.99,-.62,.16,3.31,1.65);
      board("printTin",u+edge*1.74,4.00,-5.72,.085,1.07,.10);
    }
    board("printTin",u,3.65,-5.69,3.79,.08,.13);
    const bars = index===1 ? [-1.68,1.65] : [-.78,1.13];
    for(const offset of bars)board("printEnd",u+offset,3.03,.08,.074,3.25,.19);
    board("printTin",u,3.95,.04,4.20,.085,.14);
    for(const edge of [-1,1]){
      board("printGlint",u+edge*1.08,4.28,-.05,1.94,.54,.045);
      board("printWindow",u+edge*1.08,4.32,.006,1.91,.42,.035);
    }
  }
  // One workshop houses rolled stock, the middle one shows hung proofs, and
  // the last holds a bank of wood type drawers. Their depths differ by metres.
  for(const [i,u] of [-6.28,-5.74,-5.12,-4.53,-3.94].entries()){
    const height=[1.48,1.96,1.68,2.06,1.37][i], radius=.23;
    const d=-1.17-(i%2)*.37;
    for(let j=0;j<10;j++){
      const a=j*Math.PI/5, b=(j+1)*Math.PI/5;
      const edge=(angle,y)=>[u+radius*Math.cos(angle),y,d+radius*Math.sin(angle)];
      sheet(j===7?"printWorn":"printStock",[edge(a,1.39),edge(b,1.39),edge(b,1.39+height),edge(a,1.39+height)]);
    }
    board("printBrass",u,1.88,d+.215,.31,.075,.047);
  }
  board("printCedar",0,3.90,-2.15,3.92,.12,.15);
  for(const [i,u] of [-1.18,0,1.18].entries()){
    proof(e,u,1.97+(i%2)*.23,-2.05,.87,1.58,i===1?"printSeal":"printIndigo");
    board("printEnd",u,3.78+(i%2)*.11,-2.06,.13,.22,.10);
  }
  board("printEnd",4.90,2.04,-2.84,3.72,1.50,1.18);
  for(const side of [-1,1])for(let i=0;i<4;i++){
    board("printCedar",4.90+side*.9,1.47+i*.32,-2.20,1.68,.27,.11);
    board("printBrass",4.90+side*.9,1.47+i*.32,-2.125,.29,.054,.075);
  }
  for(const u of [-7.22,-2.44,2.45,7.27]){
    beam("printEnd",[u,4.78,.28],[u,5.43,1.14],.12,.14);
  }
  // Tilted fascia, with a dark soffit and a narrow folded drip edge.
  sheet("printTin",[[-7.87,5.48,1.29],[7.87,5.48,1.29],[7.87,5.64,-.35],[-7.87,5.64,-.35]]);
  board("printEnd",0,5.40,.64,15.74,.16,1.40);
  board("printTin",0,5.45,1.34,15.81,.12,.08);
}

function clockStreet(e) {
  const {board,beam,sheet} = e;
  // Keep the existing six paper lights as the back of a shallow window case.
  // The left pair is shaded by two outward-opening, glazed timber sashes.
  for(const [index,u] of [-2.87,-1.72].entries()){
    const lift=.43+index*.18;
    sheet("printWindow",[[u-.49,3.35,.13],[u+.49,3.35,.13],
      [u+.49,2.72,lift],[u-.49,2.72,lift]]);
    for(const sign of [-1,1])beam("printWorn",[u+sign*.50,3.36,.13],[u+sign*.50,2.71,lift],.057,.054);
    board("printEnd",u,2.71,lift,1.07,.085,.076);
  }
  // The middle case contains blocks and finished proofs in front of a shaded back.
  for(const [i,u] of [-.56,.57].entries()){
    board("printCool",u,2.72,.14,1.04,1.30,.045);
    proof(e,u,2.25+i*.13,.22,.70,.80,i?"printIndigo":"printSeal");
    board("printWorn",u,2.19,.37,1.10,.071,.47);
    board("printEnd",u-.35,2.30,.47,.23,.14,.13);
  }
  for(const u of [-3.40,-1.14,1.16,3.40]){
    board("printCedar",u,2.70,.28,.12,1.62,.64);
    board("printWorn",u,2.71,.60,.081,1.43,.039);
  }
  for(const [i,u] of [-2.28,0,2.28].entries()){
    board("printWorn",u,1.93,.33,2.20,.12,.77);
    board("printShadow",u,1.84,.22,2.14,.10,.46);
    board("printEnd",u,3.47,.32,2.24,.15,.85);
    if(i!==2)beam("printEnd",[u-.87,3.48,.63],[u-.87,3.73,.12],.068);
  }
  board("printLimeShade",0,3.79,.132,7.73,.51,.034);
  sheet("printGrit",[[-3.86,3.53,.153],[3.86,3.53,.153],[3.86,3.63,.153],[-3.86,3.87,.153]]);
  for(const u of [-3.65,3.65]){
    board("printCedar",u,1.29,.159,.22,1.18,.13);
    board("printLime",u,2.16,.158,.22,.48,.13);
  }
}

function portal(e, east) {
  const {board,beam,sheet} = e;
  // No trim protrudes into the 2.8 m physical opening below its 2.55 m head.
  for(const side of [-1,1]){
    const u=side*2.36;
    board("printLime",u,1.59,.143,1.37,1.64,.049);
    for(let i=0;i<5;i++){
      board(i%3?"printCedar":"printEnd",u+(i-2)*.247,.43,.155,.232,.66,.085);
    }
    board("printShadow",u,2.32,.175,1.42,.17,.032);
    sheet("printLimeShade",[[u-.68,2.05,.176],[u+.68,2.23,.176],[u+.68,2.32,.176],[u-.68,2.32,.176]]);
    beam("printEnd",[side*1.70,2.57,.33],[side*1.70,3.29,1.10],.12,.14);
    board("printBrass",side*1.71,1.13,.342,.12,.29,.041);
  }
  const sign=east?1:-1;
  // A three-leaf indigo shop emblem sits clear of the doorway on the jamb.
  board("printEnd",sign*2.37,1.80,.225,.53,.83,.10);
  board("printIndigo",sign*2.37,1.80,.287,.45,.74,.025);
  for(const y of [1.65,1.78,1.91]){
    sheet("printIvory",[[sign*2.37-.13,y,.304],[sign*2.37+.08,y+.05,.304],
      [sign*2.37+.14,y+.11,.304],[sign*2.37-.07,y+.075,.304]]);
  }
}

function dryingRoom(e) {
  const {board,beam} = e;
  // Slim ink shelves sit fully over the existing print bench. A low kickboard
  // and stepped ceiling brackets model the wall depth at either side of the exit.
  board("printCedar",0,1.35,.12,4.45,.095,.32);
  for(const [i,u] of [-1.80,-1.36,-.92,.94,1.39,1.84].entries()){
    board(i%3===0?"printSeal":"printIndigo",u,1.49,.15,.28,.19,.24);
    board("printWorn",u,1.61,.15,.29,.05,.25);
  }
  for(const u of [-3.50,-2.55,2.55,3.50]){
    board("printCedar",u,2.64,.09,.12,2.62,.22);
    beam("printEnd",[u,3.18,.17],[u,3.85,.88],.095,.10);
  }
}

function loadingGallery(e,deck) {
  const {board,sheet}=e;
  const {x0,x1,deckStart,deckEnd,rise}=deck;
  const floor=(material,left,near,right,far,y)=>sheet(material,[[left,y,-near],[right,y,-near],[right,y,-far],[left,y,-far]]);
  // West rail and its shadow fall together onto the landing. The capping and
  // inset grates are flush details on the authoritative deck profile.
  const bays=Math.ceil((deckEnd-deckStart)/2.5), span=(deckEnd-deckStart)/bays;
  for(let i=0;i<=bays;i++){
    const z=deckStart+span*i;
    floor("printTin",x0+.02,z-.115,x0+.24,z+.115,rise+.009);
    if(i<bays){
      floor("printShadow",x0+.43,z,x0+.455,z+span,rise+.005);
      sheet("printShadow",[[x0+.07,rise+.007,-z],[x0+.14,rise+.007,-z],
        [x0+.46,rise+.007,-z+.33],[x0+.42,rise+.007,-z+.35]]);
      floor("printTin",x0+.26,z+.13,x1-.14,z+.144,rise+.005);
    }
  }
  for(const z of [deckStart+1.58,deckEnd-1.24]){
    board("printTin",x1-.39,rise+.009,-z,.49,.014,.89);
    for(let i=0;i<9;i++)board("printNight",x1-.39,rise+.019,-z+(i-4)*.084,.39,.008,.036);
  }
}

export function printStreet(elevation,shop,deck) {
  loadingGallery(elevation(0,0,0,-1),deck);
  const midX=(shop.x0+shop.x1)/2, midZ=(shop.z0+shop.z1)/2;
  clockStreet(elevation(midX,shop.z0,0,-1));
  portal(elevation(shop.x1,midZ,1,0),true);
  portal(elevation(shop.x0,midZ,-1,0),false);
  dryingRoom(elevation(midX,shop.z1-.145,0,-1));
  // The west-alley rack faces the print exit. Two indigo drying strips
  // frame the open lane and make it visible through the opposite door.
  const alley=elevation(41.135,midZ,1,0);
  for(const [i,u] of [-1.15,1.15].entries()){
    alley.board("printIndigo",u,1.73,.214,.57,1.36,.045);
    proof(alley,u,1.32,.245,.41,.72,i?"printIndigo":"printSeal");
    alley.board("printCedar",u,2.43,.239,.71,.08,.12);
  }
}

// ARDA · Yerevan Station, V1. Original passenger and two carriage-window gestures, UX/UI 05.
import { box, face, mesh, strut } from "../depot/geometry.js";
import { sampleCrewPose } from "./crew.js";

const palette = {
  coat:"#685649",lapel:"#7b6654",shadow:"#413b35",seam:"#967d65",brass:"#a28a64",
  scarf:"#345f5b",knit:"#507a71",slacks:"#42464b",boot:"#483833",sole:"#302f32",
  skin:"#966d56",light:"#ad8066",crease:"#785846",hair:"#393438",
  strand:"#524740"
};
const materials = Object.fromEntries(Object.entries(palette).map(([key,color]) => [key,{color}]));

// Portrait colours baked from the artist's own station-passenger study.
const portraitPalette = [
  "#b6815d","#a8775c","#9e755f","#9d715b","#9d7050","#966f5a","#9a6d54","#946d57",
  "#966b52","#956751","#906c57","#8e6a54","#8f6951","#8f674e","#8e634d","#8a6750",
  "#8a634a","#86634c","#7f6450","#8a6049","#855f48","#825f48","#7d5f4a","#815b47",
  "#7c5b46","#7d5944","#7d5542","#775a47","#775542","#715745","#6e5443","#73523f",
  "#6b5241","#6f4e3d","#6b4e3d","#684e3d","#644d3d","#634b3b","#654939","#604939",
  "#6b4239","#614536","#5d493a","#5c4636","#594536","#534538","#584032","#534031",
  "#4c3f34","#583930","#4c392d","#46392f","#443229","#3d362f","#3c322a","#3a3028",
  "#3a2c25","#323230","#302f2c","#302d29","#2e2b27","#2b2823","#272724","#242321",
];
const portraitRows = [
  "hjnrrrrrsrnrrrppmmmmmnrrrrrrrssuvvvvvyyyz0000233",
  "///+ziiiffcZZZZZXZZZacfffaccfcacfhiimppsusvvwz13",
  "989+93uhZXUUQUUQOOOTTTTUXaXUUXZXZccfhimllnstw155",
  "7892vjZUQUQNNNONOQOONOJOOOOOOTUXXYZYYcfhilnswz55",
  "53vhcZVUQQQQQTTTTQQOOOOOOOOOOTRVXYYYYcggjjlqstz2",
  "wtVNUTUUUVZZcfffffimmpppmmppppmmmmmmlkkjeejjgqvz",
  "znNNUVVZZZaaffffhipuuyyyyyyyyvvusnnprrrkggjkqstt",
  "fTENQQUZZZZZZZXafhoooooooxxxxxuuurppnprnljlnqrqs",
  "qBEIIEIUZZZVUUXfhooooooooooooxxuurnkjkljjjnrsqqn",
  "fAEEEEENQVffcYfoppooohoopooooxxxusnkkklnijnqqqll",
  "EAEIIEJNQTXhuy044000044044444000442zyurlfhjllllq",
  "EAEINETUVVRVYZVXfpxxxxxpxyyyy00yvsvvrkjgdikqqlln",
  "AAINNNTVVZUQRUQQNOOaaaXUXhohfddegjjefejiijlnqnqr",
  "AAIQQQUVUUTNIMMMMMINOXZXUTXYWbbbddbWbdhhjnnqqnrs",
  "AANUUQUUUUZQIGGGIMMNQZfcZZcddbbbbbbWYcfhiknsusss",
  "AAQXUQQQTUUZNGGGGNOUXciiimkkiebbWYbbccffiknrssvv",
  "AAUZXUQPNOTZZJDGJXhihpuuvvyyujdbbbfhcccfijnrssvv",
  "AQZYVUQOJNOUaaULauyhfhmpuy40xrgdemifaZcfhjnsvuvw",
  "AVZVUTOJJJJJTaaUTTXTOTXahmrpifkjmmfZXZZcfimrvvvw",
  "EYVVQTNJIGGJJTafOGDBACCCLWedWbqpmfbXRUZafhirvvvy",
  "ERUQOOJIGGGDGGJTaODABBCCFWdbbkribWSROTXZccinsvvz",
  "EQQQOOOJGGDDDDGJTXOBBBBCKWeggpibWSRPPRUXcfmmuvz1",
  "EGIIGGGGJIGDGDDIJJJGBABDLbegggebWRRRRRXXchhmwvvz",
  "BBDDBBDDHOUTNGDGJJIIDAACSbedeebWWRVYYXXXZchyvvy0",
  "EBEDDDGINTXaaZMDIMIJGABCWegeeebWbdffffdfffsyrvz3",
  "EEGDHNUUUVVVacfVKNJNJBCFbgeeeedeijmigjjnnqwss022",
  "NIIMPVXfimmpihhmeWRMIBCCbgjegklmjjjklnrvvyzyz324",
  "QNPRXchpppuuuxurnbYPGBCFWggkttqnnruvvyyz00333237",
  "YQVcmpupgbgqquxxpcVYHBCFbksttssuuwwyz23433878778",
  "lVYgv30sSkz33ztyumgiMBCFdvzwy0ukSetwwz3999898778",
  "tcdjiy47tww+9810yyvgHBCPgy22000gS1843z39+9998866",
  "wccffcmy37884240yyuePHLWly3303221w6999++989+++76",
  "wjgebVWbelvz233333zjWPLWew23200223333477377+//+6",
  "vjswtqqt1789++9621wgYPPWbq137999873zyz222489+/++",
  "vfckwzz1111wwwtqgeYYUMKQRbqtw16++++++98735568///",
  "wicPHSSSSSKFCCCFFILQQFHMHLRSSSekt17+//+88++/////",
  "vicRHHFCCCCCCDDDDCDMMDDHFHRPRWdqqqs2886279+/////",
  "zjcVNIIDDDDCCCCCCCCHLFCFCFPPPetljrz8773378+/////",
  "zjWRMMMHDDDCCCCCFCFFKFFFFFLPSkkinv27883257888888",
  "wjWPPPLHGDDCCCDFHFHLHHKLLLPSetljny07998876665666",
  "zkWPPMHHHGDDDFFHHKKKHKKKPRRcnvlpv399+//+86556666",
  "2qdRRPPMMIFFFFHHHHFHKLKLPRWbntnv09/99+//+55588++",
  "2vqbRRMMIHFFFFFFHLFFLLKLPPddjyvy29999/+/+556++//",
  "2ztkbVMIHFDFFFFFHKKKLKKKLPbeenzy3889///++658/+++",
  "51zsjbVLKFFFFFFFKLKKKLLLPSSWgklv12899+///+6566+/",
  "111wtkdSLKKKKLKKKLLLKLPPSSWbbenstz378888+++75556",
  "w111ztqqdSSSWSSWWSSWWWWbdgkqqkkqtwzz1576567+8555",
  "6651zwwtqkeegggkqqssqkkqtwwzzzz11211115556567755",
];
const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
portraitPalette.forEach((color,i)=>{materials["portrait"+i]={color};});

function shadeScale(name, rgb) {
  for(let i=0;i<20;i++) {
    const factor=.60+i*.042;
    const hex=rgb.map(channel=>Math.round(channel*factor).toString(16).padStart(2,"0")).join("");
    materials[name+i]={color:"#"+hex};
  }
}
shadeScale("wool",[103,83,69]);
shadeScale("rib",[59,96,89]);
shadeScale("locks",[60,52,48]);

function sectionAt(rows,y) {
  const i=rows.findIndex(row=>row[0]>=y);
  if(i<=0)return i===0?rows[0]:rows.at(-1);
  const lo=rows[i-1],hi=rows[i],f=(y-lo[0])/(hi[0]-lo[0]);
  return lo.map((n,axis)=>n+f*(hi[axis]-n));
}

// Adjacent facets share vertices. The wool falls into soft vertical folds,
// and the lip of each fold picks up the warm light from the carriage.
function flutedShell(part,fabric,rows,count,phase=0) {
  const start=part.vertices.length;
  rows.forEach(([y,rx,rz,cz=0],r)=>{
    for(let i=0;i<count;i++) {
      const a=i*2*Math.PI/count;
      const ripple=.019*Math.sin(5*a+phase+y*2.8)+.012*Math.cos(8*a+y*4.1);
      part.vertices.push([rx*(1+ripple)*Math.sin(a),y,cz+rz*(1+ripple)*Math.cos(a)]);
    }
    if(r===0)return;
    for(let i=0;i<count;i++) {
      const a=(i+.5)*2*Math.PI/count, j=(i+1)%count;
      const n=8+5*Math.cos(a+.72)+1.4*Math.cos(5*a+phase+y*2.8)+.85*Math.sin(8*a+y*4.1);
      const m=Math.max(0,Math.min(19,Math.round(n+(r===1?-1.3:0))));
      const bottom=start+(r-1)*count,top=bottom+count;
      part.faces.push({material:fabric+m,indices:[bottom+i,bottom+j,top+j,top+i]});
    }
  });
  for(const idx of [0,rows.length-1]){
    const ring=Array.from({length:count},(_,i)=>start+idx*count+i);
    part.faces.push({material:fabric+"5",indices:idx===0?ring.reverse():ring});
  }
}

// Tapered, elliptical sections measured in metres. Each row is y, radius x/z, centre z.
function rings(part, material, rows, count=14) {
  const levels=rows.map(([y,x,z,centre=0]) => Array.from({length:count},(_,i) => {
    const angle=(i+.5)*2*Math.PI/count;
    return [x*Math.sin(angle),y,centre+z*Math.cos(angle)];
  }));
  face(part,material,[...levels[0]].reverse());
  for(let r=1;r<levels.length;r++) for(let i=0;i<count;i++) {
    const j=(i+1)%count;
    face(part,material,[levels[r-1][i],levels[r-1][j],levels[r][j],levels[r][i]]);
  }
  face(part,material,levels.at(-1));
}

function sculptFace(part) {
  rings(part,"crease",[[-.018,.048,.055],[.032,.052,.052],[.061,.047,.045,-.009]]);
  const contour=[[.035,.032,.051,.015],[.051,.056,.066,.012],[.079,.073,.082,.012],
    [.108,.084,.090,.009],[.147,.098,.095,.005],[.181,.105,.098,.003],
    [.207,.105,.098,.001],[.239,.098,.091,0]];
  // A rear shell and a continuous forward surface meet at both temples.
  const start=part.vertices.length,cols=portraitRows[0].length,rows=portraitRows.length;
  for(let row=0;row<=rows;row++){
    const y=.035+.204*row/rows;
    const [,rx,rz,cz]=sectionAt(contour,y);
    for(let col=0;col<=cols;col++){
      const u=col*2/cols-1,x=rx*u;
      const lobe=(dx,dy,w,h)=>Math.exp(-(((x-dx)/w)**2+((y-dy)/h)**2));
      const nose=.022*lobe(0,.145,.010,.042)+.026*lobe(0,.117,.022,.014);
      const cheek=.009*(lobe(.056,.119,.025,.029)+lobe(-.056,.119,.025,.029));
      const orbit=.008*(lobe(.041,.158,.022,.011)+lobe(-.041,.158,.022,.011));
      const mouth=.005*lobe(0,.083,.034,.010);
      part.vertices.push([x,y,cz+rz*Math.sqrt(Math.max(0,1-u*u))+nose+cheek-orbit+mouth]);
    }
  }
  for(let row=0;row<rows;row++){
    for(let col=0;col<cols;){
      const paint=portraitRows[row][col];
      let end=col+1;
      while(end<cols && end-col<3 && portraitRows[row][end]===paint)end++;
      const base=start+row*(cols+1);
      part.faces.push({material:"portrait"+alphabet.indexOf(paint),
        indices:[base+col,base+end,base+end+cols+1,base+col+cols+1]});
      col=end;
    }
  }
  for(let level=1;level<contour.length;level++)for(let i=0;i<12;i++){
    const back=(section,j)=>{
      const [y,rx,rz,cz]=section,a=Math.PI*j/12;
      return [rx*Math.cos(a),y,cz-rz*Math.sin(a)];
    };
    face(part,"crease",[back(contour[level-1],i),back(contour[level-1],i+1),
      back(contour[level],i+1),back(contour[level],i)]);
  }
  for(const side of [-1,1]) {
    box(part,"crease",side*.100,.139,-.008,.018,.041,.021);
  }
  // Swept short hair exposes the brow; the temple wave is a separate silver lock.
  flutedShell(part,"locks",[[.215,.108,.100,.001],[.234,.113,.107,.001],[.257,.103,.098,-.006],[.277,.070,.073,-.020],[.282,.032,.042,-.025]],24);
  for(let i=0;i<11;i++) {
    const angle=.92+i*(2*Math.PI-1.84)/10, x=Math.sin(angle), z=Math.cos(angle);
    const length=.057+.021*(1-z)+.018*Math.max(0,x);
    const base=[x*.099,.240,z*.096-.013],mid=[x*.111,.195,z*.105-.018];
    const tip=[x*.106+.006,.194-length,z*.102-.023];
    const tx=.017*z,tz=-.017*x;
    const left=[mid[0]-tx,mid[1],mid[2]-tz],right=[mid[0]+tx,mid[1]+.006,mid[2]+tz];
    const crest=[mid[0]+.006*x,mid[1]-.014,mid[2]+.006*z];
    face(part,"locks8",[base,left,tip,crest]);
    face(part,i===0?"strand":"locks12",[base,crest,tip,right]);
  }
  strut(part,"strand",[-.082,.229,.065],[.020,.202,.096],.022,.018);
  face(part,"hair",[[-.101,.229,.058],[-.061,.252,.089],[.061,.237,.100],[.010,.205,.110],[-.060,.192,.097],[-.094,.176,.071]]);
  face(part,"strand",[[-.089,.222,.077],[-.046,.241,.100],[.046,.232,.107],[-.006,.224,.112],[-.048,.213,.107]]);
}

function sewCoat(part) {
  const cut=[[-.17,.181,.126],[-.10,.184,.124],[.06,.157,.116],[.20,.164,.136],
    [.29,.183,.133],[.344,.197,.125],[.375,.190,.109],[.401,.147,.094],[.419,.099,.082]];
  flutedShell(part,"wool",cut,40);
  const front=(x,y,lift)=>{
    const [,rx,rz]=sectionAt(cut,y);
    return [x,y,rz*Math.sqrt(Math.max(0,1-(x/rx)**2))+lift];
  };
  for(const side of [-1,1]) {
    const p=(x,y,lift)=>front(side*x,y,lift);
    const neck=p(.052,.410,.008),tip=p(.136,.345,.009),notch=p(.098,.332,.012),
      out=p(.128,.315,.012),end=p(.011,.179,.015),roll=p(.072,.318,.026);
    face(part,"wool15",[neck,tip,notch,roll]);
    face(part,"wool9",[neck,roll,end]);
    face(part,"wool14",[notch,out,end,roll]);
    strut(part,"wool16",out,end,.003,.004);
    strut(part,"shadow",p(.075,.042,.006),p(.147,.078,.007),.016,.010);
    strut(part,"wool14",p(.075,.048,.010),p(.147,.084,.010),.009,.010);
  }
  strut(part,"wool5",front(.011,-.166,.006),front(.011,.171,.007),.005,.005);
  for(const y of [-.063,.041,.147]){
    const [x,,z]=front(.028,y,.008);
    box(part,"shadow",x,y,z,.019,.019,.009);
    box(part,"brass",x,y,z+.005,.009,.009,.004);
  }
  flutedShell(part,"rib",[[.372,.119,.101],[.381,.125,.108],[.398,.132,.112],[.418,.124,.103],[.445,.108,.091]],32);
  face(part,"scarf",[[-.081,.408,.101],[-.012,.401,.121],[-.046,.216,.149],[-.113,.205,.139]]);
  for(const y of [.251,.264]) strut(part,"knit",[-.104,y,.143],[-.050,y+.010,.153],.005,.006);
}

function addArm(add,side,fold) {
  const end=side<0?"L":"R";
  const upper=add("upperArm"+end,"torso",[side*.193,.344,0]);
  flutedShell(upper,"wool",[[-.234,.058,.061],[-.198,.060,.064],[-.179,.068,.068],
    [-.163,.066,.066],[-.082,.078,.080],[-.038,.081,.083],[.016,.069,.071],[.032,.059,.059]],24,side);
  const lower=add("forearm"+end,"upperArm"+end,[0,-.225,0]);
  const tucked=side>0?fold:0;
  const cuff=-.204+.025*tucked;
  flutedShell(lower,"wool",[[cuff+.014,.047,.051],[-.145,.052,.056],[-.100,.055,.057],
    [-.063,.057,.061],[-.046,.061,.063],[-.027,.057,.060],[.013,.058,.062]],24,side+.55);
  rings(lower,"shadow",[[cuff-.005,.047,.052],[cuff+.004,.048,.053]],24);
  flutedShell(lower,"wool",[[cuff,.048,.053],[cuff+.004,.050,.055],[cuff+.020,.051,.055],[cuff+.023,.049,.053]],24,side+.55);
  rings(lower,"wool15",[[cuff+.017,.0513,.0562],[cuff+.020,.0515,.0563]],24);
  const hand=add("hand"+end,"forearm"+end,[0,-.202,0]);
  if(tucked>0)rings(hand,"light",[[0,.030,.022],[.029*tucked,.032,.024]]);
  rings(hand,"light",[[-.066,.039,.021],[-.028,.042,.024],[.008,.026,.022]]);
  const lengths=[.064,.072,.069,.052];
  for(let i=0;i<4;i++) {
    const x=side*(.021-i*.015), length=lengths[i], bent=side>0&&i>0 ? fold : 0;
    const middle=[x*1.21,-.059-length*(.53-.30*bent),.002+.021*bent];
    const tip=[x*1.35,-.059-length*(1-1.24*bent),.004+.010*bent];
    // Extend the pointing finger along its last phalanx so it still sights the seated passenger.
    if(i===0 && tucked>0)for(let axis=0;axis<3;axis++)tip[axis]+=(tip[axis]-middle[axis])*.58*tucked;
    strut(hand,"light",[x,-.055,0],middle,.014,.015);
    strut(hand,i===0?"light":"skin",middle,tip,.012+.003*(i===0?tucked:0),.013);
  }
  strut(hand,"light",[side*.031,-.020,.009],
    [side*(.061-.037*tucked),-.061+.009*tucked,.022+.005*tucked],.018,.019);
}

function addLeg(add,side) {
  const end=side<0?"L":"R",thigh=add("thigh"+end,"root",[side*.096,0,0]);
  rings(thigh,"slacks",[[-.409,.070,.077],[-.238,.081,.098],[.037,.092,.102]]);
  const shin=add("shin"+end,"thigh"+end,[0,-.4,0]);
  rings(shin,"slacks",[[-.356,.062,.068],[-.213,.069,.077],[.012,.069,.075]]);
  const foot=add("foot"+end,"shin"+end,[0,-.35,0]);
  rings(foot,"boot",[[-.080,.068,.127,.037],[-.052,.070,.128,.041],[.007,.060,.082],[.077,.059,.068]]);
  rings(foot,"sole",[[-.095,.068,.127,.038],[-.079,.070,.130,.038]]);
}

function makePassenger(fold) {
  const parts=[];
  function add(id,parent,pivot) {
    const geometry=mesh("station-passenger-"+id);
    parts.push({id,parent,pivot,mesh:geometry});
    return geometry;
  }
  // Curling the pointing hand leaves the portrait, torso and opposite limbs
  // identical. Reuse those meshes through the animation.
  if(fold>0){
    if(!variants.has(0))variants.set(0,makePassenger(0));
    const resting=variants.get(0);
    addArm(add,1,fold);
    const rightArm=new Map(parts.map(part=>[part.id,part]));
    return {...resting,parts:resting.parts.map(part=>rightArm.get(part.id)??part)};
  }
  const root=add("root",null,[0,.845,0]);
  rings(root,"slacks",[[-.038,.140,.098],[.087,.154,.110]]);
  sewCoat(add("torso","root",[0,.074,0]));
  sculptFace(add("head","torso",[0,.439,0]));
  for(const side of [-1,1]) {addArm(add,side,fold);addLeg(add,side);}
  return {modelId:"station-passenger",team:null,materials,parts};
}

const variants=new Map();
function smooth(start,end,time) {
  const x=Math.max(0,Math.min(1,(time-start)/(end-start)));
  return x*x*(3-2*x);
}
function blend(a,b,weight) {return a.map((n,i)=>n+(b[i]-n)*weight);}

export function getStationPassengerFrame(seconds=0) {
  const t=Number.isFinite(seconds)?Math.max(0,seconds):0;
  const raise=smooth(0,.6,t), wipe=smooth(.6,1.75,t), point=smooth(2.10,3.05,t);
  const step=Math.round(point*8);
  if (!variants.has(step)) variants.set(step,makePassenger(step/8));
  const pose=sampleCrewPose("cyan",t,0,0);
  pose.torso=[0,.18*point,0]; pose.head=[-.025,-.16*point,.035*(1-point)];
  pose.upperArmR=blend(blend(pose.upperArmR,[-1.38,.09,.12+.65*wipe],raise),[.05,.34,1.48],point);
  pose.forearmR=blend(blend(pose.forearmR,[-1.31,0,-.18],raise),[.01,.04,.17],point);
  pose.handR=blend(blend(pose.handR,[-.41,0,.06],raise),[0,0,-.11],point);
  return {model:variants.get(step),pose,gesture:t<.6?"raise":t<1.75?"wipe":t<2.10?"reveal":"point"};
}

// Original ARDA Yerevan passenger, UX/UI 05. Dimensions are in metres.
import {face} from "../depot/geometry.js";

export const umberPassengerMaterials = {
  travellerWool:{color:"#87644e"}, travellerWoolLight:{color:"#a18064"},
  travellerWoolShade:{color:"#694e40"}, travellerLapel:{color:"#9b795e"},
  travellerSeam:{color:"#795c40"}, travellerKnit:{color:"#75484a"},
  travellerCollar:{color:"#d7c5a5"}, travellerButton:{color:"#68513c"},
  travellerHair:{color:"#595653"}, travellerSilver:{color:"#aaa397"},
  travellerSkin:{color:"#bd9579"}, travellerTrouser:{color:"#555155"},
  travellerTrouserLight:{color:"#625c59"}, travellerTrouserShade:{color:"#474449"},
  travellerCrease:{color:"#725344"}, travellerEarLight:{color:"#c49978"},
  travellerKnuckle:{color:"#b98c6b"}, travellerShirtShade:{color:"#b6a082"},
  travellerCardiganRib:{color:"#85565a"}, travellerHairLight:{color:"#8d8880"}
};

// The colour field comes from the original portrait study.
const portraitPalette = [
  "#e0a68a","#dd9f84","#dd9b80","#d79a7d","#db967a","#d59577","#d59172","#d58d71",
  "#cf9373","#ce8e6d","#ce8a6e","#cd8a67","#c7906f","#c78967","#b98b70","#cb8567",
  "#c58466","#be8563","#b98463","#c28061","#c07c5e","#b97d5c","#b97957","#b28264",
  "#b27e5e","#b17b5b","#b17858","#aa7d60","#a97859","#9e7e6c","#a07861","#b47456",
  "#af7354","#ac7456","#a67454","#a17356","#ab6f53","#a16f4f","#a46b50","#a2664f",
  "#9b7056","#9a6b4d","#98684c","#99644a","#8f6a54","#836b5d","#906348","#836351",
  "#925f48","#865e47","#8a5a43","#885442","#7b5945","#715849","#774f37","#694f40",
  "#734935","#674936","#69442c","#664029","#5c4438","#583d2e","#4f362a","#3f2c24",
];
const portraitRows = [
  "466666767777777776666666666666666777777766667777",
  "2yuuqppppllllprrwrurlllrruyurrrywwyyy22467777777",
  "764xpiZSRRRNRVVVaVWVVQQTVVhkhahahilruy22699+++76",
  "44zqiYSQJIIFFIIIJKNQKJFJQTTTUSSVVaglpuy22222222y",
  "rpliZSNIIFFDDDDBBBFGFFCDJPQTVRRRSYaghlpruyyyyuy2",
  "cccYSRMJJIIIDCCCCDDFDDFFKKNQNRSSRRVailpquyuqoy2u",
  "iXcZSRNJGFIMFDCDFGGKKPNNNMJQVahiZYZhjpryyuuqu4wZ",
  "ZSYVYYMJJIJJLJLJTWfgmkhhaVVVWfkmiaYbjilquuqqq04b",
  "YRSRRRcOIMIIIMRblpqqpququuupcYZaahbobRZilplllq2x",
  "ZNRRIFNbOMMMRSXXScnwrwwwjjqquqpiipsoSMYccllliquy",
  "iRNSNIDbuuoXYSQQQKIIKKKKUfnnyz027930oYZiiilicjpu",
  "cYRYRJMO18++952zwwwwwwwz277+++///83toialcllccpoo",
  "ZZSRVNNXdt338350244zkVkz443598833ttdsZhlcllcbjjj",
  "YcSNRNNXOddtttv1v5355v311vt3111ttdddhVhcXqibjleo",
  "cYSMRNJIZdOddddt1t31+881vt1ttttvddsaRVZScjccjcbe",
  "cbYMMNIIIZbOOddtvvt888981313vtsebqVQTVRXliijjbbe",
  "ccZMIMMGEFTkMMXdstv3469+/++5xqcZhTKLQVXiucijbbbb",
  "jZcMISNJEEGTkFFOovxjhnmr6/++4wahfKKPQVhpqilbebbX",
  "ociNMSRJGECHUgDQyyhKHQKTnz442ynmPHHLTVlpuppcbXbe",
  "occSSZRIGHECEWfQKKKCABBCUknhhywPEHPPTWgmprqjbbeb",
  "ecbYSSNLEEECACPfPKKCAABDQhmahyTEHKPQVWWfggicXbej",
  "ecZSNJJPQHEECBBQVTQGBACKTZrnrVHKKLPUUPPUWZYbbbee",
  "ojcSMDECEHKECCEFLQQHAACKUhprmVQKKTVUTHGGLSXOXjvv",
  "vjcNMBBCGLUgfICEPLKQHBCKVmihmaNQmrnmmgTJLRMMOc0d",
  "0cYRIDDGPPKKUngGJPKQPCCKgrnnnYgmfTPQTamaRSYOXc0t",
  "sZYNMMMNIKKKIQVkQTQPKCFHgnnrojkWWgkkkkglliibXOvd",
  "sYZNNRRQQRVaknkmnhVTKEHKfrwywmnnnwwwwrnwzrlOOOtd",
  "sZYYVpramnrrwzzzwqlgPKGPgy40onnroeoy24676zrbOXvd",
  "tXXXjlz77wbsyxdrroZmTGGLk24wznkO276v9//2220OXs1t",
  "1bbouuo2998987044zyrRBAJm49642483+//+6y276vdex33",
  "3icx02xihqx39966424wNBAMi4962442vsohmu07+9ojq283",
  "5jcu592sjbOXcq22264uSIBMjx4999720xss039++5oou551",
  "9lZs33998335+++64xuoXcDMbss039+/////////+seqz631",
  "9paco3339+/+///+5vsxOaMDcXd05++++++88898sepu29vt",
  "9zZciXs000vvvttsoeXXIPIAQBDOOXXdddeosuxcZoqz69tt",
  "54lhaYRRYOMIMDDBDDBFGKKACAABFDISOOOSSYZhiqu283td",
  "v0uahZNNNLIDDDBBACEHGKIBCCCBEHIIRRRVVaihiry251dO",
  "txqaVRNNNLJGFECCCEGKKJJDFFFFEEFGNTRTWWkkmpyz20dO",
  "eolaRNLLLNJJGFEDFJFFDDFBABDDDDFNVVVTUVWfgkpyxvtd",
  "dbZZVNJJLJJJJLJJKKKJIJJGDEEGIFLLLNTUVWgWgknrqxsd",
  "ebagUNLQPLJGECCEDDBAAAAAAADDDCEGJQUWfgggggkpwxst",
  "ecgfUTTUPPLGFECDCCABBBEDCCDEDDGGJJLLUWggmkkmwxvt",
  "ebgWWWUUQLGCAAAAAABBABBBAABAABEGJJGLPUWggkmmpuvt",
  "ebWWWWUUTLJHDBBAAABAAAAABFFBDDFJJJJLPTUWgkmnlqvv",
  "siVWgWUUTLLJJDABBAAAABDOXbbYSRRVRQRTVWWggkmrppx0",
  "ulWggWWWTNLNLMMOOXbceedevxusosoopommkmrmnrruquz5",
  "ulhggWTWaVSRSYosssssossvs0330vx0v0vvxupquxyzxy27",
  "0uplihhZZcjejv0303003v00331385133t838300x001338+",
];
const woolWeave = [
  "02120245435265455564",
  "65211223543446547456",
  "48712324444345655547",
  "44781244375327544454",
  "53682032357354346553",
  "36680003554644557563",
  "25880003466356475654",
  "43870022554455666752",
  "54840023346445776352",
  "57800143546536664652",
  "68600134365655445672",
  "48300142554554556553",
  "68000233468565446563",
  "58000123544555647434",
  "85000234647656656432",
  "80000055467566554453",
  "60000146654667547642",
  "60001268546676564453",
  "00001436746575755431",
  "00203377465757765542",
];
portraitPalette.forEach((color,i)=>{umberPassengerMaterials["umberPortrait"+i]={color};});
for(let i=0;i<=22;i++){
  const gain=.66+i*.033;
  const hex=[142,109,84].map(v=>Math.round(v*gain).toString(16).padStart(2,"0")).join("");
  umberPassengerMaterials["umberWool"+i]={color:"#"+hex};
}

function interpolateProfile(profile,y) {
  const hi=profile.findIndex(row=>row[0]>=y);
  if(hi<=0)return hi===0?profile[0]:profile.at(-1);
  const a=profile[hi-1],b=profile[hi],t=(y-a[0])/(b[0]-a[0]);
  return a.map((v,i)=>v+(b[i]-v)*t);
}

const coatCut=[[-.747,.239,.168,-.022],[-.660,.245,.166,-.032],[-.503,.230,.175,-.061],
  [-.337,.241,.158,-.066],[-.272,.274,.148,-.063],[-.242,.264,.136,-.067],
  [-.202,.201,.116,-.058],[-.168,.101,.081,-.050]];

const faceCut=[[-.149,.039,.070,.024],[-.134,.069,.094,.016],[-.100,.092,.113,.008],
  [-.060,.107,.122,.003],[-.004,.114,.131,0],[.058,.119,.128,0],
  [.101,.116,.120,-.003],[.141,.101,.106,-.007]];

function sculptPortrait(model,point,polygon) {
  const rows=portraitRows.length,cols=portraitRows[0].length,start=model.vertices.length;
  for(let r=0;r<=rows;r++){
    const y=faceCut[0][0]+(faceCut.at(-1)[0]-faceCut[0][0])*r/rows;
    const [,rx,rz,centre]=interpolateProfile(faceCut,y);
    for(let col=0;col<=cols;col++){
      const u=2*col/cols-1,x=rx*u;
      const influence=(dx,dy,w,h)=>Math.exp(-(((x-dx)/w)**2+((y-dy)/h)**2));
      const bridge=.023*influence(0,.025,.015,.054)+.033*influence(0,-.019,.022,.017);
      const cheek=.013*(influence(.055,-.033,.035,.029)+influence(-.055,-.033,.035,.029));
      const orbit=.009*(influence(.050,.036,.027,.013)+influence(-.050,.036,.027,.013));
      const profile=centre+rz*Math.sqrt(Math.max(0,1-u*u));
      model.vertices.push(point([x,y,profile+bridge+cheek-orbit+.004*influence(0,-.075,.045,.014)]));
    }
  }
  const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  for(let r=0;r<rows;r++)for(let col=0;col<cols;){
    const pigment=portraitRows[r][col];
    let end=col+1;
    while(end<cols&&end-col<3&&portraitRows[r][end]===pigment)end++;
    const i=start+r*(cols+1);
    model.faces.push({material:"umberPortrait"+alphabet.indexOf(pigment),
      indices:[i+col,i+end,i+end+cols+1,i+col+cols+1]});
    col=end;
  }
  for(let j=1;j<faceCut.length;j++)for(let i=0;i<14;i++){
    const back=([height,rx,rz,centre],k)=>{
      const a=k*Math.PI/14;
      return [rx*Math.cos(a),height,centre-rz*Math.sin(a)];
    };
    polygon("travellerSkin",[back(faceCut[j-1],i),back(faceCut[j-1],i+1),back(faceCut[j],i+1),back(faceCut[j],i)]);
  }
}

// Add only the occupant. The existing carriage owns the chair and window.
export function addUmberPassenger(model,x,y,z,scale,heading) {
  const c=Math.cos(heading),s=Math.sin(heading);
  // The former commuter's mid-face section is .747 above the seat origin,
  // .053 towards the glass. The head and coat use that same reference.
  const point=([across,up,front])=>[
    x+scale*(s*across-c*(front+.053)),
    y+scale*(up+.747),
    z+scale*(c*across+s*(front+.053))
  ];
  const polygon=(material,points)=>face(model,material,points.map(point));
  // Circumferences are normal to the limb. This leaves real sleeve openings
  // and a small roll at each cuff when viewed from the north side of the train.
  const tube=(material,a,b,r1,r2,depth=1)=>{
    const v=b.map((n,i)=>n-a[i]),len=Math.hypot(...v),d=v.map(n=>n/len);
    const normalLength=Math.hypot(d[0],d[1]);
    const right=normalLength?[d[1]/normalLength,-d[0]/normalLength,0]:[1,0,0];
    const normal=[d[1]*right[2]-d[2]*right[1],d[2]*right[0]-d[0]*right[2],d[0]*right[1]-d[1]*right[0]];
    const rim=(p,r,i)=>p.map((n,k)=>n+r*(right[k]*Math.cos(i*Math.PI/8)+depth*normal[k]*Math.sin(i*Math.PI/8)));
    for(let i=0;i<16;i++)polygon(material,[rim(a,r1,i),rim(a,r1,i+1),rim(b,r2,i+1),rim(b,r2,i)]);
    polygon(material,Array.from({length:16},(_,i)=>rim(b,r2,i)));
  };
  const shell=(material,levels,count=20)=>{
    const rings=levels.map(([y,rx,rz,front,across=0])=>Array.from({length:count},(_,i)=>{
      const a=2*Math.PI*i/count;
      return [across+rx*Math.sin(a),y,front+rz*Math.cos(a)];
    }));
    for(let row=1;row<rings.length;row++)for(let i=0;i<count;i++){
      const j=(i+1)%count;
      const paint=typeof material==="string"?material:material(i/count*2*Math.PI,row);
      polygon(paint,[rings[row-1][i],rings[row-1][j],rings[row][j],rings[row][i]]);
    }
    const endPaint=typeof material==="string"?material:material(0,0);
    polygon(endPaint,[...rings[0]].reverse());polygon(endPaint,rings.at(-1));
  };
  const woolSegments=64;
  const wool=(a,row)=>{
    const col=Math.round(a*woolSegments/(Math.PI*2));
    const weave=Number(woolWeave[row%20][col%20])-4;
    const folds=1.4*Math.sin(5*a+row*.047)+.9*Math.cos(8*a-row*.033);
    const tone=Math.max(0,Math.min(22,Math.round(11+4.3*Math.cos(a+.70)+folds+weave*.65)));
    return "umberWool"+tone;
  };
  const sections=Array.from({length:31},(_,i)=>interpolateProfile(coatCut,-.747+.579*i/30));
  shell(wool,sections,woolSegments);
  const front=(x,y,lift=.006)=>{
    const [,rx,rz,centre]=interpolateProfile(coatCut,y);
    return [x,y,centre+rz*Math.sqrt(Math.max(0,1-(x/rx)**2))+lift];
  };
  polygon("travellerKnit",[front(-.113,-.210,.010),front(-.056,-.366,.011),
    front(.003,-.434,.018),front(.064,-.354,.015),front(.109,-.210,.010)]);
  polygon("travellerCollar",[front(-.071,-.193,.016),front(0,-.299,.018),front(.074,-.194,.016)]);
  for(const side of [-1,1]){
    const p=(x,y,lift)=>front(side*x,y,lift);
    const neck=p(.076,-.174,.012), tip=p(.167,-.242,.014), notch=p(.121,-.270,.015);
    const peak=p(.144,-.282,.014),end=p(.014,-.467,.020),roll=p(.094,-.277,.032);
    polygon("travellerLapel",[neck,tip,notch,roll]);
    polygon("travellerWoolShade",[neck,roll,end]);
    polygon("travellerWoolLight",[roll,notch,peak,end]);
    tube("travellerSeam",p(.105,-.521,.009),p(.185,-.488,.009),.0045,.0045);
    tube("travellerWoolLight",p(.105,-.515,.012),p(.185,-.482,.013),.006,.006);
    tube("travellerCardiganRib",p(.070,-.215,.018),p(.004,-.364,.026),.006,.006);
    const shoulder=[side*.223,-.251,-.045],elbow=[side*.244,-.488,.008],
      wrist=[side*.096,-.573,.161],cuff=[side*.110,-.566,.147];
    tube("travellerWool",shoulder,elbow,.081,.068,.98);
    tube("travellerWool",elbow,cuff,.068,.045,.95);
    tube("travellerWoolShade",cuff,wrist,.048,.046,.96);
    tube("travellerKnuckle",wrist,[side*.058,-.580,.188],.031,.035,.70);
    for(let finger=0;finger<4;finger++)
      tube("travellerSkin",[side*(.067-finger*.012),-.577,.181],[side*(.060-finger*.011),-.596,.213],.008,.006,.85);
    // Each trouser leg folds over the seat into a continuous rounded knee and
    // hanging shin. A forward-facing tube cap reads as a disc through the pane.
    const leg=[
      [-1.105,.062,.051,.139,.154],[-1.017,.067,.056,.151,.154],
      [-.926,.076,.063,.170,.151],[-.853,.079,.066,.184,.149],
      [-.806,.081,.077,.196,.148],[-.783,.087,.099,.174,.146],
      [-.749,.098,.161,.116,.142],[-.713,.100,.193,.075,.138],
      [-.682,.089,.186,.065,.133],[-.654,.067,.113,.012,.125]
    ].map(([y,rx,rz,depth,x])=>[y,rx,rz,depth,side*x]);
    const trouser=(a,row)=>row<3||Math.cos(a+.8)<-.38?"travellerTrouserShade":
      row>5&&Math.cos(a+.8)>.65?"travellerTrouserLight":"travellerTrouser";
    shell(trouser,leg,24);
  }
  for(const y of [-.482,-.611]){
    const [x,,z]=front(.024,y,.012);
    polygon("travellerButton",Array.from({length:10},(_,i)=>[x+.010*Math.cos(i*Math.PI/5),y+.010*Math.sin(i*Math.PI/5),z]));
  }
  shell("travellerSkin",[[-.187,.055,.053,-.018],[-.120,.067,.066,-.010],[-.096,.071,.063,-.009]]);
  shell("travellerCollar",[[-.202,.082,.086,-.025],[-.182,.084,.083,-.023],[-.162,.070,.072,-.019]]);
  sculptPortrait(model,point,polygon);
  for(const side of [-1,1]){
    shell("travellerEarLight",[[-.056,.004,.009,-.010,side*.111],[-.049,.014,.019,-.010,side*.113],
      [-.016,.017,.022,-.012,side*.114],[.006,.009,.015,-.012,side*.112]],12);
  }
  const hair=(a)=>Math.sin(a)<-.38?"travellerHairLight":"travellerHair";
  shell(hair,[[.113,.113,.121,-.009],[.145,.120,.125,-.018],
    [.173,.113,.119,-.022],[.191,.079,.080,-.031],[.199,.034,.039,-.039]],28);
  for(let i=0;i<15;i++){
    const a=.84+i*(Math.PI*2-1.68)/14;
    const x=Math.sin(a),z=Math.cos(a),tx=.018*z,tz=-.018*x;
    const crown=[x*.105,.157,z*.110-.014],tip=[x*.116,.009+.039*z,z*.123-.014];
    const mid=[x*.120,.085,z*.128-.019];
    polygon(i===0||i===14?"travellerSilver":"travellerHair",[
      crown,[mid[0]-tx,mid[1]+.006,mid[2]-tz],tip,mid]);
    polygon(i%3===0?"travellerHairLight":"travellerHair",[crown,mid,tip,[mid[0]+tx,mid[1],mid[2]+tz]]);
  }
}

import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import map from "../../maps/tokyo.json" with {type:"json"};

// The kitchen is open to the stairwell. The east wing carries the upper room.
// Both flights and every landing have the same plan and rise as the server map.
const cedarTile = new URL("./print-cedar.webp", import.meta.url).href;
const limeTile = new URL("./print-lime.webp", import.meta.url).href;
const cedar = color => ({color,surface:{kind:"limestone",tileUrl:cedarTile,metres:1.28,strength:.50,roughness:.79,specular:.10}});
const plaster = color => ({color,surface:{kind:"limestone",tileUrl:limeTile,metres:1.74,strength:.40,roughness:.91,specular:.06}});
const materials = {
  clay:plaster("#c7b393"), lime:plaster("#dfcda7"), shade:plaster("#a69c87"),
  stone:plaster("#a39d8d"), wood:cedar("#977257"), beam:cedar("#594c42"), end:cedar("#b4936c"),
  roof:{color:"#58666b"}, seam:{color:"#879295"}, indigo:{color:"#475e73"},
  stitch:{color:"#c5c4ad"}, dark:{color:"#404643"}, straw:{color:"#c4ba87"},
  mat:{color:"#aca777"}, border:{color:"#586758"}, paper:{color:"#ecdab4"},
  iron:{color:"#4d5655"}, glaze:{color:"#c5d2c1"}, green:{color:"#778767"},
  copper:{color:"#a37c5a"}, vermilion:{color:"#ac6853"}, blue:{color:"#70898d"}
};
const id = key => "house-"+key;
function board(m,k,x,y,z,w,h,d) {box(m,id(k),x,y,z,w,h,d);}
function panel(m,k,points) {face(m,id(k),points);}
function beam(m,k,a,b,w,d=w) {strut(m,id(k),a,b,w,d);}

function shell(m) {
  const height=6.68;
  for (const x of [44,52]) board(m,"lime",x,height/2,24.8,.20,height,7.6);
  board(m,"clay",48,height/2,28.6,8,height,.20);
  const south=(k,x0,x1,bottom,top)=>board(m,k,(x0+x1)/2,(bottom+top)/2,21,x1-x0,top-bottom,.20);
  south("clay",44,44.8,0,height);
  south("clay",44.8,46.8,2.91,height);
  south("clay",46.8,49.53,0,height);
  south("clay",49.53,51.68,0,4.24);
  south("clay",49.53,51.68,5.94,height);
  south("clay",51.68,52,0,height);
  for (const x of [44.08,46.84,49.16,51.95]) board(m,"beam",x,3.32,20.88,.12,6.64,.18);
  for (const y of [.56,3.29,6.51]) {
    if(y>.6) board(m,"wood",48,y,20.86,8.08,.16,.21);
    else board(m,"wood",49.4,y,20.86,5.27,.16,.21);
  }
  for (const x of [44.8,46.80]) board(m,"wood",x,1.61,20.88,.13,2.55,.31);
  board(m,"end",45.80,2.88,20.85,2.19,.14,.33);
  // The lattice door is already slid aside. Its rail continues across the entry.
  board(m,"dark",47.53,1.63,20.82,1.22,2.46,.08);
  for(let i=0;i<9;i++) board(m,"wood",46.95+i*.147,1.63,20.76,.054,2.46,.08);
  for(const y of [.47,1.15,2.79]) board(m,"end",47.54,y,20.73,1.25,.085,.09);
  board(m,"wood",46.51,2.98,20.67,3.8,.09,.28);
  // Indigo shutters are parked against the facade; the opening itself is clear.
  for (const [x,w] of [[48.95,1.06],[51.86,.34]]) {
    board(m,"beam",x,5.09,20.85,w,1.83,.17);
    for(let i=0;i<8;i++) board(m,"indigo",x,4.34+i*.209,20.73,w-.07,.162,.10);
    board(m,"wood",x-w*.34,5.08,20.64,.046,1.73,.06);
  }
  board(m,"end",50.60,4.23,20.96,2.36,.13,.53);
  board(m,"beam",50.60,5.96,20.97,2.36,.13,.40);
  for (const x of [49.53,51.68]) board(m,"wood",x,5.08,21,.11,1.80,.29);
  for (const sign of [-1,1]) {
    const eave=24.8+sign*4.32;
    const roof=[[43.58,6.69,eave],[52.42,6.69,eave],[52.42,7.93,24.8],[43.58,7.93,24.8]];
    panel(m,"roof",sign>0?roof:roof.reverse());
    board(m,"beam",48,6.65,eave,8.87,.13,.16);
    for(let x=43.73;x<=52.36;x+=.49) beam(m,"seam",[x,6.72,eave],[x,7.94,24.8],.064,.048);
  }
  for(const x of [44,52]) panel(m,"clay",[[x,6.64,21],[x,7.89,24.8],[x,6.64,28.6]]);
  board(m,"wood",48,6.48,24.8,8.04,.14,7.68);
  panel(m,"roof",[[44.22,3.22,20.96],[47.71,3.22,20.96],[47.71,2.98,20.03],[44.22,2.98,20.03]]);
  board(m,"beam",45.97,2.96,20.06,3.52,.11,.13);
  for(const x of [44.44,47.46]) beam(m,"wood",[x,2.52,20.88],[x,2.96,20.18],.098);
  // A series of open copper cups leads from the gutter to a stone catch basin.
  const cx=47.54,cz=20.07;
  beam(m,"copper",[cx,.32,cz],[cx,2.96,cz],.028);
  for(let i=0;i<11;i++) {
    const y=.56+i*.214;
    for(let s=0;s<8;s++){
      const cup=(n,h,r)=>[cx+Math.cos(n*Math.PI/4)*r,h,cz+Math.sin(n*Math.PI/4)*r];
      panel(m,"copper",[cup(s,y,.039),cup(s+1,y,.039),cup(s+1,y+.095,.086),cup(s,y+.095,.086)]);
    }
  }
  board(m,"stone",cx,.22,cz,.46,.26,.46);
  board(m,"blue",cx,.355,cz,.32,.025,.32);
}

function levels(m) {
  const court=map.walkSurfaces.find(s=>s.x===45.8 && s.z===19.5);
  const x0=court.x-court.width/2,x1=court.x+court.width/2;
  panel(m,"stone",[[x0,0,18],[x0,.36,21],[x1,.36,21],[x1,0,18]]);
  for(let i=1;i<6;i++) {
    const z=18+i*.5,y=.36*(z-18)/3;
    board(m,"shade",45.8,y+.012,z,2.38,.014,.027);
  }
  for(const x of [44.52,47.08]) {
    board(m,"stone",x,.40,19.5,.16,.80,3);
    for(let i=0;i<14;i++) board(m,"wood",x,1.05,18.1+i*.215,.09,.94,.145);
    board(m,"beam",x,1.50,19.5,.14,.08,3);
  }
  board(m,"wood",46.5,.27,24,5,.18,6);
  board(m,"stone",45.80,.365,21.69,1.92,.016,1.35);
  for(let i=0;i<13;i++) board(m,"beam",44.12+i*.38,.365,24.7,.014,.008,4.58);
  const east=51;
  board(m,"wood",45,1.85,27.8,2,.22,1.6);
  board(m,"wood",east,3.45,27.8,2,.22,1.6);
  board(m,"beam",50.5,3.43,24,3,.24,6);
  for(const [axis,count,start,length,low,rise] of [["z",10,24,3,.36,1.60],["x",11,46,4,1.96,1.60]]) {
    for(let i=0;i<count;i++) {
      const mid=start+length*(i+.5)/count,top=low+rise*(i+.5)/count;
      const onZ=axis==="z";
      board(m,"wood",onZ?45:mid,top-.095,onZ?mid:27.8,onZ?1.95:length/count,.19,onZ?length/count:1.56);
      board(m,"end",onZ?45:mid-length/(2*count),top-.013,onZ?mid-length/(2*count):27.8,
        onZ?1.95:.035,.028,onZ?.035:1.56);
    }
  }
  for(const [a,b] of [[[45.96,.36,24],[45.96,1.96,27]],[[46,1.96,27.04],[50,3.56,27.04]],
                      [[49,3.56,21.25],[49,3.56,26.95]]]) {
    const raised=(p,dy)=>[p[0],p[1]+dy,p[2]];
    beam(m,"end",raised(a,.91),raised(b,.91),.083);
    for(let i=0;i<=4;i++) {
      const p=a.map((v,n)=>v+(b[n]-v)*i/4);
      beam(m,"beam",p,raised(p,.91),.068);
    }
  }
  for(let i=0;i<4;i++){
    const z=21.75+i*1.50;
    for(const x of [49.75,51.25]) {
      board(m,"border",x,3.551,z,1.5,.035,1.5);
      board(m,(i+Math.round(x))%2?"mat":"straw",x,3.573,z,1.435,.015,1.46);
    }
  }
}

function table(m,x,floor,z,w,h,d) {
  board(m,"wood",x,floor+h-.045,z,w,.09,d);
  for(const sx of [-1,1]) for(const sz of [-1,1]) {
    board(m,"beam",x+sx*(w/2-.105),floor+(h-.09)/2,z+sz*(d/2-.105),.085,h-.09,.085);
  }
}

function crock(m,k,x,y,z,r,height) {
  for(let s=0;s<12;s++) {
    const point=(n,yy,rr)=>[x+rr*Math.cos(n*Math.PI/6),yy,z+rr*Math.sin(n*Math.PI/6)];
    panel(m,k,[point(s,y,r*.7),point(s+1,y,r*.7),point(s+1,y+height,r),point(s,y+height,r)]);
    panel(m,k,[point(s,y+height,r),point(s+1,y+height,r),point(s+1,y+height-.012,r*.82),point(s,y+height-.012,r*.82)]);
  }
}

function furnish(m) {
  table(m,47.05,.36,25.33,1.04,.77,1.36);
  table(m,47.05,.36,26.30,.73,.44,.36);
  table(m,47.05,.36,24.38,.73,.44,.36);
  for(const z of [24.96,25.65]) {crock(m,"glaze",47.08,1.13,z,.146,.08);board(m,"wood",47.33,1.145,z,.024,.023,.25);}
  table(m,44.49,.36,22.38,.60,.43,1.33);
  board(m,"wood",48.42,.76,23.65,.72,.80,2.50);
  board(m,"stone",48.42,1.215,23.65,.77,.09,2.55);
  board(m,"iron",48.42,1.266,23.56,.51,.024,.76);
  board(m,"blue",48.42,1.281,23.56,.40,.012,.62);
  beam(m,"seam",[48.69,1.27,23.57],[48.69,1.60,23.57],.046);
  beam(m,"seam",[48.69,1.60,23.57],[48.44,1.60,23.57],.047);
  board(m,"clay",48.92,1.93,23.98,.14,3.16,5.92);
  for(const y of [1.77,2.39]) {
    board(m,"wood",48.63,y,23.72,.50,.078,2.52);
    for(let i=0;i<5;i++) crock(m,i%2?"glaze":"paper",48.55,y+.041,22.82+i*.43,.115,.165);
  }
  // Indigo paper print on the wall beside the dining table.
  board(m,"wood",47.75,2.14,26.93,1.26,1.34,.08);
  board(m,"paper",47.75,2.14,26.87,1.12,1.20,.038);
  panel(m,"indigo",[[47.24,1.79,26.84],[47.60,2.25,26.84],[47.76,2.03,26.84],[48.12,2.27,26.84],[48.27,1.79,26.84]]);
  board(m,"vermilion",48.02,2.48,26.84,.15,.15,.025);
  table(m,49.52,3.56,24.55,.84,.35,1.24);
  board(m,"beam",49.53,3.928,24.55,.55,.032,.67);
  crock(m,"glaze",49.54,3.948,24.43,.13,.15);
  crock(m,"paper",49.55,3.948,24.76,.067,.073);
  for(const z of [23.53,25.54]) board(m,"indigo",49.56,3.62,z,.66,.10,.63);
  board(m,"wood",51.72,4.39,25.78,.31,1.66,1.63);
  for(const y of [3.71,4.36,5.13]) board(m,"end",51.50,y,25.78,.58,.075,1.66);
  for(let i=0;i<3;i++) {
    board(m,i%2?"indigo":"paper",51.50,3.84+i*.146,25.47,.49,.137,.79);
    board(m,"stitch",51.245,3.84+i*.146,25.47,.017,.055,.72);
  }
  board(m,"paper",51.23,4.36,26.20,.055,1.40,.71);
  board(m,"beam",51.19,4.37,26.06,.030,.12,.066);
}

export function applyPrintmakersHouse(scene) {
  const m=mesh("tokyo-printmakers-house");
  shell(m); levels(m); furnish(m);
  return {...scene,materials:{...scene.materials,...Object.fromEntries(Object.entries(materials).map(([k,v])=>[id(k),v]))},
    meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)]};
}

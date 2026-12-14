import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// Metres, Y up. F04's shell and map own the door, two flights and compact
// east loft. All fitted pieces share the corresponding furnishing footprint.
const tile=(name,metres,strength)=>({kind:"limestone",tileUrl:new URL("./"+name,import.meta.url).href,
  metres,strength,roughness:.91,specular:.05});
const art={
  reed:{color:"#c2bc8f",surface:tile("house-rush.webp",.70,.91)},
  crossReed:{color:"#b5b18a",surface:tile("house-rush-cross.webp",.70,.93)},
  binding:{color:"#506058"}, dye:{color:"#435c70",surface:tile("house-stitched-indigo.webp",.48,.90)},
  cloth:{color:"#ded2b5",surface:tile("house-stitched-indigo.webp",.61,.59)},
  denim:{color:"#6f8391",surface:tile("house-stitched-indigo.webp",.46,.75)},
  cherry:{color:"#986744",surface:tile("print-cedar.webp",1.13,.76)},
  ash:{color:"#c3a37b",surface:tile("print-cedar.webp",1.07,.72)},
  end:{color:"#574d40",surface:tile("print-cedar.webp",1.35,.66)},
  ochre:{color:"#b39773",surface:tile("print-lime.webp",1.22,.66)},
  silver:{color:"#a7bbb6",surface:{kind:"brushed-metal",cell:2,metres:.37,strength:.29,roughness:.45,specular:.43}},
  pewter:{color:"#667b79"}, inner:{color:"#415550"}, light:{color:"#e3dfc5"},
  ivory:{color:"#eee0ba"}, green:{color:"#76958c"}, iron:{color:"#414c49"},
  bronze:{color:"#ab7758"}, ink:{color:"#3d535e"}, umber:{color:"#765345"}, seal:{color:"#ad5b46"}
};
const material=k=>"printmakers-"+k;
const slab=(m,k,x,y,z,w,h,d)=>box(m,material(k),x,y,z,w,h,d);
const sheet=(m,k,points)=>face(m,material(k),points);
const rod=(m,k,a,b,w,d=w)=>strut(m,material(k),a,b,w,d);

function turned(m,k,x,y,z,profile,sides=18) {
  const ring=(i,row)=>{
    const [r,h]=profile[row],angle=i*2*Math.PI/sides;
    return [x+r*Math.cos(angle),y+h,z+r*Math.sin(angle)];
  };
  for(let j=1;j<profile.length;j++)for(let i=0;i<sides;i++){
    sheet(m,k,[ring(i,j-1),ring(i,j),ring(i+1,j),ring(i+1,j-1)]);
  }
}

// Only the trial sink and square tatami tops in F04's shell are superseded
// by these fitted pieces. Keep the shell, floor support, stairs and furniture.
function retainShellFace(f,vertices){
  if(["house-straw","house-mat","house-border"].includes(f.material))return false;
  const pts=f.indices.map(i=>vertices[i]);
  const within=(x0,y0,z0,x1,y1,z1)=>pts.every(([x,y,z])=>x>=x0&&x<=x1&&y>=y0&&y<=y1&&z>=z0&&z<=z1);
  if(within(47.94,.345,22.32,48.84,1.67,24.98))return false;
  if(within(51.14,3.551,24.85,51.93,5.25,26.68))return false;
  return true;
}

function sink(m) {
  const x=48.42,z=23.65,y=1.25;
  // Four machined strips frame the actual hole, with a lower bowl and drain.
  slab(m,"end",x,.72,z,.68,.69,2.44);
  for(const offset of [-.85,-.29,.29,.85]){
    slab(m,"cherry",48.057,.77,z+offset,.063,.73,.53);
    slab(m,"bronze",48.012,.99,z+offset-.15,.049,.054,.15);
  }
  slab(m,"silver",x,y-.031,22.745,.77,.065,.74);
  slab(m,"silver",x,y-.031,24.345,.77,.065,1.16);
  // Basin extends from z=23.115 to 23.765.
  for(const side of [-1,1]){
    slab(m,"silver",x+side*.3275,y-.032,23.44,.115,.064,.65);
    sheet(m,side<0?"silver":"pewter",[[x+side*.27,y,23.115],[x+side*.27,y,23.765],
      [x+side*.20,1.081,23.715],[x+side*.20,1.081,23.165]]);
    const zz=23.44+side*.325;
    sheet(m,"pewter",[[x-.27,y,zz],[x+.27,y,zz],[x+.20,1.081,zz-side*.05],[x-.20,1.081,zz-side*.05]]);
  }
  slab(m,"pewter",x,1.075,23.44,.41,.014,.552);
  turned(m,"iron",x,1.081,23.41,[[.067,0],[.048,.003],[.048,0],[0,0]],12);
  for(let i=0;i<6;i++)slab(m,"silver",x,1.259,23.86+i*.074,.53,.018,.020);
  const spout=[[48.72,y,23.43],[48.72,1.53,23.43],[48.69,1.60,23.43],
    [48.61,1.64,23.43],[48.51,1.63,23.43],[48.45,1.57,23.43],[48.45,1.53,23.43]];
  for(let i=1;i<spout.length;i++)rod(m,"silver",spout[i-1],spout[i],.035);
  rod(m,"bronze",[48.72,1.36,23.49],[48.72,1.42,23.63],.028);
  turned(m,"iron",x,1.253,22.75,[[.20,0],[.20,.024],[.16,.033]],18);
  turned(m,"bronze",x,1.28,22.75,[[.13,0],[.17,.045],[.174,.17],[.16,.19],[.04,.22]],22);
  turned(m,"end",x,1.49,22.75,[[.042,0],[.047,.04],[.035,.05]],12);
  rod(m,"end",[48.51,1.40,22.86],[48.58,1.42,23.027],.048,.055);
  for(const z0 of [23.91,24.29])rod(m,"bronze",[47.99,1.10,z0],[47.93,1.10,z0],.024);
  rod(m,"silver",[47.93,1.10,23.87],[47.93,1.10,24.34],.026);
  const folds=[[47.964,1.038],[47.946,1.112],[47.914,1.102],[47.909,.79],[47.924,.70]];
  for(let i=1;i<folds.length;i++){
    const [a,b]=[folds[i-1],folds[i]];
    sheet(m,"denim",[[a[0],a[1],23.95],[a[0],a[1],24.22],[b[0],b[1],24.22],[b[0],b[1],23.95]]);
  }
}

function pendant(m,x,top,z,r) {
  rod(m,"iron",[x,6.40,z],[x,top,z],.018);
  const profile=[[.46*r,0],[.83*r,-.035],[r,-.10],[.94*r,-.25],[.64*r,-.36],[.40*r,-.37]];
  turned(m,"ivory",x,top,z,profile,24);
  for(const [radius,h] of profile.slice(1,5))turned(m,"ash",x,top+h,z,[[radius+.002,0],[radius+.002,.012]],24);
  turned(m,"light",x,top-.374,z,[[.4*r,0],[0,.006]],18);
}

function kitchenDetails(m) {
  sink(m);
  pendant(m,47.05,3.52,25.33,.32);
  for(const z of [24.38,26.30]){
    const side=Math.sign(z-25.33);
    for(const x of [46.77,47.33])slab(m,"end",x,.95,z+side*.12,.057,.73,.054);
    slab(m,"cherry",47.05,1.22,z+side*.12,.65,.14,.066);
  }
  const bowl=[[.067,0],[.083,.017],[.14,.072],[.154,.108],[.146,.109],[.106,.056],[.055,.029],[0,.029]];
  for(const [offset,k] of [[-.33,"green"],[.34,"ivory"]]){
    turned(m,k,46.94,1.134,25.33+offset,bowl);
    slab(m,"green",47.31,1.147,25.34+offset,.107,.025,.036);
    for(const dx of [0,.036])rod(m,"umber",[47.285+dx,1.154,25.16+offset],[47.30+dx,1.168,25.47+offset],.012);
  }
  // Small cedar clogs on the shoe bench distinguish the stone entry from the dining floor.
  for(const z of [22.18,22.39]){
    slab(m,"end",44.51,.81,z,.29,.052,.108);
    rod(m,"dye",[44.51,.842,z-.05],[44.57,.88,z],.025);
    rod(m,"dye",[44.57,.88,z],[44.52,.842,z+.05],.025);
  }
  // Narrow wall light and a print block above the shoe bench.
  slab(m,"end",44.145,1.87,22.32,.09,.67,.49);
  slab(m,"ivory",44.224,1.86,22.32,.095,.51,.36);
  for(const zz of [22.15,22.49])slab(m,"ash",44.275,1.86,zz,.042,.57,.036);
  for(const yy of [1.62,1.81,2.10])slab(m,"cherry",44.28,yy,22.32,.042,.036,.39);
}

function wovenFloor(m){
  // Sixteen 2:1 panels, rotating the warp around each pair of square bays.
  slab(m,"binding",50.5,3.556,24,2.99,.025,5.99);
  for(let row=0;row<4;row++)for(let col=0;col<2;col++){
    const x=49.75+1.50*col,z=21.75+1.5*row;
    const across=(row+col)%2===0;
    for(const side of [-1,1])slab(m,across?"reed":"crossReed",x+(across?0:side*.375),3.573,
      z+(across?side*.375:0),across?1.47:.718,.018,across?.718:1.47);
  }
}

function bedding(m) {
  const x=51.54,z=25.76;
  slab(m,"end",51.87,4.40,z,.09,1.65,1.78);
  for(const side of [-1,1])slab(m,"cherry",x,4.40,z+side*.87,.68,1.65,.075);
  for(const y of [3.66,4.45,5.20])slab(m,"ash",x,y,z,.72,.075,1.81);
  // The shallow radiused ends of the folded futon face the player.
  for(const [i,k] of ["cloth","dye","cloth","denim"].entries()){
    const yy=3.77+i*.148,zz=z-.29+(i%2)*.045;
    const section=[[51.84,yy-.071],[51.36,yy-.071],[51.256,yy-.045],
      [51.218,yy],[51.256,yy+.048],[51.36,yy+.071],[51.84,yy+.071]];
    const end=s=>section.map(([xx,hh])=>[xx,hh,zz+s*.45]);
    const a=end(-1),b=end(1);
    sheet(m,k,a);sheet(m,k,b.reverse());
    for(let j=1;j<section.length;j++){
      const [p,q]=[section[j-1],section[j]];
      sheet(m,k,[[p[0],p[1],zz-.45],[q[0],q[1],zz-.45],[q[0],q[1],zz+.45],[p[0],p[1],zz+.45]]);
    }
    rod(m,i%2?"cloth":"denim",[51.224,yy,zz-.43],[51.224,yy,zz+.43],.012);
  }
  slab(m,"end",51.17,4.43,26.25,.08,1.50,.72);
  slab(m,"cloth",51.118,4.43,26.25,.034,1.41,.64);
  for(const y of [4.00,4.45,4.90])slab(m,"ash",51.094,y,26.25,.027,.030,.62);
  slab(m,"iron",51.085,4.38,25.99,.032,.13,.043);
  turned(m,"green",51.43,4.49,25.20,[[.07,0],[.12,.035],[.10,.28],[.057,.32],[.045,.32],[.047,.26]],18);
}

function tea(m) {
  const x=49.53,y=3.95,z=24.42;
  turned(m,"green",x,y,z,[[.078,0],[.136,.035],[.149,.114],[.11,.18],[.087,.19],[.076,.20],[.028,.223]],22);
  turned(m,"end",x,y+.218,z,[[.030,0],[.032,.024],[.024,.031]],12);
  rod(m,"green",[x+.057,y+.075,z-.076],[x+.11,y+.124,z-.15],.066);
  rod(m,"green",[x+.11,y+.124,z-.15],[x+.127,y+.185,z-.21],.047);
  const handle=i=>{const a=i*Math.PI/9;return [x,y+.133+.14*Math.sin(a),z+.105*Math.cos(a)];};
  for(let i=1;i<=9;i++)rod(m,"bronze",handle(i-1),handle(i),.024);
  for(const zz of [23.53,25.54]){
    slab(m,"dye",49.56,3.666,zz,.63,.035,.595);
    for(const side of [-1,1])slab(m,"denim",49.56+side*.287,3.688,zz,.019,.012,.55);
  }
}

function streetDetails(m) {
  // Tapered shadows on the siding belong to the entry hood. The slim reed
  // trim is set behind the open door line; the whole two-metre throat is free.
  sheet(m,"ochre",[[46.89,2.46,20.893],[47.72,2.24,20.893],[47.72,2.97,20.893],[46.89,2.97,20.893]]);
  for(let i=0;i<6;i++)rod(m,"end",[44.42+i*.61,3.12,20.87],[44.42+i*.61,2.94,20.06],.069,.10);
  slab(m,"bronze",45.94,2.99,20.004,3.59,.063,.075);
  slab(m,"silver",47.53,2.96,20.02,.18,.09,.14);
  for(let i=0;i<11;i++)rod(m,"bronze",[47.54,.455+i*.214,20.07],[47.54,.565+i*.214,20.07],.019);
  turned(m,"pewter",47.54,.355,20.07,[[.17,0],[.255,.085],[.24,.112],[.192,.092],[.13,.008]],18);
  // Thin horizontal lime joints and a shadowed, stepped sill make the upper
  // opening legible from the lane. The sill remains below the deck sightline.
  for(const x of [49.53,51.68])slab(m,"end",x,5.09,21.146,.10,1.79,.085);
  slab(m,"ash",50.6,4.217,21.12,2.39,.12,.49);
  slab(m,"end",50.6,4.126,21.17,2.29,.071,.23);
  slab(m,"cherry",50.6,5.979,20.78,2.54,.09,.49);
  for(const zz of [20.28,20.73]){
    const yy=.36*(zz-18)/3+.012;
    for(const [x,w] of [[45.26,1.02],[46.38,1.10]])slab(m,"ochre",x,yy,zz,w,.016,.033);
  }
}

export function finishPrintmakersHouse(scene) {
  const shell=scene.meshes.find(item=>item.id==="tokyo-printmakers-house");
  if(!shell)throw new Error("Tokyo house interiors require the printmaker's house shell");
  const fitted=mesh("tokyo-printmakers-fitted-rooms");
  streetDetails(fitted); kitchenDetails(fitted); wovenFloor(fitted); bedding(fitted); tea(fitted);
  return {...scene,materials:{...scene.materials,...Object.fromEntries(Object.entries(art).map(([k,v])=>[material(k),v]))},
    meshes:[...scene.meshes.map(m=>m===shell?{...m,faces:m.faces.filter(f=>retainShellFace(f,m.vertices))}:m),fitted],
    instances:[...scene.instances,instance(fitted.id,0,0,0)]};
}

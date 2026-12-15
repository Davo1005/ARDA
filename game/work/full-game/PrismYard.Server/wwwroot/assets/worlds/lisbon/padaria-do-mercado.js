import {box, face, mesh, strut} from "../../depot/geometry.js";
import {paintLetters} from "./painted-letters.js";

const colours={
  breadLime:"#eddbb8", breadMilk:"#ffedcb", breadTile:"#bfd8cb", breadInk:"#214a59",
  breadBlue:"#497986", breadTeal:"#356863", breadStone:"#997768", breadFire:"#df7532",
  breadCoal:"#392e31", breadFlame:"#ffc665", breadSlate:"#595956",
  breadPine:"#b17c4f", breadWalnut:"#714935", breadCopper:"#b88247",
  breadHoney:"#bc8956", breadCrust:"#b66c39", breadGold:"#db9650", breadFlour:"#eee0b9", breadCut:"#81482c"
};

function furnish(model){
  const b=(mat,x,y,z,w,h,d)=>box(model,mat,x,y,z,w,h,d);
  const bar=(mat,a,c,w,d=w)=>strut(model,mat,a,c,w,d);
  const quad=(mat,points)=>face(model,mat,points);
  const front=(mat,l,b,r,t,z)=>quad(mat,[[l,b,z],[l,t,z],[r,t,z],[r,b,z]]);
  const band=(mat,l,r,bottom,top,near,far)=>b(mat,(l+r)/2,(bottom+top)/2,(near+far)/2,r-l,top-bottom,far-near);

  // Preserve the tiled town house above its original dividing floor.
  band("ivory",-4.3,4.3,3.05,8.69,-3.1,3.1);
  band("breadLime",-4.30,-4.08,0,3.05,-2.88,2.88);
  band("breadLime",4.08,4.30,0,3.05,-2.88,2.88);
  band("breadMilk",-4.08,4.08,2.998,3.05,-2.88,2.88);
  for(const x of [-2.72,-.10,2.53])b("breadWalnut",x,2.942,0,.095,.11,5.77);
  for(const [l,r] of [[-4.30,1.68],[3.52,4.30]])band("breadLime",l,r,0,3.05,2.88,3.10);
  band("breadLime",1.68,3.52,2.35,3.05,2.88,3.10);
  for(const [l,r] of [[-4.30,-1.17],[1.17,4.30]]){
    band("breadLime",l,r,0,.88,-3.10,-2.88);
    band("breadLime",l,r,2.39,3.05,-3.10,-2.88);
    for(const x of [l+.106,r-.106])b("breadBlue",x,1.632,-2.992,.212,1.512,.218);
    b("glass",(l+r)/2,1.637,-3.006,r-l-.424,1.50,.033);
    for(const v of [.333,.666])b("breadTeal",l+(r-l)*v,1.632,-3.046,.069,1.51,.059);
    b("breadTeal",(l+r)/2,2.04,-3.046,r-l-.424,.065,.059);
    for(let i=0;i<7;i++){
      const x=l+(i+.5)*(r-l)/7;
      front("tileWhite",x-.203,.16,x+.203,.78,-3.107);
      quad("tileBlue",[[x-.17,.45,-3.112],[x,.71,-3.112],[x+.17,.45,-3.112],[x,.19,-3.112]]);
      quad("cobalt",[[x-.074,.45,-3.118],[x,.56,-3.118],[x+.074,.45,-3.118],[x,.34,-3.118]]);
    }
    b("paleStone",(l+r)/2,.87,-3.09,r-l,.08,.31);
  }
  band("breadLime",-1.17,1.17,2.50,3.05,-3.10,-2.88);
  for(const x of [-1.19,1.19])b("breadTeal",x,1.25,-3.12,.095,2.50,.12);
  b("breadCopper",0,2.54,-3.13,2.50,.08,.16);
  b("breadWalnut",0,2.81,-3.22,4.46,.50,.20);
  front("breadInk",-2.18,2.605,2.18,3.024,-3.329);
  paintLetters(model,"PADARIA",0,2.668,-3.335,.258,"breadMilk");
  // Two ears of wheat bracket the lettering.
  for(const side of [-1,1]){
    const x=side*1.65;
    bar("breadCopper",[x-.14,2.67,-3.341],[x+.13,2.94,-3.341],.024);
    for(let i=0;i<4;i++){
      const xx=x-.09+i*.052,y=2.73+i*.052;
      for(const sign of [-1,1])bar("breadFlour",[xx,y,-3.34],[xx+.026+sign*.056,y+.075-sign*.038,-3.34],.021);
    }
  }
  for(const x of [-3.90,-1.80,1.80,3.90]){
    bar("breadTeal",[x,2.50,-3.12],[x,2.74,-3.76],.042);
    bar("breadTeal",[x,2.93,-3.12],[x,2.74,-3.76],.042);
  }
  // The projecting loaf can also be read while walking along the shopfronts.
  bar("iron",[3.55,3.84,-3.09],[3.55,3.84,-4.36],.068);
  bar("iron",[3.55,4.08,-3.12],[3.55,3.84,-3.83],.043);
  for(const z of [-4.19,-3.80])bar("breadCopper",[3.55,3.84,z],[3.55,3.59,z],.034);
  const medallion=(x,y,z,rx,ry,mat)=>quad(mat,Array.from({length:24},(_,i)=>{
    const a=i*Math.PI/12;return [x,y+ry*Math.sin(a),z+rx*Math.cos(a)];
  }));
  for(const side of [-1,1]){
    const layer=n=>3.55+side*n;
    medallion(layer(.031),3.29,-4,.42,.38,"breadCopper");
    medallion(layer(.036),3.29,-4,.376,.333,"breadTeal");
    medallion(layer(.040),3.27,-4,.267,.150,"breadGold");
    for(let i=0;i<3;i++)bar("breadMilk",[layer(.048),3.27,-4.13+i*.098],[layer(.048),3.37,-4.09+i*.098],.023);
  }
  for(const [l,r] of [[-4.09,-1.39],[1.39,4.09]]){
    for(let i=0;i<9;i++){
      const x=l+i*(r-l)/9,n=l+(i+1)*(r-l)/9;
      quad(i%2?"breadMilk":"breadTeal",[[x,2.95,-3.13],[n,2.95,-3.13],[n,2.73,-3.77],[x,2.73,-3.77]]);
      front(i%2?"breadMilk":"breadTeal",x,2.64,n,2.73,-3.77);
    }
  }
  for(let ix=0;ix<13;ix++)for(let iz=0;iz<9;iz++){
    const cx=-4.08+(ix+.5)*8.16/13,cz=-2.88+(iz+.5)*5.76/9;
    b((ix+iz)%2?"wornStone":"paleStone",cx,.010,cz,.621,.013,.635);
  }
  for(const x of [-3.98,3.98])b("breadBlue",x,.215,0,.13,.39,5.70);
  for(const z of [-1.82,.91]) {
    bar("breadWalnut",[.62,2.99,z],[.62,2.76,z],.026);
    b("breadCopper",.62,2.715,z,.51,.13,.44);b("breadMilk",.62,2.638,z,.44,.034,.38);
  }

  function glazed(l,r,bottom,top,z,cols,rows){
    front("breadMilk",l,bottom,r,top,z);
    const w=(r-l)/cols,h=(top-bottom)/rows;
    for(let i=0;i<cols;i++)for(let j=0;j<rows;j++){
      const x=l+(i+.5)*w,y=bottom+(j+.5)*h;
      front((i+j)%5===1?"breadMilk":"breadTile",x-w*.47,y-h*.47,x+w*.47,y+h*.47,z-.003);
      const rx=w*.324,ry=h*.327;
      quad((i+j)%2?"breadBlue":"breadTeal",[[x-rx,y,z-.006],[x,y+ry,z-.006],[x+rx,y,z-.006],[x,y-ry,z-.006]]);
      if((i+j)%2===0)quad("breadMilk",[[x-rx*.45,y,z-.009],[x,y+ry*.45,z-.009],[x+rx*.45,y,z-.009],[x,y-ry*.45,z-.009]]);
    }
  }
  // A solid masonry base and separate voussoirs surround a recessed, ember-lit firebox.
  const ox=-2.32,oz=1.035,sp=1.13,ir=.65,orr=.88;
  band("breadStone",-3.98,-.69,0,.78,.95,2.88);
  band("breadStone",-3.98,ox-ir,.78,1.99,oz,2.88);
  band("breadStone",ox+ir,-.69,.78,1.99,oz,2.88);
  band("breadStone",-3.98,-.69,1.98,2.49,oz,2.88);
  glazed(-3.975,-.695,.12,.68,.944,12,2);
  glazed(-3.975,ox-orr,.78,1.98,oz-.012,3,5);
  glazed(ox+orr,-.695,.78,1.98,oz-.012,3,5);
  glazed(-3.975,-.695,2.005,2.49,oz-.014,12,2);
  b("breadInk",ox,2.53,1.94,3.36,.09,1.82);
  b("breadCopper",ox+.60,2.77,2.40,.46,.46,.44);
  b("breadCoal",ox,1.30,1.968,1.34,1.082,.045);
  front("breadCopper",ox-.57,.795,ox+.57,.917,1.934);
  front("breadFire",ox-.52,.802,ox+.52,.859,1.924);
  b("breadSlate",ox,.764,1.68,1.6,.06,1.25);
  for(const x of [ox-ir-.11,ox+ir+.11])b("breadStone",x,.966,oz-.042,.22,.35,.23);
  const pt=(theta,r,z)=>[ox+r*Math.cos(theta),sp+r*Math.sin(theta),z];
  for(let i=0;i<13;i++){
    const a=i*Math.PI/13+.011,b=(i+1)*Math.PI/13-.011;
    quad(i%3===1?"breadPine":"breadCopper",[pt(a,ir,oz-.085),pt(b,ir,oz-.085),pt(b,orr,oz-.085),pt(a,orr,oz-.085)]);
    const c=i*Math.PI/13,d=(i+1)*Math.PI/13;
    quad("breadCoal",[pt(c,ir,oz-.078),pt(c,ir,1.97),pt(d,ir,1.97),pt(d,ir,oz-.078)]);
    quad("breadTile",[pt(c,orr,oz-.005),pt(d,orr,oz-.005),[ox+orr*Math.cos(d),2.022,oz-.005],[ox+orr*Math.cos(c),2.022,oz-.005]]);
    quad("breadInk",[pt(a,orr,oz-.084),pt(b,orr,oz-.084),pt(b,orr,oz+.05),pt(a,orr,oz+.05)]);
  }
  // Split oak and coals at the back leave the stone baker's ledge visible in front.
  for(let i=0;i<5;i++){
    const x=ox-.48+i*.22;
    bar("breadCoal",[x-.10,.812,1.58],[x+.09,.809,1.87],.102);
    quad("breadFire",[[x-.092,.811,1.853],[x+.011,1.12+(i%2)*.14,1.853],[x+.095,.811,1.853]]);
    quad("breadFlame",[[x-.052,.814,1.843],[x+.015,1.01+(i%2)*.05,1.843],[x+.055,.814,1.843]]);
  }

  const counterX=-2.365,counterZ=-.695;
  b("breadWalnut",counterX,.48,counterZ,2.75,.93,.90);
  for(let i=0;i<8;i++)b(i%2?"breadPine":"breadWalnut",-3.57+i*.343,.47,-1.157,.318,.78,.031);
  b("breadHoney",counterX,.988,counterZ,2.83,.103,.99);
  for(const x of [-3.61,-1.13])b("breadCopper",x,.49,-1.18,.060,.80,.018);
  b("breadMilk",counterX-.05,1.045,counterZ,2.53,.010,.76);
  // Low porcelain platters separate rye rounds, crusty split rolls and the braided loaf.
  function pan(x,z,w,d){
    b("breadTeal",x,1.063,z,w,.033,d);
    b("breadMilk",x,1.086,z,w-.045,.015,d-.042);
  }
  pan(-3.30,-.71,.76,.64);pan(-2.39,-.69,.90,.69);pan(-1.49,-.70,.69,.62);
  function loaf(cx,y,cz,rx,rz,h,tone){
    const seg=16,rings=[[0,.73],[.18,1],[.54,.93],[.81,.70],[.96,.35],[1,.055]];
    for(let row=1;row<rings.length;row++){
      const p=(r,i)=>{
        const theta=2*Math.PI*i/seg;
        const waviness=1+.027*Math.sin(3*theta+.6)+.013*Math.cos(5*theta);
        return [cx+rx*r[1]*Math.cos(theta)*waviness,y+h*r[0],cz+rz*r[1]*Math.sin(theta)*waviness];
      };
      for(let i=0;i<seg;i++)quad(row===1?"breadCrust":tone,[p(rings[row-1],i),p(rings[row],i),p(rings[row],i+1),p(rings[row-1],i+1)]);
    }
    // The split in the crust follows the crown and opens toward the shopper.
    const crust=(u,v,lift=0)=>{
      const radius=Math.hypot(u,v);
      const upper=rings.slice(1);
      let elevation=1;
      for(let i=1;i<upper.length;i++){
        const [h0,r0]=upper[i-1],[h1,r1]=upper[i];
        if(radius<=r0 && radius>r1){elevation=h0+(h1-h0)*(r0-radius)/(r0-r1);break;}
      }
      return [cx+u*rx,y+h*elevation+lift,cz+v*rz];
    };
    function score(x0,z0,x1,z1,width){
      const dx=x1-x0,dz=z1-z0,length=Math.hypot(dx,dz),nx=-dz/length,nz=dx/length;
      for(let i=0;i<9;i++){
        const ridge=(j,side,w)=>{
          const t=j/9,open=(.10+.90*Math.sin(t*Math.PI))*width*side*w;
          return crust(x0+t*dx+nx*open,z0+t*dz+nz*open,.010+(w<1?.004:0));
        };
        for(const [color,w] of [["breadCut",1],["breadFlour",.46]])
          quad(color,[ridge(i,-1,w),ridge(i,1,w),ridge(i+1,1,w),ridge(i+1,-1,w)]);
      }
    }
    if(rx>rz*1.5){
      for(const ux of [-.45,0,.45])score(ux-.12,-.74,ux+.14,.59,.078);
    }else{
      score(-.64,-.57,.61,.56,.112);
      score(-.61,.57,.60,-.59,.105);
    }
    for(let i=0;i<22;i++){
      const angle=i*2.39996,r=.79*Math.sqrt((i+.2)/22),u=r*Math.cos(angle),v=r*Math.sin(angle);
      quad(i%3?"breadGold":"breadFlour",[crust(u-.010,v-.021,.007),crust(u+.014,v+.020,.007),crust(u+.026,v-.016,.007)]);
    }
  }
  loaf(-3.31,1.10,-.70,.313,.266,.23,"breadGold");
  for(let i=0;i<3;i++)loaf(-2.38+(i%2)*.044,1.105,-.90+i*.204,.347,.103,.122,"breadGold");
  // Three tapered dough ropes weave around the axis of the glazed plait.
  for(let strand=0;strand<3;strand++){
    function braid(t,a){
      const theta=t*3.5*Math.PI+strand*2*Math.PI/3;
      const taper=.23+.77*Math.sin(t*Math.PI)**.55;
      return [-1.79+t*.60,1.169+taper*(.032*Math.cos(theta)+.062*Math.sin(a)),
        -.69+taper*(.074*Math.sin(theta)+.068*Math.cos(a))];
    }
    for(let i=0;i<20;i++)for(let j=0;j<8;j++){
      const a=j*Math.PI/4,b=(j+1)*Math.PI/4;
      quad(strand===1?"breadCrust":"breadGold",[braid(i/20,a),braid(i/20,b),braid((i+1)/20,b),braid((i+1)/20,a)]);
    }
  }
  loaf(ox-.03,.82,1.39,.32,.19,.14,"breadGold");
  bar("breadPine",[-.80,.18,1.15],[-.99,2.11,1.92],.059);
  b("breadCopper",-.83,.29,1.21,.27,.35,.080);

  // A green painted menu on the wall behind the counter identifies the day's loaves.
  b("breadWalnut",-4.03,1.71,-.49,.10,1.17,1.87);
  b("breadTeal",-3.964,1.71,-.49,.031,1.075,1.78);
  const menu=mesh("bakery-menu-paint");
  paintLetters(menu,"PAO DO DIA",0,2.025,0,.146,"breadMilk");
  for(const [a,b] of [[[-1.099,2.201],[-1.073,2.225]],[[-1.073,2.225],[-1.036,2.207]],[[-1.036,2.207],[-1.009,2.223]]])
    bar("breadFlour",[-3.938,a[1],a[0]],[-3.938,b[1],b[0]],.010);
  paintLetters(menu,"BROA",-.24,1.679,0,.107,"breadFlour");
  paintLetters(menu,"TRIGO",-.18,1.43,0,.104,"breadFlour");
  paintLetters(menu,"2,40",.51,1.679,0,.099,"breadMilk");
  paintLetters(menu,"1,20",.51,1.43,0,.099,"breadMilk");
  for(const f of menu.faces)quad(f.material,f.indices.map(i=>[-3.941,menu.vertices[i][1],-.49+menu.vertices[i][0]]));
  b("breadCopper",-3.94,1.944,-.49,.007,.019,1.43);
  // Delivery trays and rolled flour sacks frame the second, street-level exit.
  for(const x of [3.51,3.97])for(const z of [-.81,.54])b("breadTeal",x,.78,z,.055,1.56,.055);
  for(const h of [.18,.70,1.19,1.57])b("breadPine",3.74,h,-.135,.60,.068,1.49);
  for(const z of [-.57,-.14,.31]){
    b("breadMilk",3.75,.393,z,.40,.37,.342);
    b("breadCopper",3.75,.59,z,.31,.035,.06);
  }
  for(const z of [-.55,-.09,.35]){
    b("breadPine",3.75,.828,z,.46,.20,.38);
    b("breadWalnut",3.504,.84,z,.025,.040,.39);
  }
  b("breadTeal",2.60,2.43,3.065,2.03,.139,.21);
  b("breadInk",2.60,2.65,3.113,1.39,.27,.055);
  paintLetters(model,"ENTREGAS",2.60,2.585,3.147,.133,"breadMilk",true);
  b("breadWalnut",.74,1.61,3.115,1.58,.385,.065);
  b("breadInk",.74,1.61,3.153,1.52,.324,.018);
  paintLetters(model,"ENTREGAS",.74,1.54,3.173,.135,"breadMilk",true);
  b("breadTeal",.73,1.69,2.854,1.52,.32,.045);
  paintLetters(model,"SAIDA",.59,1.621,2.824,.129,"breadMilk");
  bar("breadMilk",[.555,1.772,2.819],[.616,1.819,2.819],.012);
  front("breadMilk",1.06,1.662,1.25,1.700,2.818);
  quad("breadMilk",[[1.244,1.612,2.818],[1.244,1.757,2.818],[1.366,1.683,2.818]]);
}

export function padariaDoMercado(scene){
  const original=scene.instances.find(i=>i.mesh==="lisbon-casa-do-azulejo" && i.position[0]===27 && i.position[2]===-8.1);
  const house=scene.meshes.find(m=>m.id===original.mesh);
  const bakery=mesh("lisbon-padaria-do-mercado");
  bakery.vertices=house.vertices.slice();
  bakery.faces=house.faces.filter(f=>f.indices.every(i=>house.vertices[i][1]>=3.05));
  furnish(bakery);
  const materials={...scene.materials};
  for(const [id,color] of Object.entries(colours))materials[id]={color};
  return {...scene,materials,meshes:[...scene.meshes,bakery],instances:scene.instances.map(i=>i===original?{...i,mesh:bakery.id}:i)};
}

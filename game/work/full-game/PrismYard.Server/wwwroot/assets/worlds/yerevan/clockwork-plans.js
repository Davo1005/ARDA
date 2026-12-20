import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const green="clock-deepgreen",teal="clock-jade",ink="clock-ink",paper="clock-enamel",
  gold="clock-honey",brass="ffBrass",ice="flGlow",red="clock-vermilion",dark="flRubber";

// The clockmaker has pinned a cutaway of the courier bird opposite the west door.
// Use millimetres on the paper. Paint only, so the backing still sets depth.
function sheet(m,normal,place,draw){
  const first=m.vertices.length;
  const p=panel(m,v=>v,normal);
  p.fill=(material,...points)=>p.patch(material,points.map(([u,v])=>[u,v,0]));
  draw(p);
  for(let i=first;i<m.vertices.length;i++)m.vertices[i]=place(...m.vertices[i]);
}

function wheel(p,x,y,r,n){
  for(let i=0;i<n;i++){
    const a=i*2*Math.PI/n,c=Math.cos(a),s=Math.sin(a);
    p.brace(brass,x+.74*r*c,y+.74*r*s,x+r*c,y+r*s,r*.31,0);
  }
  p.disk(brass,x,y,0,.875*r,20);
  p.disk(ink,x,y,0,.705*r,20);
  for(const a of [0,Math.PI/3,-Math.PI/3]){
    const h=Math.cos(a)*.74*r,v=Math.sin(a)*.74*r;
    p.brace(gold,x-h,y-v,x+h,y+v,.13*r,0);
  }
  p.disk(paper,x,y,0,r*.29,10);
  p.disk(red,x,y,0,r*.14,8);
}

function dial(p,x,y,r){
  for(const [mat,f] of [[dark,1],[gold,.97],[green,.92],[ink,.80]])
    p.disk(mat,x,y,0,r*f,32);
  for(let i=0;i<24;i++){
    const c=Math.cos(i*Math.PI/12),s=Math.sin(i*Math.PI/12);
    p.brace(i%2?brass:paper,x+.91*r*c,y+.91*r*s,x+.79*r*c,y+.79*r*s,r*(i%2?.022:.042),0);
  }
}

function drawing(p){
  p.rect(dark,0,0,0,3970,1550);
  p.rect(brass,0,0,0,3910,1490);
  p.rect(ink,0,0,0,3864,1450);
  for(const s of [-1,1]){
    p.rect(gold,0,675*s,0,3760,8);
    for(const j of [-1,1]){
      p.disk(brass,1870*s,617*j,0,26,8);
      p.brace(ink,1858*s,608*j,1882*s,626*j,9,0);
    }
  }
  // The regulator on the left unwinds its spring into the bird's tail.
  dial(p,-1250,0,538);
  p.brace(paper,-1250,0,-1404,207,39,0);
  p.brace(paper,-1250,0,-963,149,27,0);
  wheel(p,-1250,0,137,12);
  for(const s of [-1,1]){
    p.fill(brass,[-840,s*49],[-453,s*257],[-120,s*56]);
    p.fill(gold,[-799,s*57],[-465,s*190],[-230,s*68]);
  }
  // A fan of articulated feathers above the exposed escapement.
  const pin=[-178,88];
  const fan=[[-850,294],[-702,457],[-483,571],[-269,619],[-40,594],[179,509],[358,377]];
  for(let i=1;i<fan.length;i++){
    const a=fan[i-1],b=fan[i];
    p.fill(i%2?teal:green,pin,a,b);
    p.brace(gold,...pin,...a,14,0);
    p.brace(paper,...a,...b,14,0);
    p.disk(brass,a[0],a[1],0,18,8);
  }
  p.brace(gold,...pin,...fan.at(-1),14,0);
  p.fill(red,[-290,-73],[145,-85],[-65,-480]);
  p.fill(brass,[-207,-133],[38,-157],[-39,-401]);
  p.fill(gold,[-560,39],[-165,218],[185,206],[476,58],[214,-206],[-76,-224],[-343,-138]);
  p.fill(dark,[-501,36],[-175,185],[155,176],[363,33],[178,-176],[-60,-192],[-325,-111]);
  wheel(p,-174,3,181,12);
  wheel(p,101,-39,104,8);
  p.disk(teal,401,135,0,204,22);
  p.disk(paper,425,130,0,160,20);
  p.fill(gold,[554,164],[969,117],[550,80]);
  p.disk(ink,461,161,0,58,16);
  p.disk(ice,476,179,0,21,10);
  // The machine's scan breaks against the brass shield.
  for(const s of [-1,1]){
    p.brace(red,1020,88,1090,s*295+88,65,0);
    p.brace(gold,984,88,1054,s*295+88,15,0);
    p.brace(ice,1190,67,1410,s*158+67,25,0);
    p.brace(ice,1410,s*158+67,1630,s*158+67,25,0);
    p.brace(ice,1630,s*158+67,1832,67,25,0);
    for(let j=1;j<=3;j++)p.rect(teal,1514+j*62*s,-304,0,37,87);
  }
  p.disk(ice,1514,67,0,133,24);
  p.disk(dark,1514,67,0,91,20);
  p.rect(ice,1514,67,0,31,109);
  // The winding key fits the little wheels stamped into both door linings.
  p.disk(brass,450,-467,0,146,20);
  p.disk(ink,450,-467,0,96,20);
  p.rect(gold,842,-467,0,545,54);
  for(const u of [948,1021,1094])p.rect(brass,u,-509,0,41,121);
  for(const s of [-1,1])p.brace(ice,1150,68,1210,68+s*79,12,0);
}

function escutcheon(p){
  p.rect(dark,0,0,0,172,994);
  p.rect(brass,0,0,0,157,975);
  p.rect(green,0,0,0,142,950);
  for(const s of [-1,1]){
    p.disk(gold,0,s*439,0,13,10);
    p.rect(gold,0,s*252,0,9,319);
    p.fill(paper,[0,s*368],[-32,s*286],[32,s*286]);
    for(let i=0;i<3;i++)p.rect(brass,24,s*(156+i*27),0,52,13);
  }
  wheel(p,0,0,61,9);
}

export function clockworkPlans(){
  const m=mesh("nutfall-plans");
  m.decoration=true;
  sheet(m,-1,(u,v)=>[-12.162,2.06+v*.001,32.32-u*.001],drawing);
  for(const [z,side] of [[31.686,1],[33.424,-1]]){
    sheet(m,side,(u,v)=>[-20+u*.001,1.311+v*.001,z+side*.00015],escutcheon);
  }
  for(const face of m.faces)face.decal=true;
  return m;
}

import {box, face, mesh, strut} from "../../depot/geometry.js";
import {punchmark} from "./punchmark.js";

// A pair of cut-paper-style wall paintings, composed directly on the west-facing brick returns.
export function paintedLane() {
  const art = mesh("melbourne-feather-press-lane");
  function paint(z, width, height, shapes) {
    box(art,"muralInk",16.965,height/2+.31,z,.045,height,width);
    let layer = 0;
    for (const [material, outline] of shapes) {
      const x = 16.933 - .004 * layer++;
      face(art,material,outline.map(([u,v]) => [x,.31+height*v,z+width*u]));
    }
  }
  const feathers = [
    ["plum",[[-.49,.06],[-.49,.68],[-.22,.81],[.02,.39]]],
    ["jade",[[-.49,.05],[-.33,.47],[.40,.81],[.14,.40]]],
    ["coral",[[-.36,.22],[-.14,.58],[.38,.88],[.18,.59]]],
    ["chalk",[[-.30,.28],[-.08,.63],[.29,.85],[.12,.65]]],
    ["pollen",[[-.24,.31],[-.04,.59],[.02,.61],[-.12,.38]]],
    ["jade",[[.09,.66],[.22,.84],[.42,.76],[.29,.67]]],
    ["pollen",[[.23,.84],[.25,.96],[.31,.86]]],
    ["pollen",[[.27,.82],[.33,.94],[.34,.80]]],
    ["coral",[[.33,.78],[.447,.70],[.37,.65]]],
    ["muralInk",[[.292,.776],[.303,.803],[.311,.776]]],
    ["pollen",[[-.48,.84],[-.42,.93],[-.36,.84],[-.42,.75]]]
  ];
  paint(4,15.2,4.9,feathers);
  const ribbon = [];
  const colors=["jade","pollen","coral","plum"];
  for(let i=0;i<8;i++) {
    const u=-.48+i*.12, v=.40+.18*Math.sin(i*.9);
    ribbon.push([colors[i%4],[[u,v],[u+.09,v+.29],[u+.18,v+.22],[u+.068,v-.10]]]);
  }
  paint(-10,8.4,3.7,ribbon);
  return art;
}

export function tramCar(stop) {
  const tram = mesh("melbourne-fern-and-cream-tram");
  const {x,z,w,d} = stop;
  box(tram,"ink",x,.36,z,2.20,.52,8.45);
  box(tram,"green",x,1.12,z,w,1.16,d);
  box(tram,"ecru",x,2.03,z,w,1.08,d);
  box(tram,"copper",x,1.50,z,w+.04,.08,d+.04);
  box(tram,"green",x,2.78,z,w+.14,.34,d+.12);
  box(tram,"mint",x,3,z,2.40,.23,9.92);
  for (const side of [-1,1]) {
    for (let bay=0;bay<9;bay++) {
      const cz=z+(bay-4)*1.05;
      box(tram,"ink",x+side*1.31,2.09,cz,.04,.85,.86);
      box(tram,"pane",x+side*1.34,2.09,cz,.025,.68,.71);
      box(tram,"glint",x+side*1.36,2.36,cz,.02,.08,.71);
      if(bay===4){
        const first=tram.faces.length;
        box(tram,"copper",x+side*1.36,1.07,cz,.025,.80,.83);
        // Replace only the outward face. Keep the back and four returns.
        tram.faces.splice(first+(side<0?2:3),1);
        punchmark(tram,x,cz,side);
      }
    }
    const end=z+side*d/2;
    box(tram,"ink",x,2.12,end,2.16,.86,.05);
    for(const dx of [-.69,0,.69]) box(tram,"pane",x+dx,2.13,end+side*.034,.60,.69,.025);
    box(tram,"gold",x,1.12,end+side*.05,.27,.26,.08);
    box(tram,"steel",x,.57,end+side*.11,2.34,.12,.15);
  }
  strut(tram,"ink",[x,3.13,z-2.6],[x,4.92,z+.2],.09);
  strut(tram,"ink",[x,4.92,z+.2],[x,3.13,z+2.7],.09);
  strut(tram,"steel",[x-.44,4.92,z+.2],[x+.44,4.92,z+.2],.065);
  return tram;
}

export function signalBeacon(base) {
  const tower=mesh("melbourne-split-dial-beacon"), {x,z}=base;
  box(tower,"brick",x,1.6,z,3.6,3.2,3);
  box(tower,"ecru",x,3.24,z,3.74,.21,3.12);
  box(tower,"ink",x,6.89,z,1.62,7.10,1.62);
  for(const side of [-1,1]) {
    box(tower,"shell",x+side*.88,6.85,z,.24,7.15,1.85);
    box(tower,"copper",x+side*1.20,10.72,z,.25,2.35,.92);
    strut(tower,"copper",[x+side*1.20,11.85,z],[x+side*.67,14.14,z],.21);
  }
  // Four exposed clock faces, with a split copper crown that reads from plaza level.
  for (let side=0;side<4;side++) {
    const yaw = side*Math.PI/2;
    const coord=(u,v,offset)=>[x+u*Math.cos(yaw)+(offset+.57)*Math.sin(yaw),10.82+v,z-u*Math.sin(yaw)+(offset+.57)*Math.cos(yaw)];
    const ring=(radius,offset)=>Array.from({length:20},(_,i)=>{
      const a=i*Math.PI/10;return coord(radius*Math.cos(a),radius*Math.sin(a),offset);
    });
    face(tower,"green",ring(1.07,.53));
    face(tower,"ecru",ring(.87,.55));
    for(let i=0;i<12;i++){
      const a=i*Math.PI/6,c=Math.cos(a),s=Math.sin(a);
      strut(tower,"ink",coord(c*.68,s*.68,.575),coord(c*.79,s*.79,.575),.045);
    }
    strut(tower,"ink",coord(0,0,.596),coord(-.39,.36,.596),.072);
    strut(tower,"coral",coord(0,0,.62),coord(.52,.33,.62),.047);
  }
  strut(tower,"gold",[x,12.05,z],[x,15.6,z],.13);
  return tower;
}

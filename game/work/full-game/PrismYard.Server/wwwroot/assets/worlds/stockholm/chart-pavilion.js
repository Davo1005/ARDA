import {box, face, mesh, strut} from "../../depot/geometry.js";

export const chartMaterials = {
  faluRed: {color:"#974d3c",surface:{kind:"limestone",cell:2,metres:1.3,strength:.29}},
  deepRed: {color:"#683b33",surface:{kind:"limestone",cell:2,metres:1.3,strength:.23}},
  chartSea: {color:"#9abbb2"}, chartSounding: {color:"#c0d3c0"},
  chartIsland: {color:"#e3c996"}, chartCliff: {color:"#928160"},
  chartInk: {color:"#365555"}, chartRoute: {color:"#a75d42"},
  planPaper: {color:"#e7d6b0"}, planShadow: {color:"#baa581"}
};

const center=-6.86, west=-8.72, east=-5.00, front=-10.48, back=-3.68;

function timberHall(m, posts, wall) {
  const halfSpan=2.21, eave=2.94, peak=4.03;
  // Individual boards stop at the sill. The granite street carries on beneath
  // the bevelled threshold and leaves the entrance and side passage at grade.
  for(let i=0;i<12;i++) {
    box(m,i%4===1?"timber":"honey",west+(i+.5)*.31,-.016,(front+back)/2,.304,.055,6.94);
  }
  for(const p of posts) {
    box(m,"dressedStone",p.x,.12,p.z,p.w,.24,p.d);
    box(m,"faluRed",p.x,1.53,p.z,p.w-.055,2.59,p.d-.055);
    box(m,"limewash",p.x,2.74,p.z,p.w+.05,.18,p.d+.05);
    for(const sign of [-1,1]) {
      if(p.z===front && sign<0)continue;
      strut(m,"faluRed",[p.x,2.05,p.z],[p.x,2.78,p.z+sign*.64],.12);
    }
  }
  box(m,"deepRed",wall.x,1.53,wall.z,wall.w,3.06,wall.d);
  for(let i=0;i<18;i++) {
    box(m,i%3===0?"deepRed":"faluRed",west-.07+i*.224,1.53,back-.116,.215,3.06,.04);
  }
  for(const side of [-1,1]) {
    const end=center+side*halfSpan;
    const ridge=[center,peak],lower=[end,eave];
    const z0=front-.49,z1=back+.43;
    const pitch=[[end,eave,z0],[end,eave,z1],[center,peak,z1],[center,peak,z0]];
    face(m,"olderCopper",side<0?pitch:pitch.reverse());
    face(m,"tarredPine",pitch.map(([x,y,z])=>[x,y-.08,z]).reverse());
    box(m,"limewash",end,eave-.105,(z0+z1)/2,.12,.16,z1-z0);
    for(let z=z0+.55;z<z1;z+=.67)
      strut(m,"copper",[end,eave+.022,z],[center,peak+.022,z],.035,.045);
    for(const z of [front,-7.1,back]) {
      strut(m,"honey",[lower[0],lower[1]-.14,z],[ridge[0],ridge[1]-.14,z],.16);
    }
    box(m,"deepRed",center+side*1.86,2.855,(front+back)/2,.20,.20,back-front+.25);
  }
  for(const z of [front,back,-7.1]){
    box(m,"faluRed",center,2.83,z,3.92,.18,.18);
    strut(m,"honey",[center-.59,2.93,z],[center,3.82,z],.085);
    strut(m,"honey",[center+.59,2.93,z],[center,3.82,z],.085);
  }
  box(m,"copper",center,peak,(front+back)/2,.12,.095,back-front+.98);
}

function compass(m,x,y,z,r) {
  const rim=Array.from({length:24},(_,i)=>{
    const angle=i*Math.PI/12;return [x+r*Math.cos(angle),y+r*Math.sin(angle),z];
  });
  for(let i=0;i<rim.length;i++)strut(m,"brass",rim[i],rim[(i+1)%rim.length],r*.065);
  for(let i=0;i<8;i++) {
    const a=i*Math.PI/4, tip=r*(i%2?.62:.91), tipX=x+tip*Math.sin(a),tipY=y+tip*Math.cos(a);
    const dx=.095*r*Math.cos(a), dy=-.095*r*Math.sin(a);
    face(m,"brass",[[x+dx,y+dy,z-.009],[tipX,tipY,z-.009],[x,y,z-.009]]);
    face(m,"chartInk",[[x,y,z-.009],[tipX,tipY,z-.009],[x-dx,y-dy,z-.009]]);
  }
}

function archipelago(m) {
  const z=back-.18, y=1.92;
  box(m,"tarredPine",center,y,z,3.38,1.77,.10);
  box(m,"planPaper",center,y,z-.057,3.27,1.66,.019);
  box(m,"chartSea",center,y,z-.073,3.15,1.54,.014);
  const ink=z-.083;
  for(let i=-3;i<=3;i++)
    box(m,"chartSounding",center+i*.46,y,ink,.009,1.50,.008);
  for(let i=-1;i<=1;i++)
    box(m,"chartSounding",center,y+i*.38,ink,3.10,.009,.008);
  // Three print passes describe the shallows, rock edge and dry land of each
  // skerry. Offsetting the contours leaves a visible shore on the small chart.
  const islands=[[-1.24,.39,.28,.17],[-.87,.42,.17,.11],[-1.06,.18,.13,.085],
    [-.68,-.10,.44,.19],[-.87,-.36,.21,.12],[-.43,-.37,.18,.095],
    [-.27,.27,.25,.12],[.01,.46,.16,.084],[.11,.23,.115,.063],
    [.43,-.17,.33,.17],[.76,-.33,.14,.08],[.94,.15,.23,.105],
    [1.22,.34,.17,.085],[.72,.44,.095,.062]];
  for(const [index,[dx,dy,rx,ry]] of islands.entries()) {
    for(const [material,size,layer] of [["chartSounding",1.20,.012],["chartCliff",1,.015],["chartIsland",.85,.018]]){
      const origin=[center+dx,y+dy,ink-layer];
      const edge=Array.from({length:18},(_,i)=>{
        const a=i*Math.PI/9;
        const coast=1+.14*Math.cos(3*a+.9*index)+.14*Math.sin(5*a+index);
        const ex=rx*Math.cos(a)*coast, ey=ry*Math.sin(a)*coast;
        return [origin[0]+size*(ex+ey*.35),origin[1]+size*(ey+ex*.22),origin[2]];
      });
      for(let i=0;i<edge.length;i++)face(m,material,[origin,edge[(i+1)%edge.length],edge[i]]);

    }
  }
  const channel=[[-1.48,-.64],[-1.25,-.42],[-1.15,-.12],[-.88,.09],[-.48,.17],
    [-.20,.01],[.15,.03],[.41,.18],[.64,.24],[.85,.34],[.98,.54]];
  for(let i=1;i<channel.length;i++){
    const [a,b]=channel[i-1],[c,d]=channel[i];
    strut(m,"chartRoute",[center+a,y+b,ink-.025],[center+c,y+d,ink-.025],.018);
  }
  // Depth numerals, buoy marks and a divided scale lend the drawing its paper scale.
  const digits={
    "2":[[-.04,.04],[0,.06],[.035,.035],[.015,.01],[-.04,-.055],[.04,-.055]],
    "4":[[.016,-.06],[.016,.056],[-.04,-.017],[.043,-.017]],
    "6":[[.025,.06],[-.02,.03],[-.041,-.025],[-.012,-.058],[.027,-.048],[.037,-.014],[.007,.005],[-.031,-.007]],
    "7":[[-.04,.055],[.04,.055],[-.019,-.06]]
  };
  for(const [symbol,dx,dy] of [["6",-1.29,.01],["4",-.67,.22],["7",-.31,.48],["2",.21,-.43],["4",.68,.03],["6",1.24,-.035]]){
    const line=digits[symbol];
    for(let i=1;i<line.length;i++){
      const point=([u,v])=>[center+dx+u,y+dy+v,ink-.022];
      strut(m,"chartInk",point(line[i-1]),point(line[i]),.008);
    }
  }
  for(let i=0;i<6;i++)
    box(m,i%2?"chartInk":"planPaper",center-.98+i*.10,y-.665,ink-.02,.1,.029,.005);
  compass(m,center+1.17,y-.39,ink-.026,.218);
  for(const x of [center-1.64,center+1.64])
    for(const cy of [y-.82,y+.82])box(m,"brass",x,cy,z-.086,.05,.05,.019);
}

function chartRoll(m,x,y,z,length,r) {
  const ends=[x-length/2,x+length/2].map(ex=>
    Array.from({length:12},(_,i)=>[ex,y+r*Math.cos(i*Math.PI/6),z+r*Math.sin(i*Math.PI/6)]));
  for(let i=0;i<12;i++){
    const j=(i+1)%12;
    face(m,i<4?"planPaper":"planShadow",[ends[0][i],ends[0][j],ends[1][j],ends[1][i]]);
  }
  for(const ring of ends)face(m,"planShadow",ring);
  box(m,"brass",x,y+r,z,.045,.023,r*.80);
}

function workbench(m,table,chest) {
  box(m,"honey",table.x,.925,table.z,table.w,.14,table.d);
  for(const dx of [-1.19,1.19])for(const dz of [-.35,.35])
    box(m,"tarredPine",table.x+dx,.44,table.z+dz,.13,.88,.13);
  box(m,"faluRed",table.x,.75,table.z,table.w-.10,.22,table.d-.10);
  box(m,"planPaper",table.x-.47,1.005,table.z-.08,1.28,.014,.54);
  strut(m,"brass",[table.x-.99,1.022,table.z-.23],[table.x-.03,1.022,table.z+.065],.039);
  for(const dx of [-.17,.15])strut(m,"chartInk",[table.x-.42,1.025,table.z+.10],[table.x-.42+dx,1.025,table.z-.13],.02);
  chartRoll(m,table.x+.68,1.08,table.z-.16,.87,.085);
  chartRoll(m,table.x+.70,1.09,table.z+.06,1.02,.095);
  box(m,"deepRed",chest.x,.63,chest.z,chest.w,1.25,chest.d);
  const side=chest.x+chest.w/2;
  for(let i=0;i<5;i++){
    const y=.20+i*.215;
    box(m,"honey",side+.015,y,chest.z,.040,.195,chest.d-.13);
    for(const dz of [-.39,.39])
      strut(m,"brass",[side+.055,y,chest.z+dz-.070],[side+.055,y,chest.z+dz+.070],.038);
  }
  box(m,"timber",chest.x,1.30,chest.z,chest.w+.08,.096,chest.d+.08);
  for(const [dz,r] of [[-.37,.09],[-.11,.115],[.16,.075]])
    chartRoll(m,chest.x,1.35+r,chest.z+dz,.66,r);
}

// Painted lettering on the street beam identifies the map shop from the quay.
function chartSign(m) {
  const letters=[
    [[[.76,1],[.15,1],[.06,.84],[.12,.66],[.67,.53],[.77,.34],[.68,.08],[.05,.08]]],
    [[[.8,1],[.8,.23],[.65,.08],[.29,.08],[.12,.21]]],
    [[[.18,.08],[.03,.26],[.03,.82],[.18,1],[.64,1],[.79,.83],[.79,.26],[.64,.08],[.18,.08]],[[.25,1.17],[.25,1.26]],[[.58,1.17],[.58,1.26]]],
    [[[.05,.06],[.05,1]],[[.76,1],[.05,.5],[.77,.07]]],
    [[[.17,.08],[.03,.24],[.03,.84],[.17,1],[.64,1],[.78,.84],[.78,.24],[.64,.08],[.17,.08]]],
    [[[.04,.06],[.04,1],[.58,1],[.74,.85],[.74,.67],[.57,.52],[.04,.52]],[[.46,.52],[.78,.06]]],
    [[[0,1],[.82,1]],[[.41,1],[.41,.06]]]
  ];
  box(m,"tarredPine",center,2.65,front-.135,2.26,.44,.105);
  for(let n=0;n<letters.length;n++){
    for(const stroke of letters[n]){
      const point=([u,v])=>[center-.97+n*.285+u*.218,2.498+v*.248,front-.20];
      for(let i=1;i<stroke.length;i++)strut(m,"linen",point(stroke[i-1]),point(stroke[i]),.022);
    }
  }
}

function quayLantern(m) {
  const x=east+.02,z=-7.08;
  strut(m,"iron",[x,2.71,z],[x+.55,2.71,z],.055);
  strut(m,"iron",[x+.55,2.71,z],[x+.55,2.42,z],.034);
  const corners=(y,r)=>Array.from({length:6},(_,i)=>[x+.55+r*Math.cos(i*Math.PI/3),y,z+r*Math.sin(i*Math.PI/3)]);
  const rim=corners(2.38,.19),base=corners(1.96,.13);
  for(let i=0;i<6;i++){
    const j=(i+1)%6;
    face(m,"lampGlass",[base[i],rim[i],rim[j],base[j]]);
    face(m,"olderCopper",[rim[j],rim[i],[x+.55,2.51,z]]);
    face(m,"iron",[base[i],base[j],[x+.55,1.89,z]]);
    strut(m,"iron",base[i],rim[i],.021);
  }
}

export function makeChartPavilion(layout) {
  const m=mesh("stockholm-chartmakers-pavilion");
  const blocks=layout.blocks.filter(b=>b.kind==="chart-workshop");
  const get=id=>blocks.find(b=>b.id===id);
  timberHall(m,blocks.filter(b=>b.id.endsWith("-post")),get("chart-gable"));
  compass(m,center,3.39,front-.14,.35);
  chartSign(m);
  quayLantern(m);
  archipelago(m);
  workbench(m,get("chart-drawing-table"),get("chart-paper-chest"));
  return m;
}

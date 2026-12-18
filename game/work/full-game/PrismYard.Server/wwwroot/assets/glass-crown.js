import {box,face,instance,mesh,strut} from "./depot/geometry.js";

const iron="flIron",steel="flSteel",copper="flCopper",brass="brassLight",rim="paleZinc",
  gasket="flRubber",lead="patinaDeep",light="flGlow",lamp="flLamp",cream="cwLinen",
  brick="cwOchre",green="cwGlassDeep",jade="cwGlassJade",pale="cwGlassMint",plum="cwPetal",
  paper="cwPaper",leaf="cwLeaf",leafBack="cwLeafDark",ink="cwInk";
const tau=2*Math.PI;
const ring=(n,point)=>Array.from({length:n},(_,i)=>point(i*tau/n));

function glassCrown(m,fitVentStay){
  const x=-.65;
  const point=(a,r,y)=>[x+6.35*r*Math.cos(a),y,4.32*r*Math.sin(a)];
  const sill=(a,r)=>7.96-.224*Math.abs(4.32*r*Math.sin(a));
  for(let k=0;k<16;k++){
    const a=k*tau/16,b=(k+1)*tau/16;
    const joint=(t,h,r=1)=>point(a+(b-a)*t,r,h);
    const band=(material,r1,h1,r2,h2)=>face(m,material,[point(a,r1,h1),point(b,r1,h1),point(b,r2,h2),point(a,r2,h2)]);
    face(m,lead,[point(a,1,sill(a,1)-.04),point(b,1,sill(b,1)-.04),point(b,1,8.21),point(a,1,8.21)]);
    band(brass,1,8.21,1.018,8.32);
    band(lead,1.018,8.32,1.008,8.45);
    strut(m,lead,point(a,1.001,8.35),point(a,1.001,10.03),.11);
    // Arched, leaded clerestory. Gaps below alternating fanlights admit air.
    if(k%3!==1)face(m,k%2?green:jade,[joint(.055,8.39),joint(.945,8.39),joint(.945,9.24),joint(.055,9.24)]);
    const arch=[joint(.04,9.28),joint(.18,9.64),joint(.5,9.91),joint(.82,9.64),joint(.96,9.28)];
    for(let i=0;i<4;i++){
      face(m,[jade,pale,green,jade][(k+i)%4],[joint(.5,9.28),arch[i],arch[i+1]]);
      const rail=[arch[i],arch[i+1]].map(([u,h,z])=>[x+(u-x)*1.002,h,z*1.002]);
      face(m,brass,[rail[0],rail[1],...rail.slice().reverse().map(([u,h,z])=>[u,h+.042,z])]);
    }
    strut(m,lead,joint(.01,9.25),joint(.99,9.25),.069);
    strut(m,lead,point(a,1.015,10.03),point(b,1.015,10.03),.158);
  }
  // Each roof light opens on its own hinge. The controller has spread two
  // leaves around the east blower. The remaining curved glass petals drain
  // into the original hall through the continuous copper sill.
  const sections=[0,.28,.59,.83,1];
  for(let i=0;i<8;i++){
    const a=(i+.5)*tau/8,open=i===0||i===7;
    const edge=(t,side)=>{
      const width=(1-.95*t*t)*.382;
      const bend=.09*Math.sin(Math.PI*t);
      const r=open ? 1+.53*t : 1-.37*t+.08*Math.sin(Math.PI*t);
      const h=open?10.04+1.35*Math.sin(Math.PI*t*.82):10.04+3.44*t;
      return point(a+side*width+.054*t,r+(side===0?bend:0),h+(side===0?.24*Math.sin(Math.PI*t):0));
    };
    for(let j=0;j<sections.length-1;j++){
      const t=sections[j],u=sections[j+1];
      for(const side of [-1,1]){
        const colour=side===1?(i%3===1?green:jade):(i%3===0?pale:jade);
        const inner=edge(t,0),upper=edge(u,0),outer=edge(t,side),tip=edge(u,side);
        if(j===1||j===2){
          // A tapered pane on either side of the midrib forms one leaf-shaped
          // cut of honey or pale glass. Its lead lines meet the section joints.
          const inset=(a,b,f)=>a.map((n,k)=>n+(b[k]-n)*f);
          const lo=inset(inner,outer,j===1?.09:.55),hi=inset(upper,tip,j===1?.55:.09);
          face(m,colour,[outer,tip,hi,lo]);
          face(m,i%3===1?"cwGlassHoney":pale,[lo,hi,upper,inner]);
        }else face(m,colour,[outer,tip,upper,inner]);
        strut(m,lead,edge(t,side),edge(u,side),.078);
        if(j===1||j===2){
          const pane=[edge(t,side),edge(t,0),edge(t+.013,0),edge(t+.013,side)];
          face(m,rim,pane.map(([u,h,z])=>[x+(u-x)*1.001,h+.008,z*1.001]));
        }
      }
      strut(m,brass,edge(t,0),edge(u,0),.096);
    }
    strut(m,brass,edge(1,-1),edge(1,1),.093);
    if(open){
      const anchor=point(a,.83,9.58),tip=edge(.66,0);
      const piston=anchor.map((n,j)=>n+(tip[j]-n)*.57);
      strut(m,iron,anchor,piston,.32);
      strut(m,rim,piston,tip,.147);
      if(i===0)fitVentStay?.(m,point(Math.PI/4,1.018,8.32),edge(.83,1));
    }
  }
}

function climateFan(m){
  const cx=6.87,cy=13.27,cz=.19,r=2.04;
  const at=(a,radius,depth)=>[cx+depth,cy+radius*Math.sin(a),cz+radius*Math.cos(a)];
  for(const side of [-1,1]){
    const p=[cx,12.14,cz+side*1.26],q=[cx-.89,7.96-.224*Math.abs(cz+side*1.97)+.06,cz+side*1.97];
    box(m,steel,q[0],q[1],q[2],.94,.19,.57);
    box(m,steel,cx+1.09,7.96-.224*Math.abs(cz+side*1.24),cz+side*1.24,.81,.19,.53);
    strut(m,iron,q,p,.34);
    strut(m,steel,[cx+1.09,7.96-.224*Math.abs(cz+side*1.24),cz+side*1.24],p,.19);
    box(m,iron,cx,12.14,cz+side*1.26,1.24,.39,.36);
  }
  for(let j=0;j<24;j++){
    const a=j*tau/24,b=(j+1)*tau/24;
    const band=(material,ra,rb,da,db)=>face(m,material,[at(a,ra,da),at(b,ra,da),at(b,rb,db),at(a,rb,db)]);
    band(j%6===1?brick:iron,r,r,-.55,.55);
    band(gasket,r-.22,r-.22,-.54,.54);
    for(const s of [-1,1]){
      band(j%6<2?brass:rim,r,r-.22,s*.55,s*.55);
      band(j%6===0?lamp:steel,.49,.27,s*.42,s*.47);
    }
  }
  // Pitched rotor blades and a stationary three-spoke guard on both faces.
  for(let i=0;i<7;i++){
    const a=i*tau/7;
    face(m,steel,[at(a,.334,-.11),at(a+.14,.331,.13),at(a+.67,r-.245,.20),at(a+.42,r-.225,-.11)]);
    face(m,rim,[at(a+.14,.331,.13),at(a+.24,.364,.17),at(a+.76,r-.332,.21),at(a+.67,r-.245,.20)]);
  }
  for(const s of [-1,1]){
    face(m,iron,ring(12,a=>at(a,.27,s*.471)));
    face(m,light,ring(10,a=>at(a,.11,s*.476)));
    for(let i=0;i<3;i++){
      const a=i*tau/3+Math.PI/6;
      strut(m,iron,at(a,.45,s*.44),at(a+.11,r-.13,s*.563),.07);
    }
  }
  // A separate actuator and supply cable distinguish the installed machine
  // from the conservatory's old openwork glazing.
  box(m,gasket,cx,11.05,cz,1.56,.86,1.26);
  for(const s of [-1,1])for(let i=0;i<5;i++)
    box(m,i===3?lamp:steel,cx+s*.79,10.83+.10*i,cz,.033,.052,.89);
  const route=[[cx,10.72,cz+.47],[cx+.09,9.68,cz+.72],[cx-.44,8.31,cz+1.46],[3.89,8.16,2.28]];
  for(let i=1;i<route.length;i++)strut(m,gasket,route[i-1],route[i],.143);
}

function shelter(m){
  const z=4.68;
  for(const k of [-1,1]){
    const end=z+k*2.52;
    strut(m,iron,[-12,5.36,end],[-14.58,3.953,end],.097);
    strut(m,copper,[-12,4.12,end],[-14.58,3.953,end],.079);
    box(m,steel,-12.07,4.71,end,.22,1.51,.196);
  }
  // Two repaired sailcloth sheets, laced to a bowed perimeter rod.
  const edge=(u,v)=>[-12.04-2.62*u,4.99-.87*u-.19*Math.sin(Math.PI*u)
    -.10*Math.sin(Math.PI*v)+.027*Math.cos(v*12*Math.PI),z+(v-.5)*5.32];
  for(let i=0;i<10;i++){
    const a=i/10,b=(i+1)/10;
    for(let j=0;j<4;j++){
      const lo=j/4,hi=(j+1)/4,c=i===2||i===7?brick:cream;
      face(m,c,[edge(lo,a),edge(hi,a),edge(hi,b),edge(lo,b)]);
    }
    const drop=t=>{const [x,y,s]=edge(1,t);return [x,y-.21-.044*Math.sin(Math.PI*(t-a)*10),s]};
    face(m,i===2||i===7?brick:cream,[edge(1,a),edge(1,b),drop(b),drop((a+b)/2),drop(a)]);
    strut(m,copper,edge(1,a),edge(1,b),.068);
  }
  const collector=[[-6,8.43,2.19],[-7.47,7.59,2.25],[-11.87,7.06,4.5],[-12.04,5.04,4.5],
    [-12.04,4.92,7.67],[-12.04,1.01,7.67]];
  for(let i=1;i<collector.length;i++)strut(m,copper,collector[i-1],collector[i],.123);
  // Ration station occupies the wall below the cloth. Paired refill levels
  // sit behind their guards with the hand pumps mounted in the sill.
  box(m,lead,-12.085,1.899,7.57,.16,2.41,1.29);
  for(const sign of [-1,1]){
    const a=7.57+sign*.27;
    box(m,gasket,-12.172,2.118,a,.032,1.38,.29);
    box(m,jade,-12.19,1.963,a,.014,1.02,.199);
    box(m,brass,-12.19,1.458,a,.014,.066,.257);
    box(m,cream,-12.19,2.608,a,.014,.137,.197);
  }
  // Enamel water-drop marker above the awning and three refill flasks on
  // the sheltered wall. The flask backs and their hooks fit the solid sill.
  strut(m,iron,[-12.04,5.21,7.77],[-14.86,4.88,7.77],.062);
  box(m,iron,-14.83,4.39,7.77,.14,1.04,.85);
  const badge=(mat,shape,d)=>face(m,mat,shape.map(([u,y])=>[-14.91-d,4.39+y,7.77+u]));
  badge(jade,[[-.374,-.438],[.374,-.438],[.374,.438],[-.374,.438]],.005);
  badge(cream,[[0,.34],[-.157,.07],[-.20,-.089],[-.141,-.235],[0,-.303],[.143,-.239],[.2,-.09],[.15,.06]],.011);
  badge(pale,[[.052,.091],[.009,-.021],[.023,-.148],[.091,-.163],[.127,-.085]],.015);
  for(let i=0;i<3;i++){
    const u=2.45+i*.343;
    const plate=(mat,points,x)=>face(m,mat,points.map(([s,y])=>[x,y,u+s]));
    plate(i%2===0?copper:lead,[[-.105,1.229],[-.144,1.309],[-.128,1.725],[-.057,1.839],
      [.061,1.839],[.130,1.721],[.143,1.31],[.098,1.229]],-12.178);
    plate(brass,[[-.069,1.811],[.069,1.811],[.069,1.89],[-.069,1.89]],-12.183);
    box(m,gasket,-12.15,2.011,u,.064,.287,.043);
  }
  box(m,iron,-12.176,1.219,7.57,.038,.278,.984);
  for(const z of [7.31,7.83])box(m,copper,-12.192,1.231,z,.013,.093,.255);
}

// A wall case pairs a pressed bellflower with sediment jars from the same
// bed. Depth increases outwards from the west wall, towards the viewer.
function herbarium(m){
  const z=4.2,p=(u,h,d)=>[-12.171-d,.37+h,z+u];
  const plate=(material,points,d)=>face(m,material,points.map(([u,h])=>p(u,h,d)));
  const rect=(material,u,y,w,h,d)=>plate(material,[[u-w/2,y-h/2],[u+w/2,y-h/2],
    [u+w/2,y+h/2],[u-w/2,y+h/2]],d);
  box(m,"flTimber",-12.108,2.02,z,.17,1.76,2.39);
  rect(lead,0,1.65,2.34,1.71,.028);
  rect(gasket,-.394,1.65,1.435,1.564,.036);
  rect(paper,-.395,1.66,1.34,1.467,.04);
  const branch=(material,stem,w,depth)=>{
    for(let i=1;i<stem.length;i++){
      const [u,y]=stem[i-1],[v,h]=stem[i],length=Math.hypot(v-u,h-y);
      const dx=(y-h)*w/length,dy=(v-u)*w/length;
      plate(material,[[u+dx,y+dy],[v+dx,h+dy],[v-dx,h-dy],[u-dx,y-dy]],depth);
    }
  };
  const stem=[[-.76,1.075],[-.64,1.33],[-.55,1.68],[-.29,1.97],[-.17,2.146],[-.035,2.02]];
  branch(leafBack,stem,.014,.045);
  const blade=(u,y,du,dy,w)=>{
    const len=Math.hypot(du,dy),nx=-dy*w/len,ny=du*w/len;
    const pt=(t,r)=>[u+du*t+r*nx,y+dy*t+r*ny];
    for(const s of [-1,1])plate(s===1?leaf:leafBack,
      [pt(0,0),pt(.19,.65*s),pt(.37,.57*s),pt(.45,1*s),pt(.69,.74*s),pt(1,0),pt(.47,0)],.049);
    branch(pale,[pt(.04,0),pt(.88,0)],.004,.052);
    for(const sign of [-1,1])for(const t of [.30,.53])
      branch("cwVein",[pt(t,0),pt(t+.16,sign*(t<.4?.70:.53))],.005,.053);
  };
  blade(-.63,1.36,-.365,.27,.108);blade(-.577,1.55,.35,.139,.095);
  blade(-.492,1.733,-.288,.28,.077);blade(-.319,1.94,.17,.231,.052);
  const flower=(u,y,s)=>{
    const piece=(mat,ps,d)=>plate(mat,ps.map(([dx,h])=>[u+s*dx,y+s*h]),d);
    piece(plum,[[-.052,.014],[-.105,-.075],[-.126,-.181],[-.213,-.26],[-.114,-.245],[-.046,-.297],
      [.022,-.25],[.115,-.272],[.092,-.19],[.057,-.055],[.025,.0]],.054);
    piece("cwPetalLight",[[-.059,-.031],[-.074,-.143],[-.114,-.245],[-.046,-.297],[-.029,-.17],[.0,-.049]],.057);
    piece("cwPetalDeep",[[.017,-.058],[.016,-.154],[.071,-.248],[.115,-.272],[.063,-.138]],.056);
    piece("cwPetalLight",[[-.064,-.081],[-.124,-.151],[-.190,-.23],[-.141,-.215]],.056);
    piece(brass,[[-.04,-.259],[-.062,-.316],[-.036,-.33],[-.016,-.26]],.058);
    piece(leafBack,[[-.041,.022],[-.071,-.043],[-.038,-.04],[-.018,-.069],[.01,-.037],[.054,-.051],[.033,.010]],.06);
  };
  branch(leafBack,[[-.48,1.77],[-.684,1.94],[-.818,1.949],[-.878,1.84]],.012,.05);
  flower(-.035,2.024,.85);flower(-.88,1.848,.68);
  branch(leafBack,[[-.294,1.974],[-.443,2.123],[-.54,2.146],[-.573,2.114]],.009,.05);
  plate(plum,[[-.575,2.126],[-.612,2.109],[-.633,2.052],[-.603,2.008],[-.565,2.045],[-.553,2.097]],.053);
  // Accession heading reads towards the lane on the outside of the case.
  const lettering=["110011101000100","101010001000100","110011001000100","101010001000100","110011101110111"];
  for(const [row,bits] of lettering.entries())for(const run of bits.matchAll(/1+/g))
    rect(ink,.186-(run.index+run[0].length/2)*.024,2.302-row*.023,run[0].length*.024,.020,.051);
  rect(brass,-.394,2.177,1.20,.013,.051);
  for(let i=0;i<5;i++)rect(i%2?leafBack:brick,-.862+i*.056,1.014,.048,.030,.051);
  for(let i=0;i<9;i++)rect(leafBack,.014+i*.025,1.018,.007,i%4?.020:.041,.053);
  for(const [u,y] of [[-.646,1.364],[-.392,1.833]])rect(cream,u,y,.165,.033,.064);
  rect(ink,.70,1.62,.736,1.50,.038);
  for(const [j,u] of [.539,.856].entries()){
    rect(rim,u,1.67,.189,.923,.046);
    rect(green,u,1.65,.159,.836,.049);
    rect(j?jade:brick,u,j?1.522:1.398,.155,j?.602:.354,.052);
    rect(pale,u-.050,1.68,.022,.68,.054);
    for(let k=0;k<6;k++)rect(cream,u+.044,1.32+.129*k,k%2?.025:.046,.009,.055);
    rect(brass,u,2.132,.189,.086,.057);
    rect(cream,u,1.113,.194,.108,.057);
    for(let i=0;i<=j;i++)rect(ink,u+(i-j/2)*.042,1.115,.015,.060,.061);
  }
  for(const u of [-1.102,1.102])for(const y of [.874,2.427])rect(brass,u,y,.045,.045,.069);
}

export function crownScreen(key,block,index){
  const m=mesh("frontline-screen-"+index),width=Math.max(block.w,block.d);
  const bays=Math.max(1,Math.round(width/1.26)),bay=.93/bays;
  box(m,lead,0,.5,0,.986,.954,.897);
  box(m,gasket,0,.053,0,1,.106,1);
  box(m,steel,0,.947,0,1,.106,.985);
  for(const sign of [-1,1]){
    const patch=(mat,ps)=>face(m,mat,(sign===1?ps:ps.slice().reverse()).map(([u,h,d])=>[u,h,sign*d]));
    const rect=(mat,x,y,w,h,d)=>patch(mat,[[x-w/2,y-h/2,d],[x+w/2,y-h/2,d],[x+w/2,y+h/2,d],[x-w/2,y+h/2,d]]);
    for(let i=0;i<bays;i++){
      const cx=(i+.5-bays/2)*bay;
      rect(gasket,cx,.512,bay*.942,.753,.451);
      rect(steel,cx,.512,bay*.903,.721,.454);
      const tank=cx+bay*.149;
      rect(ink,tank,.512,bay*.426,.592,.458);
      rect(pale,tank,.52,bay*.35,.527,.46);
      const level=.30+.044*((i+index)%4);
      rect(jade,tank,.253+level/2,bay*.348,level,.463);
      rect(cream,tank,.253+level,bay*.344,.013,.466);
      rect(pale,tank-bay*.103,.507,bay*.033,.396,.469);
      for(let k=0;k<6;k++)rect(ink,tank+bay*.116,.301+k*.076,bay*(k%2?.038:.090),.012,.473);
      for(const k of [-1,1]){
        rect(gasket,tank,.52+k*.29,bay*.403,.051,.468);
        rect(brass,tank,.52+k*.301,bay*.369,.026,.474);
      }
      const dx=cx-bay*.279,rad=Math.min(bay*width*.136,block.h*.148);
      const disc=(mat,r,d)=>patch(mat,ring(14,a=>[dx+r*Math.cos(a)/width,.631+r*Math.sin(a)/block.h,d]));
      disc(iron,rad,.46);disc(brass,rad*.87,.464);disc(paper,rad*.70,.468);
      for(let j=0;j<7;j++){
        const a=.1*Math.PI+j*.135*Math.PI;
        const ptr=(angle,r,d)=>[dx+r*rad*Math.cos(angle)/width,.631+r*rad*Math.sin(angle)/block.h,d];
        patch(j<2?brick:ink,[ptr(a-.044,.46,.47),ptr(a+.044,.46,.47),ptr(a+.045,.67,.47),ptr(a-.045,.67,.47)]);
      }
      patch(ink,[[dx-.027*bay,.614,.471],[dx+.028*bay,.624,.471],
        [dx+(i%2?-.057:.074)*bay,.631+rad*.52/block.h,.471]]);
      rect(copper,dx,.481,bay*.037,.093,.461);
      rect(brass,dx+bay*.045,.44,bay*.121,.018,.462);
      rect(copper,dx+bay*.098,.412,bay*.023,.068,.462);
      rect(gasket,dx,.387,bay*.244,.081,.463);
      rect(lamp,dx-bay*.067,.387,bay*.061,.032,.466);
      rect(brass,dx+bay*.035,.387,bay*.101,.026,.466);
      const valve=cx-bay*.22;
      rect(brass,tank,.202,bay*.027,.078,.465);
      rect(copper,(valve+tank)/2,.172,tank-valve,.024,.466);
      rect(brass,valve,.21,bay*.036,.082,.467);
      patch(steel,ring(6,a=>[valve+.053*bay*Math.cos(a),.242+.033*Math.sin(a),.47]));
      patch(brick,[[valve-.10*bay,.22,.474],[valve-.119*bay,.24,.474],
        [valve+.102*bay,.273,.474],[valve+.119*bay,.25,.474]]);
      for(const k of [-1,1]){
        const rail=cx+k*bay*.425;
        rect(iron,rail,.517,bay*.038,.693,.47);
        for(const y of [.202,.814])rect(brass,rail,y,bay*.071,.047,.475);
      }
    }
    box(m,steel,sign*.49,.502,0,.013,.763,.768);
    box(m,gasket,sign*.497,.569,0,.006,.154,.471);
    for(let i=0;i<3;i++)box(m,iron,sign*.496,.288+i*.044,0,.008,.02,.462-.036*i);
  }
  return m;
}

export function addCrownSite(scene,drum){
  const colours={[cream]:"#dcc9a3",[brick]:"#b55b3e",[green]:"#396d69",[jade]:"#69aaa1",
    [pale]:"#b6d6b1",[plum]:"#984e78",cwPetalLight:"#d889ae",cwVein:"#b7ad75",cwPetalDeep:"#743a61",cwGlassHoney:"#c8a46c",[paper]:"#ebdeaa",
    [leaf]:"#67854e",[leafBack]:"#3c6851",[ink]:"#263c42"};
  for(const [id,color] of Object.entries(colours))scene.materials[id]={color};
  const site=mesh("frontline-canopy"),detail=mesh("frontline-workbench");
  scene.fitPressure?.(scene.meshes);
  glassCrown(site,scene.fitVentStay);climateFan(site);shelter(site);herbarium(detail);
  scene.meshes.push(site,detail);
  scene.instances.push(instance(site.id,0,0,0),instance(detail.id,0,0,0));
}

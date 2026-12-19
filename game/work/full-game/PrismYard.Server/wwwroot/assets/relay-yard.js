// Local metres, with +Y up. Keep skyline details above the lanes or outside
// the arena. Street equipment uses a unit box scaled to a server cover block.
import {mesh, box, strut, face, instance} from "./depot/geometry.js";

const iron="flIron", steel="flSteel", black="flRubber", alloy="flAluminium",
  red="relayOxideSteel", cream="relayCanvas", gold="flChalk", glass="flGlass",
  paint="flPaintSteel", ice="flFrost", glow="flGlow", lamp="flLamp", timber="flTimber";

// The tram crew rebuilt the end of the barrier around a traction cabinet.
// Its outer shell, feet and lid use the full collision envelope. The exposed
// end faces the approach from the workshop, the other end meets the tram.
function tractionCabinet(m){
  box(m,iron,0,.51,0,.984,.916,.81);
  box(m,black,0,.057,0,1,.114,1);
  box(m,red,0,.964,0,1,.072,1);
  box(m,steel,0,.904,0,.998,.052,.94);
  for(const s of [-1,1]){
    const panel=(mat,x,y,z,w,h,d)=>box(m,mat,x,y,s*z,w,h,d);
    function decal(mat,z,points){
      const corners=points.map(([x,y])=>[x,y,s*z]);
      face(m,mat,s>0?corners:corners.reverse());
    }
    function stripe(mat,x,y,z,w,h){
      decal(mat,z,[[x-w/2,y-h/2],[x+w/2,y-h/2],[x+w/2,y+h/2],[x-w/2,y+h/2]]);
    }
    for(const x of [-.47,-.143,.47])panel(steel,x,.495,.438,.048,.766,.11);
    panel("relayBlueSteel",-.306,.498,.416,.27,.752,.046);
    for(let i=0;i<7;i++)panel(iron,-.306,.215+i*.049,.45,.197,.024,.044);
    // The manual bypass has been thrown. Its severed pair of lines used
    // to run from the inspection head to the automated relay.
    panel(black,-.306,.69,.453,.176,.225,.038);
    stripe(cream,-.306,.722,.474,.029,.122);
    panel(gold,-.306,.641,.485,.113,.066,.028);
    panel(red,.151,.496,.418,.559,.745,.054);
    stripe(cream,.151,.69,.447,.555,.28);
    stripe(iron,.151,.69,.45,.292,.212);
    for(const [radius,depth,mat] of [[.112,.454,alloy],[.093,.46,black],[.064,.464,glass],[.031,.467,glow]]){
      const ring=[];
      for(let i=0;i<12;i++){
        const angle=i*Math.PI/6;
        ring.push([.151+radius*.77*Math.cos(angle),.69+radius*Math.sin(angle)]);
      }
      decal(mat,depth,ring);
    }
    // A scrap of yellow insulation tape masks the lens on the deck side.
    if(s<0)decal(gold,.471,[[.008,.616],[.047,.548],[.292,.775],[.246,.833]]);
    for(const x of [.038,.246]){
      stripe(black,x,.44,.449,.037,.21);
      panel(alloy,x,.505,.465,.057,.065,.037);
      panel(black,x,.37,.465,.057,.034,.037);
      const end=x===.038?.106:.282;
      strut(m,x===.038?gold:black,[x,.36,s*.467],[end,.271,s*.469],.016);
      strut(m,x===.038?gold:black,[end,.271,s*.469],[end-.024,.207,s*.469],.016);
    }
    stripe(iron,.156,.148,.451,.521,.033);
    for(const x of [-.47,-.143,.47])for(const y of [.18,.823])stripe(alloy,x,y,.496,.019,.025);
  }
  // Toward the free end, a grab bar above diagonal warning bands.
  box(m,red,.488,.493,0,.016,.75,.79);
  for(const z of [-.326,.326])box(m,iron,.492,.679,z,.014,.35,.073);
  box(m,black,.494,.679,0,.008,.211,.58);
  box(m,cream,.495,.679,0,.01,.049,.64);
  for(const z of [-.326,.326])for(const y of [.557,.799])
    face(m,alloy,[[.5,y-.012,z-.024],[.5,y+.012,z-.024],[.5,y+.012,z+.024],[.5,y-.012,z+.024]]);
  box(m,iron,.494,.31,0,.008,.231,.78);
  for(let j=0;j<3;j++){
    const z=-.363+j*.238;
    face(m,gold,[[.5,.218,z],[.5,.399,z+.1],[.5,.399,z+.212],[.5,.218,z+.112]]);
  }
  return m;
}

export function relayScreen(key,block,index) {
  const m=mesh("frontline-screen-"+index);
  const width=Math.max(block.w,block.d);
  const cab=key==="depot";
  if(cab && index===5)return tractionCabinet(m);
  const count=Math.max(1,Math.round(width/(cab?1.31:1.12)));
  const bay=.9/count;
  // The sill, crown and end caps define the exact hit boundary. The recesses
  // behind the salvaged glazing are plated through, including at knee height.
  box(m,iron,0,.52,0,.99,.91,.826);
  box(m,"flConcrete",0,.064,0,1,.128,1);
  box(m,black,0,.931,0,1,.086,.96);
  box(m,cab?red:ice,0,.978,0,.972,.044,.997);
  for(const side of [-1,1]){
    const panel=(mat,x,y,z,w,h,d)=>box(m,mat,x,y,side*z,w,h,d);
    const decal=(mat,z,coords)=>face(m,mat,coords.map(([x,y])=>[x,y,side*z]));
    for(const x of [-.474,.474]){
      panel(steel,x,.512,.449,.047,.768,.095);
      for(const y of [.164,.838])panel(alloy,x,y,.493,.033,.033,.012);
    }
    for(let i=0;i<count;i++){
      const x=(i+.5)*bay-.45;
      if(cab){
        // Tram sides. Irregular sheet metal patches replace the broken panes.
        const boarded=(index+i)%3===0;
        panel(red,x,.513,.426,bay*.986,.75,.049);
        panel(cream,x,.655,.453,bay*.962,.422,.015);
        panel(black,x,.668,.463,bay*.837,.334,.013);
        panel(boarded?steel:glass,x,.666,.47,bay*.786,.28,.012);
        for(const k of [-1,1]){
          if(!boarded)decal("relayGlazedBlue",.48,[
            [x+bay*(k*.182-.136),.544],[x+bay*(k*.182-.026),.544],
            [x+bay*(k*.182+.128),.786],[x+bay*(k*.182+.018),.786]]);
          panel(boarded?iron:alloy,x+k*bay*.175,.665,.483,bay*.019,.291,.015);
        }
        if(boarded){
          decal(alloy,.494,[[x-bay*.408,.554],[x-bay*.408,.597],[x+bay*.41,.785],[x+bay*.41,.742]]);
        }
        panel(cream,x,.388,.453,bay*.985,.034,.016);
        for(let j=0;j<4;j++)panel(iron,x,.207+j*.035,.456,bay*.69,.018,.014);
        panel(index%2?lamp:gold,x+bay*.349,.389,.474,bay*.084,.042,.029);
      }else{
        // Insulated rescue sled panels, webbing and locking buckles.
        panel(paint,x,.51,.43,bay*.976,.734,.055);
        panel(iron,x,.51,.46,bay*.77,.583,.013);
        panel("relayBlueSteel",x,.51,.47,bay*.713,.531,.013);
        for(const k of [-1,1]){
          const u=x+bay*.327*k;
          panel(black,u,.514,.481,bay*.072,.74,.016);
          panel(alloy,u,.357,.492,bay*.122,.086,.013);
          panel(black,u,.357,.499,bay*.088,.037,.002);
        }
        if((index+i)%3===1){
          for(let j=0;j<5;j++)panel(j===2?glow:steel,x,.353+j*.075,.486,bay*.428,.038,.018);
        }else{
          for(const k of [-1,1]){
            decal(ice,.486,[[x,.535],[x+bay*k*.24,.637],[x+bay*k*.147,.461],[x,.385]]);
            decal(paint,.49,[[x,.419],[x+bay*k*.183,.564],[x,.499]]);
          }
        }
      }
    }
  }
  return m;
}

// The original workshop has two steel benches with top crossbars at 2.97 m.
// Anchor each leg to the existing beam and leave the traction wire below.
function transferCrane(m,drum){
  for(const s of [-1,1]){
    const x=6*s;
    box(m,iron,x,3.063,0,1.91,.182,2.68);
    for(const z of [-1.11,1.11]){
      const a=[x,3.12,z],b=[x,5.725,z];
      strut(m,red,a,b,.356);
      box(m,cream,x,3.506,z,.373,.343,.373);
      strut(m,steel,[x,4.4,z],[x-s*1.45,5.74,z],.154);
      strut(m,black,[x,3.19,z],[x,5.47,-z],.076);
      box(m,iron,x,5.693,z,1.02,.26,.661);
      box(m,gold,x,5.756,z,.45,.235,.707);
    }
    // Clamped reinforcement panels enclose the hoist’s original timber box.
    for(const k of [-1,1]){
      box(m,steel,x+k*.955,1.266,0,.042,2.417,2.754);
      box(m,iron,x+k*.982,1.26,0,.021,2.147,2.532);
      for(let i=0;i<7;i++)box(m,steel,x+k*.996,1.273,-1.153+i*.384,.007,1.984,.069);
      for(const y of [.389,2.13])box(m,gold,x+k*.995,y,0,.009,.066,2.538);
      box(m,iron,x,2.217,k*1.438,1.762,.469,.032);
      for(let i=0;i<3;i++)box(m,steel,x,2.082+i*.142,k*1.468,1.45,.051,.047);
    }
    box(m,steel,x,5.842,0,.376,.217,2.62);
  }
  for(const z of [-1.11,1.11]){
    for(const y of [5.94,6.83])box(m,red,0,y,z,14.6,.23,.263);
    for(let i=0;i<16;i++){
      const x=-7.2+i*.9;
      strut(m,red,[x,i%2?6.83:5.94,z],[x+.9,i%2?5.94:6.83,z],.124);
    }
    for(const x of [-7.12,7.12]){
      box(m,iron,x,6.385,z,.233,1.09,.291);
      box(m,lamp,x,6.98,z,.165,.217,.164);
    }
  }
  // A stalled gripper hangs on the machine side of the transfer.
  const x=2.85;
  box(m,iron,x,5.845,0,2.72,.304,2.72);
  box(m,steel,x,6.361,0,1.93,.917,1.55);
  drum(m,black,x,6.355,0,.564,.564,2.764,16);
  drum(m,steel,x,6.355,0,.459,.459,2.788,16);
  drum(m,gold,x,6.355,0,.24,.24,2.812,12);
  for(const s of [-1,1]){
    for(const side of [-1,1]){
      strut(m,black,[x+s*.475,5.81,side*.443],[x+s*.295,4.82,side*.285],.049);
      const a=[x+s*.444,4.58,side*.241],b=[x+s*.862,4.05,side*.372];
      strut(m,steel,a,b,.18);
      strut(m,iron,b,[x+s*.55,3.712,side*.316],.129);
    }
    box(m,glow,x,4.697,s*.414,.61,.085,.021);
  }
  box(m,iron,x,4.636,0,1.337,.496,.828);
}

// A short rescue line leaves the south lip of the winch hall. Each grip
// samples the cable itself so the hanger meets the sloped strand at both ends.
function rescueLine(m,drum,scene){
  treeline(m);
  const cable=t=>[3+49*t,8.9+t*6.7-4.54*t*(1-t),-6.7-18*t];
  for(const t of [0,1]){
    const [x,y,z]=cable(t);
    for(const s of [-1,1]){
      const pad=t===0?4.81:-.4;
      strut(m,steel,[x+1.28*s,pad,z],[x+s*.279,y,z],.284);
      strut(m,iron,[x+1.28*s,pad,z+1.6],[x+s*.279,y,z],.172);
    }
    box(m,iron,x,y-.22,z,2.28,.417,.68);
    box(m,ice,x,y+.015,z,2.3,.086,.73);
    drum(m,red,x,y-.237,z,.497,.497,.837,16);
    drum(m,alloy,x,y-.237,z,.23,.23,.868,12);
    box(m,lamp,x+.86,y+.174,z,.142,.28,.174);
  }
  for(let i=0;i<48;i++)strut(m,iron,cable(i/48),cable((i+1)/48),.063);
  const [x,y,z]=cable(18/48), foot=y-4.29;
  scene.fitLantern(m,scene.meshes,x,foot,z);
  for(const side of [-1,1]){
    const [a,b,c]=cable((18+side)/48);
    box(m,steel,a,b,c,.51,.24,.36);
    strut(m,iron,[a,b,c],[x,y-.586,z],.132);
    strut(m,steel,[x,y-.644,z],[x+side*1.28,foot+2.63,z],.155);
    box(m,steel,x+side*1.205,foot+2.579,z,.149,.16,2.02);
  }
  box(m,black,x,y-.608,z,.44,.485,.468);
  box(m,iron,x,foot+1.328,z,3.73,2.331,2.21);
  box(m,red,x,foot+.554,z,3.92,.862,2.302);
  box(m,black,x,foot+.146,z,3.699,.292,2.17);
  box(m,paint,x,foot+2.285,z,3.967,.318,2.393);
  box(m,ice,x,foot+2.477,z,3.99,.093,2.414);
  for(const s of [-1,1]){
    box(m,cream,x,foot+1.039,z+s*1.146,3.9,.156,.049);
    for(let i=0;i<5;i++){
      const u=x+(i-2)*.744;
      box(m,black,u,foot+1.611,z+s*1.119,.694,.98,.056);
      if(i===1){
        strut(m,timber,[u-.29,foot+1.286,z+s*1.167],[u+.28,foot+1.955,z+s*1.167],.105);
        strut(m,timber,[u+.27,foot+1.251,z+s*1.167],[u-.29,foot+1.763,z+s*1.167],.098);
      }else{
        box(m,glass,u,foot+1.611,z+s*1.155,.594,.861,.027);
        box(m,"relayGlazedBlue",u,foot+1.93,z+s*1.174,.593,.184,.016);
      }
      if(i!==2)box(m,i===0?lamp:iron,u,foot+.481,z+s*1.162,.369,.122,.042);
    }
    box(m,ice,x,foot+.624,z+s*1.164,.151,.563,.054);
    box(m,ice,x,foot+.624,z+s*1.166,.581,.147,.061);
    for(const k of [-1,1]){
      box(m,glass,x+s*1.874,foot+1.622,z+k*.514,.052,.882,.947);
      box(m,paint,x+s*1.911,foot+1.531,z+k*1.073,.116,1.19,.066);
    }
  }
}

// A commandeered patrol cutter lies in the south basin. Hull stations taper
// towards the bow. Reef points bow the sail away from the mast between seams.
function signalCutter(m,drum,scene){
  scene.fitSails?.(scene.meshes);
  const x=14,z=-46;
  const bar=(mat,a,b,w)=>strut(m,mat,a,b,w);
  const stations=[[-10,.08,2.12],[-8.5,1.33,1.96],[-5.3,2.13,1.73],[-1,2.4,1.51],
    [3,2.36,1.46],[7,2.08,1.55],[8.9,1.64,1.64]];
  const point=([u,v,h],s,f)=>[x+u,-.54+(h+.54)*f,z+s*v*(.72+.28*f)];
  for(let j=1;j<stations.length;j++){
    const a=stations[j-1],b=stations[j];
    face(m,timber,[point(a,1,1),point(b,1,1),point(b,-1,1),point(a,-1,1)]);
    for(const s of [-1,1]){
      for(const [lo,hi,mat] of [[0,.24,red],[.24,.69,paint],[.69,.78,cream],[.78,.94,paint],[.94,1,black]]){
        face(m,mat,[point(a,s,lo),point(b,s,lo),point(b,s,hi),point(a,s,hi)]);
      }
      const rail=a=>point(a,s,1).map((n,i)=>i===1?n+.687:n);
      bar(alloy,point(a,s,1),rail(a),.072);
      bar(alloy,rail(a),rail(b),.049);
      if(j===stations.length-1)bar(alloy,point(b,s,1),rail(b),.072);
    }
  }
  for(const at of [stations[0],stations.at(-1)])
    face(m,paint,[point(at,-1,0),point(at,1,0),point(at,1,1),point(at,-1,1)]);
  box(m,cream,x+3.38,2.846,z,5.01,2.801,3.52);
  box(m,iron,x+3.38,4.221,z,5.386,.222,3.89);
  box(m,steel,x+3.38,4.529,z,2.29,.418,1.446);
  for(const s of [-1,1]){
    for(let i=0;i<5;i++){
      const a=x+1.526+i*.922;
      box(m,iron,a,3.48,z+s*1.772,.82,1.073,.084);
      box(m,i===3?gold:glass,a,3.52,z+s*1.82,.694,.867,.034);
    }
    for(const k of [-1,1]){
      box(m,glass,x+3.38+s*2.516,3.42,z+k*.784,.058,.91,1.38);
      bar(iron,[x+3.38+k*.908,4.612,z+s*.59],[x+3.38,6.21,z],.115);
    }
    for(const offset of [-4.4,-2.1,.27,2.88,6.31]){
      const u=x+offset,v=z+s*(Math.abs(offset)<4?2.347:2.12);
      bar(black,[u,2.25,v],[u,.87,v+s*.136],.042);
      bar(black,[u+.404,2.25,v],[u,.87,v+s*.136],.042);
      drum(m,black,u,.825,v+s*.136,.433,.433,.262,14);
      drum(m,steel,u,.825,v+s*.136,.262,.262,.288,14);
      drum(m,black,u,.825,v+s*.136,.187,.187,.297,14);
    }
  }
  box(m,iron,x+3.38,6.181,z,2.89,.65,.764);
  box(m,glow,x+3.38,6.2,z+.394,2.408,.109,.035);
  bar(steel,[x+3.38,4.39,z],[x+3.38,7.765,z],.096);
  box(m,lamp,x+3.38,7.784,z,.174,.232,.174);
  const mast=x-3.75;
  bar(timber,[mast,1.49,z],[mast,11.26,z],.215);
  bar(iron,[mast,4.291,z],[mast-5.14,4.291,z],.13);
  bar(iron,[mast,10.872,z],[x+8.66,1.76,z],.048);
  bar(iron,[mast,11.093,z],[x-9.882,2.237,z],.05);
  for(const s of [-1,1])bar(black,[mast,9.222,z],[mast+1.448,1.53,z+s*2.25],.037);
  const sail=(u,v)=>[mast-.081-u*(4.88-4.385*v),4.322+6.21*v,
    z+.96*Math.sin(u*Math.PI)*Math.sin(v*Math.PI)];
  for(let i=0;i<8;i++)for(let j=0;j<10;j++){
    if((i===7 && j===3)||(i>4 && j===4))continue;
    const patch=(j===2 || j===7)?red:(i===0 || j===0)?alloy:(i===3 && j===5)?paint:cream;
    const u=i/8,v=j/10;
    face(m,patch,[sail(u,v),sail(u+.125,v),sail(u+.125,v+.1),sail(u,v+.1)]);
  }
  for(const t of [0,.5,1])bar(iron,[mast,4.322+6.21*t,z],sail(0,t),.046);
  for(const u of [0,1])bar(iron,sail(u,1),[mast,10.871,z],.041);
  // A life ring, enamel repairs, signal pennants and a rack for the lost tender.
  const ring=(j,r)=>[x+3.34+Math.cos(j*Math.PI/12)*r,2.384+Math.sin(j*Math.PI/12)*r,z+1.863];
  for(let j=0;j<24;j++)
    face(m,j%6<2?cream:red,[ring(j,.303),ring(j+1,.303),ring(j+1,.507),ring(j,.507)]);
  for(let j=0;j<6;j++){
    box(m,steel,x+1.493+j*.166,2.384,z+1.772,.079,.679,.054);
    const at=t=>[mast+12.56*t,10.872-9.112*t,z];
    const t=.049+j*.039,a=at(t),b=at(t+.032);
    face(m,[gold,red,paint,cream][j%4],[a,b,[a[0]+.386,a[1]-.821,z+.143]]);
  }
  for(const u of [-7.06,-5.67]){
    bar(steel,[x+u,1.706,z-.73],[x+u,3.272,z-.73],.094);
    bar(steel,[x+u,3.272,z-.73],[x+u,3.484,z+1.542],.094);
    bar(black,[x+u,3.484,z+1.542],[x+u,2.384,z+1.542],.042);
  }
  bar(timber,[x+6.81,1.68,z+2.1],[17.5,.76,-36.05],.058);
}

// Wind-scoured banks stay below boot height beside the insulated panels.
// Use a separate decorative mesh to leave the floor and footstep material alone.
function snowBanks(scene){
  const m=mesh("frontline-drift");
  m.decoration=true;
  for(const [index,b] of scene.frontline.cover.slice(2).entries()){
    const wide=b.w>b.d,half=Math.max(b.w,b.d)/2;
    // The short end plates share the case bank. An extra drift hides boots beyond the metal.
    if(half<.5)continue;
    for(const side of [-1,1]){
      const at=(i,edge)=>{
        const u=i/14,t=Math.sin(u*Math.PI),v=Math.sin(2.27*i+index*7+side)+.6*Math.cos(.78*i);
        const span=(u*2-1)*(half+.46);
        const run=side*(Math.min(b.w,b.d)/2-.042+edge*t*(.87+.25*v));
        const rise=[.112+.035*v,.058+.021*v,-.064][edge]*t-.009;
        return [b.x+(wide?span:run),rise,b.z+(wide?run:span)];
      };
      for(let i=0;i<14;i++)for(let e=0;e<2;e++){
        face(m,e===1 && (i+index)%3===0?"relaySnowStone":ice,
          [at(i,e),at(i+1,e),at(i+1,e+1),at(i,e+1)]);
      }
    }
  }
  scene.meshes.push(m);
  scene.instances.push(instance(m.id,0,0,0));
}

// The last line of firs stands on the far side of the playable plateau.
function treeline(m) {
  for(let i=0;i<23;i++){
    const s=Math.sin(i*3.127+.84),wind=Math.cos(i*2.235);
    const x=i<14?50.6+(i%3)*1.8:5+(i-14)*3.23;
    const z=i<14?-39+i*3.4+wind:-51.14-s*1.8;
    const h=5.75+1.96*wind+2*s;
    box(m,timber,x,h*.23-.15,z,.218,h*.53,.225);
    for(let tier=0;tier<3;tier++){
      const point=(j,u)=>{
        const a=j*Math.PI/4+tier*.59+i,r=h*(.223-tier*.043)*u*(j%2?.72:1);
        return [x+r*Math.cos(a)+.18*tier,h*(.567+.215*tier-u*(j%2?.283:.37)),z+r*Math.sin(a)];
      };
      for(let j=0;j<8;j++){
        face(m,j%2?"relayFirLeaf":"relayPineLeaf",[point(j,1),point(j+1,1),point(j,0)]);
        if(tier===2 && j%3===0)face(m,ice,[point(j,.8),point(j+1,.66),[x+.36,h*1.031,z]]);
      }
    }
  }
}

const builds={depot:transferCrane,"kestrel-cableway":rescueLine,"cape-town":signalCutter};

export function addRelayLandmark(scene,key,drum){
  const build=builds[key];
  if(!build)return;
  Object.assign(scene.materials,{
    [red]:{color:"#b14028"},[cream]:{color:"#efdbab"},
    relayGlazedBlue:{color:"#5791a2"},relayBlueSteel:{color:"#28526d"}
  });
  if(key==="kestrel-cableway"){
    Object.assign(scene.materials,{
      relayFirLeaf:{color:"#385457"},relayPineLeaf:{color:"#223c42"},relaySnowStone:{color:"#bacbd0"}
    });
    snowBanks(scene);
  }
  const model=mesh("frontline-relay");
  build(model,drum,scene);
  scene.meshes.push(model);
  scene.instances.push(instance(model.id,0,0,0));
}

import {box, face, mesh, strut} from "../../depot/geometry.js";

const colors={
  sketchWalnut:"#76543f",sketchAsh:"#b79166",sketchLeaf:"#426354",sketchInk:"#374850",
  sketchPaper:"#f0dfaf",sketchCream:"#f6eaca",sketchSienna:"#ad7651",sketchGold:"#d59e46",
  hideWater:"#779e91",hideShallow:"#90ac96",hideRipple:"#c3ceab",hideMud:"#776e51",
  hideWillowFar:"#a1ab98",hideWillow:"#809385",hideWillowNear:"#687e70",
  hideSedge:"#607653",hideBlade:"#9da16e",hideBladeLight:"#b5b184",hideReed:"#796344",
  heronDark:"#354959",heronSlate:"#6e8390",heronWing:"#90a3aa",heronSilver:"#b7c2bd",
  heronCream:"#e4dfbd",heronBill:"#d3a24d",heronLeg:"#625b45"
};
export const hideWildlifeMaterials=Object.fromEntries(Object.entries(colors).map(([key,color])=>[key,{color}]));
const tau=Math.PI*2;

function shelf(m) {
  const p=(x,y,z)=>[9.94+x,y,40.32+z];
  const plank=(mat,x,y,z,w,h,d)=>box(m,mat,...p(x,y,z),w,h,d);
  for(const x of [-.51,.51]){
    for(const z of [-.186,.186])plank("sketchWalnut",x,.302,z,.08,.604,.078);
    strut(m,"sketchAsh",p(x,.21,.19),p(x,.59,-.16),.045);
  }
  for(const z of [-.193,.193])plank("sketchLeaf",0,.567,z,1.13,.112,.07);
  for(const z of [-.17,0,.17])plank("sketchAsh",0,.629,z,1.22,.057,.162);
  const page=(u,v,k=0)=>p(u,.675+.180*v-.020*Math.max(0,1-Math.abs(u+.05)/.043)+k*.0012,-.18+.36*v-k*.0006);
  // Two stiff boards rise on a wedge. The V-shaped gutter and wire binding
  // remain visible between the bird study and its smaller feather drawing.
  for(const x of [-.455,.323]){
    strut(m,"sketchWalnut",p(x,.638,-.185),p(x,.820,.175),.024);
    strut(m,"sketchWalnut",p(x,.635,.18),p(x,.820,.18),.027);
  }
  function patch(mat,pts,level){
    const out=pts.map(([u,v])=>page(u,v,level));face(m,mat,out);
  }
  function panel(mat,x0,v0,x1,v1,h) {
    patch(mat,[[x0,v0],[x0,v1],[x1,v1],[x1,v0]],h);
  }
  panel("sketchLeaf",-.501,-.030,-.053,1.025,0);
  panel("sketchLeaf",-.052,-.030,.367,1.025,0);
  panel("sketchPaper",-.487,-.003,-.051,1.001,2);
  panel("sketchCream",-.048,-.003,.351,1.001,2);
  function ink(mat,pts,width,k=4) {
    for(let i=1;i<pts.length;i++) strut(m,mat,page(...pts[i-1],k),page(...pts[i],k),width);
  }
  // The larger ink study uses the same tucked neck and upright stance seen
  // through the north window. Fine sienna strokes pick out wing feathers.
  const study=(u,v)=>[-.47+.387*u,.105+.824*v];
  const silhouette=[ [.04,.367],[.19,.47],[.39,.59],[.54,.60],[.65,.60],[.70,.661],
    [.65,.739],[.647,.824],[.694,.885],[.758,.91],[.836,.894],[.98,.852],
    [.833,.85],[.763,.84],[.735,.802],[.739,.761],[.804,.669],[.798,.602],
    [.732,.529],[.654,.484],[.519,.396],[.304,.362],[.148,.346] ];
  // Longitudinal quads and a wing overlay keep the narrow bill out of the wing fill.
  for(const pts of [
    [[.055,.36],[.28,.53],[.49,.605],[.63,.59],[.71,.515],[.53,.412],[.32,.365]],
    [[.59,.53],[.68,.614],[.684,.664],[.65,.75],[.652,.82],[.699,.875],[.75,.89],[.766,.842],[.738,.79],[.739,.75],[.79,.67],[.78,.597],[.71,.53],[.65,.49]],
    [[.664,.85],[.717,.907],[.797,.911],[.836,.88],[.968,.85],[.81,.849],[.738,.843]]]){
    patch("sketchInk",pts.map(q=>study(...q)),5);
  }
  ink("sketchInk",silhouette.map(q=>study(...q)),.0048);
  for(const line of [[[.38,.385],[.37,.22],[.32,.055],[.255,.052]],[[.51,.41],[.53,.24],[.59,.077],[.67,.081]]]){
    ink("sketchInk",line.map(q=>study(...q)),.008);
  }
  for(let i=0;i<4;i++)ink("sketchSienna",[[.18+i*.038,.38],[.41+i*.021,.485+i*.014],[.53,.51+i*.012]].map(q=>study(...q)),.0047,7);
  ink("sketchSienna",[[.17,.036],[.34,.028],[.49,.041],[.74,.048]].map(q=>study(...q)),.004);
  const fx=.157,fv=.668;
  patch("sketchInk",[[fx-.081,fv-.184],[fx-.064,fv-.022],[fx+.021,fv+.188],[fx+.099,fv+.237],
    [fx+.065,fv+.081],[fx+.012,fv-.064]],5);
  ink("sketchPaper",[[fx-.088,fv-.205],[fx+.073,fv+.191]],.005,7);
  for(const [i,w] of [.241,.183,.21].entries()) {
    const u=.006,v=.29-i*.088;
    ink("sketchSienna",[[u,v],[u+w*.36,v+.01],[u+w*.66,v-.002],[u+w,v+.006]],.0046,5);
  }
  for(let i=0;i<6;i++){
    const z=-.133+i*.054;
    strut(m,"sketchInk",p(-.072,.676+(z+.18)*.5,z),p(-.035,.682+(z+.18)*.5,z+.005),.008);
  }
  // A hexagonal ochre pencil rolls against a shallow wooden stop.
  plank("sketchWalnut",.535,.673,0,.018,.034,.394);
  const a=p(.425,.677,-.175),b=p(.499,.677,.122);
  strut(m,"sketchGold",a,b,.026);
  strut(m,"sketchAsh",b,p(.505,.677,.157),.021);
  strut(m,"sketchInk",p(.504,.677,.15),p(.509,.677,.170),.007);
  strut(m,"heronSilver",a,p(.42,.677,-.194),.027);
  strut(m,"sketchSienna",p(.42,.677,-.194),p(.416,.677,-.208),.027);
}

function habitat(m){
  // The water reaches the far fen through the reeds at the existing north rim.
  // The undulating shoreline and small ripples sit on the mud of the near pool.
  function pool(mat,x,z,rx,rz,y,phase,n=32) {
    const r=[];
    for(let i=0;i<n;i++){
      const a=i*tau/n,k=1+.069*Math.cos(3*a+phase)+.043*Math.sin(5*a-phase);
      r.push([x+rx*k*Math.cos(a),y,z+rz*k*Math.sin(a)]);
    }
    for(let i=0;i<n;i++)face(m,mat,[[x,y,z],r[(i+1)%n],r[i]]);
  }
  pool("hideShallow",8.2,47.51,7.14,4.49,-.049,1);
  pool("hideWater",8.42,47.61,6.89,4.19,-.044,1);
  for(const [x,z,w] of [[5.81,44.98,1.03],[9.09,44.64,.63],[6.91,47.01,.84],
    [10.94,46.04,.78],[4.23,46.18,.66],[9.5,47.52,.91],[12.1,48.8,1.02]]){
    face(m,"hideRipple",[[x-w,-.037,z],[x-w*.38,-.037,z+.05],[x+w,-.037,z+.025],[x+w*.42,-.037,z-.008]]);
  }

  const cx=8.56,cz=50.07,n=24;
  const tier=(s,y)=>Array.from({length:n},(_,i)=>{
    const a=tau*i/n,k=1+.085*Math.cos(3*a)+.052*Math.sin(5*a);
    return [cx+2.03*s*k*Math.cos(a),y,cz+1.15*s*k*Math.sin(a)];
  });
  const rings=[tier(1.13,-.5),tier(.97,.195),tier(.69,.446),tier(.42,.579)];
  for(let t=1;t<rings.length;t++)for(let i=0;i<n;i++){
    const j=(i+1)%n;
    face(m,t===1?"hideMud":t===2?"hideSedge":"hideBlade",[rings[t-1][i],rings[t][i],rings[t][j],rings[t-1][j]]);
  }
  face(m,"hideBlade",rings[3].slice().reverse());

  function clump(x,z,scale,seed,y=0){
    for(let i=0;i<8;i++){
      const a=i*2.44+seed,c=Math.cos(a),s=Math.sin(a),h=(.53+.48*(.5+.5*Math.sin(i*4+seed)))*scale;
      const bx=x+.17*c*scale,bz=z+.153*s*scale;
      const dx=(.11+.16*(i%3))*scale*c,dz=(.12+.13*(i%3))*scale*s;
      const p=[bx,y,bz],mid=[bx+dx*.36,y+h*.62,bz+dz*.36],tip=[bx+dx,y+h,bz+dz];
      const w=.044*scale;
      const l=[mid[0]+w*s,mid[1],mid[2]-w*c],r=[mid[0]-w*s,mid[1],mid[2]+w*c];
      face(m,i%3?"hideSedge":"hideBlade",[p,l,tip]);face(m,"hideBladeLight",[p,tip,r]);
      if(i%3===0){
        const head=[bx+dx*.44,y+h*1.16,bz+dz*.44];
        strut(m,"hideSedge",p,head,.016*scale);
        strut(m,"hideReed",[head[0]-.008,head[1]-.09*scale,head[2]],[head[0]+.009,head[1]+.062*scale,head[2]],.052*scale);
      }
    }
  }
  for(const [x,z,size] of [[4.05,43.8,1.14],[5.18,44.81,.88],[2.72,47.34,1.16],
    [3.57,45.67,.95],[11.43,43.72,1.2],[12.87,45.28,1.04],[11.48,46.76,.68],
    [13.65,47.03,.84],[5.27,47.22,.55],[3.4,52.0,.95],[13.2,51.75,.76]]){
    clump(x,z,size,x);
  }
  clump(7.42,50.17,.40,2,.37);
  clump(9.82,50.40,.54,1,.32);
}

function willowBank(m){
  // Three irregular crowns overlap along the opposite shore. A thin, pale
  // waterline separates the bank from the darker reflection beneath it.
  const brush=(phase,x)=>.13*Math.sin(4.2*x+phase)+.09*Math.cos(7.7*x-phase)+.05*Math.sin(14.2*x+phase);
  function belt(z,base,amplitude,phase,material){
    const crowns=Array.from({length:39},(_,i)=>{
      const cx=-47+i*3+.62*Math.sin(i*1.7+phase);
      return [cx,3.6+1.2*Math.cos(i*.83-phase),amplitude*(.68+.32*Math.cos(i*1.97+phase))];
    });
    const top=x=>base+Math.max(0,...crowns.map(([cx,w,h])=>{
      const u=(x-cx)/w;return Math.abs(u)>=1?0:h*Math.sqrt(1-u*u);
    }))+brush(phase,x);
    for(let i=0;i<238;i++){
      const x=-47+i*.49,xx=x+.49;
      face(m,material,[[x,-.54,z],[x,top(x),z],[xx,top(xx),z],[xx,-.54,z]]);
    }
  }
  belt(74,3.60,3.25,2.5,"hideWillowFar");
  belt(68.4,1.32,3.25,1.2,"hideWillow");
  belt(64.7,.32,1.74,3.4,"hideWillowNear");
  for(let i=0;i<14;i++){
    const x=-26+i*4.8+.6*Math.cos(i*2),w=1.7+.5*Math.sin(i);
    face(m,"hideRipple",[[x-w,-.600,63.3],[x-w*.42,-.600,63.55],[x+w,-.600,63.55],[x+w*.18,-.600,63.26]]);
  }
}

function heron(m) {
  const origin=[8.47,.584,49.96],size=1.06;
  const p=(x,y,z)=>[origin[0]+x*size,origin[1]+y*size,origin[2]+z*size];
  const leg=(mat,a,b,width)=>strut(m,mat,p(...a),p(...b),width*size);
  const plumage=(mat,coords)=>face(m,mat,coords.map(v=>p(...v)));
  // Rings follow the long axis of the body. Each section tapers continuously
  // into the next, leaving the S-shaped neck visible from either bank.
  function body(mat,stations,n=14) {
    const rings=stations.map(([x,y,z,ry,rz])=>Array.from({length:n},(_,i)=>{
      const t=tau*i/n;return p(x,y+ry*Math.cos(t),z+rz*Math.sin(t));
    }));
    for(let j=1;j<rings.length;j++)for(let i=0;i<n;i++){
      const k=(i+1)%n;
      face(m,mat,[rings[j-1][i],rings[j-1][k],rings[j][k],rings[j][i]]);
    }
    face(m,mat,rings[0].slice().reverse());face(m,mat,rings.at(-1));
  }
  for(const [hip,knee,foot,spread] of [
    [[-.07,.768,.057],[-.116,.351,.066],[-.18,.026,.064],1],
    [[.074,.75,-.046],[.106,.365,-.078],[.167,.028,-.099],-1]]){
    leg("heronLeg",hip,knee,.030);leg("heronLeg",knee,foot,.023);
    for(const [dx,dz] of [[.139,.041],[.094,-.060],[-.065,.033]])leg("heronLeg",foot,[foot[0]+dx,.010,foot[2]+dz*spread],.014);
  }
  body("heronSilver",[[-.49,.72,.01,.016,.019],[-.32,.77,0,.105,.122],[-.12,.82,0,.189,.161],
    [.06,.838,0,.202,.169],[.195,.868,0,.156,.125],[.292,.93,0,.077,.075],[.31,.93,0,.030,.032]]);
  for(const side of [-1,1]){
    const z=n=>n*side;
    plumage("heronDark",[[-.52,.675,z(.038)],[-.21,.876,z(.131)],[.075,.912,z(.152)],[-.26,.729,z(.099)]]);
    plumage("heronSlate",[[-.47,.717,z(.055)],[-.23,.896,z(.135)],[-.034,.963,z(.164)],[.12,.927,z(.146)],[.07,.819,z(.172)],[-.24,.753,z(.118)]]);
    for(let i=0;i<4;i++){
      plumage(i%2?"heronWing":"heronSilver",[[-.372+i*.040,.749+i*.013,z(.106+i*.012)],
        [-.125+i*.044,.858+i*.017,z(.164+i*.002)],[-.065+i*.039,.869+i*.016,z(.17)],[-.242+i*.044,.786+i*.012,z(.138+i*.006)]]);
    }
  }
  // Overlapping neck cross sections run along Y, retaining the characteristic
  // backwards bend below the head and the bright forward-facing throat.
  const neck=[[.19,.87,.125],[.266,.986,.112],[.306,1.055,.09],[.297,1.104,.071],
    [.237,1.167,.06],[.203,1.228,.054],[.216,1.300,.055],[.268,1.356,.061],[.31,1.377,.063]];
  const rings=neck.map(([x,y,r])=>Array.from({length:16},(_,i)=>{const a=tau*i/16;return p(x+Math.cos(a)*r,y,Math.sin(a)*r*.79);}));
  for(let j=1;j<rings.length;j++)for(let i=0;i<16;i++){
    const k=(i+1)%16;face(m,i<4||i>12?"heronCream":"heronSilver",[rings[j-1][i],rings[j][i],rings[j][k],rings[j-1][k]]);
  }
  body("heronCream",[[.235,1.372,0,.054,.063],[.301,1.396,0,.065,.072],[.383,1.4,0,.060,.072],
    [.44,1.385,0,.04,.048],[.467,1.378,0,.021,.023]]);
  plumage("heronBill",[[.423,1.400,-.036],[.748,1.374,0],[.43,1.355,-.02]]);
  plumage("heronLeg",[[.423,1.40,.036],[.43,1.355,.02],[.748,1.374,0]]);
  plumage("heronBill",[[.423,1.400,-.036],[.423,1.400,.036],[.748,1.374,0]]);
  for(const side of [-1,1]){
    const z=.071*side;
    plumage("heronDark",[[.414,1.398,z*.68],[.358,1.422,z],[.295,1.426,z*.96],[.198,1.396,z*.65],[.065,1.329,z*.53],[.205,1.377,z*.72],[.316,1.407,z]]);
    leg("heronBill",[.378,1.408,z*.97],[.378,1.408,z*1.08],.021);
    leg("heronDark",[.378,1.408,z*1.08],[.378,1.408,z*1.13],.009);
  }
}

export function buildHideWildlife(){
  const m=mesh("reedline-hide-wildlife");
  shelf(m);habitat(m);willowBank(m);heron(m);return m;
}

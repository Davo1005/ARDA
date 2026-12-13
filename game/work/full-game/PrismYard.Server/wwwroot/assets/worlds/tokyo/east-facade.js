import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// The two closed sashes in shopReturn(1,4). All coordinates are Tokyo metres.
const glassZ = 8.433;
const panes = [[13.91, 14.80], [14.98, 15.87]];
const sill = .84, head = 2.24;
const materials = {
  "east-shelf": {color:"#806442"},
  "east-backing": {color:"#a08056"},
  "east-cabinet-end": {color:"#503f35"},
  "east-kettle": {color:"#e8d9a6"},
  "east-enamel-rim": {color:"#565e58"},
  "east-tea-caddy": {color:"#435b66"},
  "east-paper-band": {color:"#d5b783"},
  "east-turned-handle": {color:"#6e513b"},
  "east-rubbed-cedar": {color:"#a28058",surface:{kind:"limestone",cell:3,metres:.74,strength:.32,roughness:.73,specular:.12}},
  "east-earlywood": {color:"#8c6f50"},
  "east-dark-fibre": {color:"#5c4634"},
  "east-lit-fibre": {color:"#b5986d"}
};

// Cut only the two lights through the boards behind the old opaque glass.
// Keep the front and back outlines of the closed door, rails and hardware.
const backingDepths = {
  doorGlass:[8.435,8.453], cedarDark:[8.459,8.531],
  revealShadow:[8.524,8.576], cream:[8.59]
};

function openDisplay(shop) {
  const result = {...shop, vertices:shop.vertices.slice(), faces:[]};
  for (const panel of shop.faces) {
    const points = panel.indices.map(i => shop.vertices[i]);
    const z = points[0][2];
    const backing = backingDepths[panel.material]?.some(depth => Math.abs(z-depth)<.00001);
    if (!backing || !points.every(p => Math.abs(p[2]-z)<.00001)) {
      result.faces.push(panel);
      continue;
    }
    const xs=points.map(p=>p[0]), ys=points.map(p=>p[1]);
    const left=Math.min(...xs), right=Math.max(...xs), bottom=Math.min(...ys), top=Math.max(...ys);
    if (!panes.some(([a,b])=>right>a+.00001 && left<b-.00001) || top<=sill || bottom>=head) {
      result.faces.push(panel);
      continue;
    }
    const columns = [left,...panes.flat().filter(x=>x>left+.00001 && x<right-.00001),right];
    const rows = [bottom,...[sill,head].filter(y=>y>bottom+.00001 && y<top-.00001),top];
    const forward = (points[1][0]-points[0][0])*(points[2][1]-points[0][1]) >
                    (points[1][1]-points[0][1])*(points[2][0]-points[0][0]);
    for(let col=1;col<columns.length;col++) for(let row=1;row<rows.length;row++){
      const a=columns[col-1], b=columns[col], low=rows[row-1], high=rows[row];
      const x=(a+b)/2, y=(low+high)/2;
      if(y>sill && y<head && panes.some(([l,r])=>x>l && x<r))continue;
      const quad=[[a,low,z],[b,low,z],[b,high,z],[a,high,z]];
      face(result,panel.material,forward?quad:quad.reverse());
    }
  }
  return result;
}

// A turned profile includes the inside of an open vessel when the profile
// returns towards the axis. Each rim and lid has thickness in both views.
function turned(model, material, x, y, z, profile) {
  const count=16;
  const ring=([radius,height])=>Array.from({length:count},(_,i)=>{
    const a=i*2*Math.PI/count;
    return [x+radius*Math.cos(a),y+height,z+radius*Math.sin(a)];
  });
  let lower=ring(profile[0]);
  for(const section of profile.slice(1)){
    const upper=ring(section);
    for(let i=0;i<count;i++){
      const next=(i+1)%count;
      face(model,material,[lower[i],upper[i],upper[next],lower[next]]);
    }
    lower=upper;
  }
}

function teaKettle(model,x,y,z) {
  turned(model,"east-kettle",x,y,z,[[.093,0],[.154,.024],[.169,.11],[.143,.178],[.097,.199]]);
  turned(model,"east-enamel-rim",x,y,z,[[.096,.196],[.105,.205],[.093,.216],[.023,.232]]);
  turned(model,"east-turned-handle",x,y,z,[[.025,.228],[.031,.251],[.004,.26]]);
  // A hollow, rising enamel spout and a bent bail with a dark wooden grip.
  const rings=[[-.132,.082,.059],[-.185,.112,.049],[-.216,.169,.037],[-.248,.196,.034]];
  let previous;
  for(const [dx,dy,r] of rings) {
    const loop=Array.from({length:12},(_,i)=>{
      const a=2*Math.PI*i/12;
      return [x+dx+r*.62*Math.cos(a),y+dy+r*.78*Math.cos(a),z+r*Math.sin(a)];
    });
    if(previous) for(let i=0;i<loop.length;i++)
      face(model,"east-kettle",[previous[i],loop[i],loop[(i+1)%12],previous[(i+1)%12]]);
    previous=loop;
  }
  face(model,"east-enamel-rim",previous);
  let last;
  for(let i=0;i<=12;i++) {
    const a=Math.PI*i/12, end=[x+.147*Math.cos(a),y+.153+.229*Math.sin(a),z+.025];
    if(last)strut(model,i>=5 && i<=8?"east-turned-handle":"east-enamel-rim",last,end,i>=5 && i<=8?.029:.014);
    last=end;
  }
}

function teaTin(model,x,y,z,r,h) {
  turned(model,"east-tea-caddy",x,y,z,[[r*.89,0],[r,.012],[r,h],[r*.94,h+.008],[.001,h+.008]]);
  turned(model,"east-paper-band",x,y,z,[[r+.001,h*.32],[r+.001,h*.53]]);
  turned(model,"east-enamel-rim",x,y,z,[[r+.002,h-.032],[r+.002,h-.024]]);
}

function displayCabinet(model) {
  box(model,"east-backing",14.89,1.55,9.13,2.8,1.56,.06);
  for(const x of [13.52,16.25])box(model,"east-cabinet-end",x,1.53,8.80,.04,1.56,.73);
  for(const y of [.84,2.24])box(model,"east-cabinet-end",14.88,y,8.81,2.76,.04,.74);
  for(const y of [1.167,1.705]) {
    box(model,"east-shelf",14.89,y,8.82,2.76,.044,.55);
    box(model,"east-turned-handle",14.89,y-.021,8.553,2.76,.025,.026);
  }
  teaKettle(model,15.58,1.19,8.78);
  teaTin(model,15.12,1.19,8.87,.074,.24);
  teaTin(model,14.49,1.19,8.79,.109,.31);
  teaTin(model,14.17,1.19,8.91,.083,.23);
  for(const [x,y,z,r] of [[14.21,1.728,8.83,.135],[14.53,1.728,8.89,.105],[15.36,1.728,8.81,.137],[15.73,1.728,8.94,.099]]) {
    turned(model,"east-kettle",x,y,z,[[r*.43,0],[r*.47,.022],[r*.80,.052],[r,.116],[r-.009,.122],[r-.014,.112],[r*.59,.039],[.001,.032]]);
  }
}

function cedar(model) {
  for(const [index,[a,b]] of panes.entries()){
    const x=(a+b)/2, z=8.397;
    box(model,"east-rubbed-cedar",x,.50,z,b-a-.023,.614,.006);
    for(let i=0;i<13;i++){
      const dx=x-.393+i*.064+.008*Math.sin(i*4.2+index);
      const y=.204+.030*((i+index)%3), length=.27+.26*(.5+.5*Math.sin(i*1.74));
      face(model,i%4?"east-dark-fibre":"east-lit-fibre",[
        [dx,y,z-.004],[dx-.004,y+length*.45,z-.004],[dx+.003,y+length,z-.004],
        [dx+.006,y+length*.61,z-.004],[dx+.007,y+length*.24,z-.004]
      ]);
    }
  }
  // The polished strip wraps the exposed jamb. The return is visible to a
  // walker approaching from the west even after the front edge foreshortens.
  for(const x of [13.698,16.082]){
    for(let i=0;i<4;i++){
      const dx=x-.032+i*.017, y=.51+.14*(i%3), h=.79-.09*i;
      face(model,i===1?"east-lit-fibre":"east-earlywood",[[dx,y,7.323],[dx-.006,y+h*.30,7.323],
        [dx-.002,y+h,7.323],[dx+.007,y+h*.74,7.323],[dx+.008,y+h*.24,7.323]]);
    }
  }
  for(let i=0;i<7;i++){
    const z=7.47+i*.114, y=.40+(i%3)*.184, h=.83-i*.048;
    face(model,i%3?"east-earlywood":"east-lit-fibre",[[16.042,y,z],[16.042,y+h*.36,z-.009],
      [16.042,y+h,z+.001],[16.042,y+h*.49,z+.010]]);
  }
}

const shade=[];
function shadeQuad(points,opacity){shade.push({points,color:[34,31,30],opacity});}

// Penumbra falls from the projecting canopy onto the masonry and down the
// east reveal. Clip the shadow to solid plaster instead of bridging the door.
for(let i=0;i<7;i++){
  const t=i/7;
  const left=13.47+t*.095, right=16.91-t*.12, bottom=2.27+t*.115, top=2.626;
  const z=7.347;
  shadeQuad([[left,bottom,z],[13.66,bottom,z],[13.66,top,z],[left,top,z]],.041);
  shadeQuad([[16.12,bottom,z],[right,bottom+.07,z],[right,top,z],[16.12,top,z]],.045);
  shadeQuad([[13.66,2.54,z],[16.12,2.54,z],[16.12,top,z],[13.66,top,z]],.046);
  const x=16.041;
  shadeQuad([[x,2.34+t*.07,7.42],[x,1.56+t*.19,8.48],[x,2.43,8.48],[x,2.43,7.42]],.046);
}

function glassFaces(camera,eye) {
  const distance=glassZ-camera.z;
  if(distance<=0 || distance>40 || Math.abs(camera.x-14.89)>27)return [];
  const grazing=1-distance/Math.hypot(distance,camera.x-14.89);
  const result=[];
  function patch(a,b,low,high,color,opacity) {
    if(b<=a || high<=low)return;
    result.push({points:[[a,low,glassZ],[a,high,glassZ],[b,high,glassZ],[b,low,glassZ]],color,opacity});
  }
  // Mirror the sunlit fascia and posts of the opposite frontage. Their virtual
  // image stays behind the glass; only its intersection with each sash moves.
  const ratio=distance/(distance+8.2);
  const projectX=x=>camera.x+(x-camera.x)*ratio, projectY=y=>eye+(y-eye)*ratio;
  for(const [a,b] of panes){
    patch(a,b,sill,head,[117,150,157],.065+.080*grazing);
    for(const [l,r,low,high,color,opacity] of [
      [6,29,2.47,3.12,[156,179,184],.16],[6,29,2.39,2.46,[225,218,186],.25],
      [16.22,16.44,1.12,2.39,[126,150,151],.17],[24.44,24.73,1.12,2.39,[126,150,151],.17]
    ]){
      patch(Math.max(a,projectX(l)),Math.min(b,projectX(r)),Math.max(sill,projectY(low)),
        Math.min(head,projectY(high)),color,opacity*(.74+grazing));
    }
  }
  return result;
}

export function applyEastFacade(scene) {
  const display=mesh("tokyo-east-tea-cabinet");
  displayCabinet(display);
  cedar(display);
  return {...scene,materials:{...scene.materials,...materials},
    meshes:[...scene.meshes.map(m=>m.id==="tokyo-shopfronts"?openDisplay(m):m),display],
    instances:[...scene.instances,instance(display.id,0,0,0)],
    viewFaces(camera,eye,context){
      const existing=scene.viewFaces?.(camera,eye,context) ?? [];
      if(Math.abs(camera.x-14.89)>35 || Math.abs(camera.z-7.35)>42)return existing;
      return existing.concat(shade,glassFaces(camera,eye));
    }};
}

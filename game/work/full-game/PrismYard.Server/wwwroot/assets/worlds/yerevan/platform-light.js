// Yerevan Station. Original platform light and reflection study by UX/UI 05.
// The arch spacing, coach bays and glass plane are measured in the static city scene.
const archStations = Array.from({length:7}, (_, index) => -19 + index * 6.6);
const panes = [[-15.65,2.40],[-12.35,2.40],[-9.05,2.40],[-5.75,2.40],[-2.58,2.12],
  [4.06,1.54],[7,2.78],[10.35,2.44],[13.06,1.68],[18.42,1.52]];
const glassX = 6.284;
const clamp = (value, low, high) => Math.min(high, Math.max(low, value));
const mix = (a,b,t) => a.map((value, i) => value + (b[i] - value) * t);
const archOffset = z => z - archStations[clamp(Math.round((z + 19) / 6.6), 0, 6)];

// Six shared finishes for each substrate keep a continuous light pool legible
// at walking distance without a draw call for each cut block or panel.
const finishes = {
  rose:     {from:[119,79,72], to:[236,167,117], base:"tuff"},
  honey:    {from:[137,94,75], to:[244,186,137], base:"apricot"},
  iron:     {from:[53,64,65],  to:[144,162,155], base:"roof"},
  enamel:   {from:[35,62,65],  to:[129,155,137], base:"coach"},
  skirt:    {from:[36,57,61],  to:[82,111,105],  base:"coachDark"},
  bead:     {from:[70,91,92],  to:[175,184,165], base:"coachLip"},
  frame:    {from:[100,86,69], to:[195,172,125], base:"lining"}
};
const levels = 6;
function paintedMaterials(existing) {
  const materials = {...existing};
  for (const [name, {from,to,base}] of Object.entries(finishes)) {
    const stone = name === "rose" || name === "honey";
    for (let i = 0; i < levels; i++) {
      const channels = mix(from,to,i/(levels-1));
      const color = "#" + channels.map(c => Math.round(c).toString(16).padStart(2,"0")).join("");
      materials[name + "Pass" + i] = {color, surface:{
        ...existing[base].surface, strength:stone ? .64 : .34,
        roughness:stone ? .90 : .38, specular:stone ? .025 : .33
      }};
    }
  }
  return materials;
}

function paintAt(name, energy) {
  return name + "Pass" + Math.round(clamp(energy,0,1) * (levels - 1));
}
function lightMasonry(model) {
  const faces = model.faces.map(original => {
    const name = original.material.split("-lamplight-")[0];
    if (!["tuff","rose","apricot","dusk","cutEdge"].includes(name)) return original;
    const points = original.indices.map(index => model.vertices[index]);
    const [x,y,z] = points.reduce((sum,p) => sum.map((v,i) => v+p[i]/points.length),[0,0,0]);
    if (x < -9.3 || x > -8.2 || y > 5.25) return original;
    // The recessed wall takes cool fill. The south return of the projecting
    // jamb and its springing stones take the broad warm face of the side light.
    const offset = archOffset(z);
    const edge = Math.exp(-((offset + 1.87 + .17*y) ** 2) / 1.70);
    const relief = clamp((x + 8.98) / .46,0,1);
    const grain = .07 * Math.cos(3.9*z + 5*y);
    const energy = .18 + .14*relief + .53*edge + .15*clamp(y/4,0,1) + grain;
    return {...original,material:paintAt(name === "apricot" || name === "cutEdge" ? "honey" : "rose",energy)};
  });
  return {...model,faces};
}

const coachFinishes = {coach:"enamel",coachDark:"skirt",coachLip:"bead",lining:"frame",roof:"iron"};
function lightCoach(model) {
  const vertices = [...model.vertices], faces = [];
  for (const original of model.faces) {
    const finish = coachFinishes[original.material];
    const points = original.indices.map(index => model.vertices[index]);
    if (!finish || points.length !== 4 || points.some(p => p[0] > 7.34)) {
      faces.push(original);
      continue;
    }
    // Split the long original quads in their length direction, retaining their
    // original winding, exact surface and world-space atlas registration.
    const [a,b,c,d] = points;
    const alongAB = Math.abs(a[2]-b[2]) >= Math.abs(b[2]-c[2]);
    const [left,right,endRight,endLeft] = alongAB ? [a,d,c,b] : [b,a,d,c];
    const steps = Math.max(1,Math.ceil(Math.abs(endLeft[2]-left[2])/.42));
    for (let i=0; i<steps; i++) {
      const t0=i/steps, t1=(i+1)/steps;
      const quad = [mix(left,endLeft,t0),mix(left,endLeft,t1),mix(right,endRight,t1),mix(right,endRight,t0)];
      const [,height,z] = mix(quad[0],quad[2],.5);
      const offset = archOffset(z - 2.42 + .28*height);
      const pool = Math.exp(-((offset + .20) ** 2)/2.3);
      const heightGain = clamp((height-.08)/3.25,0,1);
      const energy = .14 + .64*pool + .19*heightGain;
      const first = vertices.length;
      vertices.push(...quad);
      faces.push({material:paintAt(finish,energy),indices:[first,first+1,first+2,first+3]});
    }
  }
  return {...model,vertices,faces};
}

export function applyPlatformLight(scene) {
  const meshes = scene.meshes.map(model => {
    if (model.id === "shut-carriage-and-passengers") return lightCoach(model);
    if (model.id === "rose-stone-arcade" || model.id === "yerevan-station-material-details")
      return lightMasonry(model);
    return model;
  });
  return {...scene,materials:paintedMaterials(scene.materials),meshes};
}

// Reflect the daylight opening rather than the entire pane. The dark mullion
// stays between two fields of sky. At close range the narrow warm reveal
// crosses the glass independently of the person seated behind it.
export function platformGlassFaces(camera, eye=1.33) {
  const distance = glassX-camera.x;
  if (distance <= .05 || distance > 18) return [];
  const ratio = distance / (distance + glassX + 8.78);
  const reflectZ = z => camera.z + (z-camera.z)*ratio;
  const reflectY = y => eye + (y-eye)*ratio;
  const faces = [];
  for (const [bay,width] of panes) {
    if (Math.abs(camera.z-bay)>25) continue;
    const low=bay-width/2+.032, high=bay+width/2-.032;
    const grazing = 1-distance/Math.hypot(distance,bay-camera.z);
    const strength = (bay === 7 ? .73 : 1) * (.12+.36*grazing);
    for (const station of archStations) {
      if (reflectZ(station+2.19)<low || reflectZ(station-2.19)>high) continue;
      function ribbon(u0,u1,top0,top1,bottom,color,opacity) {
        const a=reflectZ(station+u0), b=reflectZ(station+u1);
        const z0=Math.max(low,a), z1=Math.min(high,b);
        if (z0>=z1) return;
        const top = z => clamp(reflectY(top0+(top1-top0)*(z-a)/(b-a)),1.20,2.55);
        const base = clamp(reflectY(bottom),1.20,2.55);
        if (top(z0)<=base && top(z1)<=base) return;
        faces.push({color,opacity:strength*opacity,points:[[glassX,base,z0],[glassX,top(z0),z0],
          [glassX,top(z1),z1],[glassX,base,z1]]});
      }
      // Leave gaps for the sill, glazing bars, and the arcade's dark central mullion.
      for (const [l,r] of [[-1.93,-1.34],[-1.26,-.06],[.06,1.26],[1.34,1.93]]) {
        const head = u => 2.84+Math.sqrt(4-u*u);
        ribbon(l,r,head(l),head(r),2.56,[158,183,184],.85);
        ribbon(l,r,2.43,2.43,.92,[131,155,158],.62);
      }
      ribbon(-2.13,-1.97,2.85,2.85,.43,[246,184,121],1.7);
      ribbon(-1.97,-1.90,2.85,2.85,.43,[246,208,156],1.15);
    }
  }
  return faces;
}

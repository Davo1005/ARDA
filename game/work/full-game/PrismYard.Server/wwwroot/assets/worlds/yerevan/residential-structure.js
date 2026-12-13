import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import arena from "../../maps/yerevan.json" with {type:"json"};
import weave from "./kilim-weave.json" with {type:"json"};

// The first walkable shell uses the same surveyed wall and furniture footprints as movement.
export function addResidentialStructure(scene) {
  const house = mesh("yerevan-residential-structure");
  const solid = (material, x, y, z, w, h, d) => box(house, material, x, y, z, w, h, d);
  const timber = "districtWood", pine = "districtPine", rim = "districtCream";
  const blocks = arena.blocks.filter(block => block.id.startsWith("residential-"));
  for (const block of blocks.filter(block => block.kind === "wall")) {
    solid("districtRose", block.x, block.h/2, block.z, block.w, block.h, block.d);
    solid("districtRusset", block.x, .20, block.z, block.w+.025, .40, block.d+.025);
    solid(rim, block.x, block.h+.05, block.z, block.w+.12, .1, block.d+.12);
  }
  solid("districtStone", -22.6, -.06, 44, 21.4, .12, 10);
  for(let step=0;step<6;step++) {
    const height=(step+.5)*.125;
    solid("districtClay",-25.25,height/2,37+(step+.5)*3.5/6,4.05,height,3.5/6);
  }
  solid("districtClay",-25.25,.375,42.5,6.9,.75,4);
  for(const x of [-28.70,-21.80]) solid("districtRusset",x,.35,42.5,.14,.70,4);
  face(house,"districtClay",[[-28.7,.75,44.5],[-28.7,0,47.5],[-21.8,0,47.5],[-21.8,.75,44.5]]);
  solid(pine, -22.6, -.04, 54.5, 21.4, .08, 11);
  solid("districtPale",-22.6,5.78,54.5,21.95,.26,11.7);
  for(let x=-32.6;x<-12;x+=1.4) solid(timber,x,5.52,54.45,.15,.24,11.35);
  for (const [x,z] of [[-30.8,52.67],[-30.8,55.33]]) {
    solid(pine,x,.46,z,.55,.12,.52);
    const back=z<54?-.22:.22;
    for(const dx of [-.20,.20]){
      for(const dz of [-.18,.18]) solid(timber,x+dx,.20,z+dz,.07,.40,.07);
      solid(timber,x+dx,.70,z+back,.075,.46,.075);
    }
    solid(pine,x,.87,z+back,.48,.12,.08);
  }
  solid(rim, -27.25, 3.02, 49, 2.55, .84, .56);
  solid(timber, -22, 2.74, 54.575, .36, .52, 2.85);
  for (const x of [-28.47,-26.03]) solid(pine,x,1.28,48.97,.10,2.56,.58);
  for (const x of [-33.16,-28.7,-24.4,-12.08]) solid("districtPale",x,2.70,48.67,.46,5.4,.26);
  const buildTable = (x,z,w,d,h) => {
    solid(timber,x,h-.06,z,w,.12,d);
    for (const side of [-1,1]) for (const end of [-1,1])
      solid(pine,x+side*(w/2-.12),h/2-.04,z+end*(d/2-.12),.14,h-.08,.14);
  };
  for (const b of blocks.filter(block => block.kind === "furniture")) {
    if (b.id.endsWith("-table")) {
      buildTable(b.x,b.z,b.w,b.d,b.h);
      for (let i=0;i<3;i++) solid("districtCanvas",b.x-.64+i*.53,b.h+.035,b.z,.32,.07,.24);
    } else if (b.id.endsWith("-loom")) {
      for (const side of [-1,1]) {
        solid(pine,b.x+side*.90,b.h/2,b.z,.16,b.h,.22);
        solid(timber,b.x+side*.90,.12,b.z,.25,.24,b.d);
      }
      for (const y of [.30,1.56]) solid(timber,b.x,y,b.z,1.95,.14,.18);
      for (let i=0;i<24;i++) solid(i%4===0?"districtMadder":"districtCanvas",b.x-.78+i*.067,.93,b.z,.035,1.18,.06);
    } else if (b.id.endsWith("-well")) {
      for (const side of [-1,1]) {
        solid("districtShale",b.x+side*.69,.42,b.z,.22,.84,1.6);
        solid("districtShale",b.x,.42,b.z+side*.69,1.24,.84,.22);
        solid(pine,b.x+side*.68,1.55,b.z,.12,2.10,.12);
      }
      solid(timber,b.x,2.52,b.z,1.65,.16,.19);
      solid("districtGlass",b.x,.30,b.z,1.24,.03,1.24);
    } else if (!b.id.startsWith("residential-chair-")) {
      solid(timber,b.x,b.h/2,b.z,b.w,b.h,b.d);
      solid(pine,b.x,b.h-.05,b.z,b.w+.06,.10,b.d+.06);
      for (const side of [-1,1]) solid("districtBrass",b.x+side*b.w*.23,b.h*.65,b.z-b.d/2-.03,.17,.055,.06);
    }
  }
  const stairCount=20, tread=8.5/stairCount, rise=3/stairCount;
  for(let step=0;step<stairCount;step++) {
    const y = rise*(step+.5), z = 58.5-tread*(step+.5);
    solid("districtStone",-13.6,y/2,z,3.12,y,tread);
    solid("districtPale",-13.6,y+.006,z+tread*.42,3.12,.012,.06);
  }
  solid("districtStone",-17,2.91,48.88,10.10,.18,2.24);
  strut(house,timber,[-12.10,.96,58.50],[-12.10,3.96,50],.08);
  for(let i=0;i<=5;i++) solid(timber,-12.10,3*i/5+.47,58.5-8.5*i/5,.075,.94,.075);
  for(let i=0;i<=38;i++) solid("districtIron",-22+i*.258,3.48,47.81,.035,.96,.035);
  solid(timber,-17.10,3.96,47.81,9.90,.09,.12);
  solid(timber,-17.10,3.15,47.81,9.90,.065,.09);
  // Preserve the author's textile colours in the geometry and its yarn detail in the surface tile.
  const tileUrl=new URL("./courtyard-kilim.jpg",import.meta.url).href;
  const materials={...scene.materials};
  weave.colors.forEach((color,i)=>{materials["kilim"+i.toString(16)]={color,
    surface:{kind:"limestone",tileUrl,metres:2.88,strength:.19,roughness:.98,specular:.01}};});
  weave.rows.forEach((row,j)=>{
    for(let i=0;i<row.length;) {
      let end=i+1;
      while(end<row.length && row[end]===row[i]) end++;
      const x=-29.2+i*.060, right=-29.2+end*.060, z=51.15+j*.060;
      face(house,"kilim"+row[i],[[x,.019,z],[x,.019,z+.06],[right,.019,z+.06],[right,.019,z]]);
      i=end;
    }
  });
  return {...scene,materials,meshes:[...scene.meshes,house],instances:[...scene.instances,instance(house.id,0,0,0)]};
}

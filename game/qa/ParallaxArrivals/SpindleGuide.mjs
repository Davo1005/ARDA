import {pathToFileURL} from "node:url";
import {readFileSync,writeFileSync} from "node:fs";
const [web,out]=process.argv.slice(2), root=pathToFileURL(web+"/");
const {fieldStory,crewView,coverView,machineLog,platformViews,breaklineStory,gullwingStory}=await import(new URL("frontline-tour.js",root));
const key="cape-town",scene={frontline:JSON.parse(readFileSync(new URL("assets/frontlines.json",root)))[key]};
const crew=crewView(key,scene),cover=coverView(key,scene),machine=machineLog(key,scene);
const platforms=reverse=>platformViews(key,scene,cover,reverse);
const story=fieldStory(key,crew,cover,machine,platforms(false));
const clean=({name,x,z,yaw})=>({name,x,z,yaw});
const rescue=breaklineStory();
if(rescue.views.length!==10||story.views.length!==16)throw new Error("Unexpected quay story");
const stops=rescue.views.map(v=>({...clean(v),detailHeight:v.detailHeight}));
if(process.argv.includes("--gullwing")){
  const epilogue=new Map();
  for(const view of gullwingStory().views){
    const key=[view.x,view.z].join("/");
    if(epilogue.has(key)&&epilogue.get(key).yaw!==view.yaw)throw new Error("Changed sightline "+key);
    epilogue.set(key,clean(view));
  }
  if(epilogue.size!==4)throw new Error("Expected four distinct doorway views");
  stops.push(...epilogue.values());
}
writeFileSync(out,JSON.stringify([...stops,...story.views.map(clean)]));

import {pathToFileURL} from "node:url";
import {readFileSync,writeFileSync} from "node:fs";
const [web,out]=process.argv.slice(2), root=pathToFileURL(web+"/");
const {fieldStory,crewView,coverView,machineLog,platformViews,waymarkStory}=await import(new URL("frontline-tour.js",root));
const key="yerevan",scene={frontline:JSON.parse(readFileSync(new URL("assets/frontlines.json",root)))[key]};
const crew=crewView(key,scene),cover=coverView(key,scene),machine=machineLog(key,scene);
const platforms=reverse=>platformViews(key,scene,cover,reverse);
const story=fieldStory(key,crew,cover,machine,platforms(false));
const clean=({name,x,z,yaw})=>({name,x,z,yaw});
const list=story=>story.choices.map(opts=>opts.map(o=>o.step));
const description={views:story.views.map(clean),guides:[...platforms(false),...platforms(true)].map(clean),links:list(story)};
if(process.argv.includes("--waymark")){
  const extra=waymarkStory();
  description.epilogue=extra.views.map(clean);
  description.options=list(extra);
}
writeFileSync(out,JSON.stringify(description));

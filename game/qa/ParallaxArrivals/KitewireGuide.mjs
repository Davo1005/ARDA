import {writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";

const [web,out]=process.argv.slice(2);
const {kitewireStory}=await import(pathToFileURL(web+"/frontline-tour.js"));
const {views}=kitewireStory();
const tour=views.map(({name,x,z,yaw,detailHeight})=>({name,x,z,yaw,detailHeight}));
if(new Set(tour.map(v=>[v.x,v.z,v.yaw,v.detailHeight].join())).size!==5)
  throw new Error("Expected five distinct station views");
writeFileSync(out,JSON.stringify(tour));

import {worldScene as city} from "/assets/worlds/tokyo/scene.js?umbrella-base";
export {ambientUrl,entryRadioUrl} from "/assets/worlds/tokyo/scene.js?umbrella-base";
import {instance} from "/assets/depot/geometry.js";
import {buildUmbrellaYardShell,umbrellaYardMaterials} from "./umbrella-yard-shell.scene.js";
import {buildUmbrellaSpecimens,umbrellaSpecimenMaterials} from "./umbrella-specimens.js";

const shell=buildUmbrellaYardShell(), exhibits=buildUmbrellaSpecimens();
function install(scene) {
    return {...scene,materials:{...scene.materials,...umbrellaYardMaterials,...umbrellaSpecimenMaterials},
        meshes:[...scene.meshes,shell,exhibits],
        instances:[...scene.instances,instance(shell.id,0,0,0),instance(exhibits.id,0,0,0)]};
}
export const worldScene=install(city);
if(city.prepareBackground)worldScene.prepareBackground=async()=>install(await city.prepareBackground());


// The gate beams, fabric, clay and masonry each keep their local colour in shade.
const palette = {
  granite:"#9e9687", coping:"#c7bba4", joint:"#736c62", gateStone:"#b5aaa0",
  lime:"#dfcfac", hanji:"#ffe2aa", plaster:"#ccad8e", ink:"#2d3638",
  timber:"#71503a", lacquer:"#a34735", bracket:"#37716a", celadon:"#83a18a",
  ochre:"#e8af5e", indigo:"#455c78", persimmon:"#c96f48", cotton:"#e8d3ae",
  tile:"#485360", ridge:"#747e84", shadedTile:"#333f47", bronze:"#846545",
  jar:"#996348", glaze:"#bb845d", hillside:"#798f91", farHill:"#a1b1b1",
  tower:"#d5c9b4", pavement:"#b3a28e", sandstone:"#bea889", boards:"#ac8661"
};
export const materials = Object.fromEntries(Object.entries(palette).map(([id,color]) => [id,{color}]));

function finish(names,kind,cell,metres,strength,roughness,specular) {
  for(const name of names) materials[name].surface={kind,cell,metres,strength,roughness,specular};
}
finish(["pavement","granite","coping","sandstone","gateStone"],"limestone",0,2.8,.62,.89,.07);
finish(["boards","timber","lacquer","bracket"],"limestone",1,1.15,.46,.74,.12);
finish(["indigo","persimmon","cotton","hanji"],"limestone",2,.9,.48,.94,.04);
finish(["tile","shadedTile","ridge"],"wet-tile",3,1.65,.50,.56,.20);
finish(["jar","glaze"],"wet-tile",2,.68,.13,.37,.33);

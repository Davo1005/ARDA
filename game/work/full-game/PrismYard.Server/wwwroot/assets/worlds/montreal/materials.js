// The painted iron and patinated copper recur on the stoops, market windows and clock.
const colors = {
    road: "#6f747a", sidewalk: "#aaa5a0", curb: "#c9c0a9", granite: "#9e9893",
    brick: "#a76551", wine: "#754449", buff: "#c19b7a", cream: "#e2c9a4",
    mortar: "#b88a74", darkIron: "#303b41", iron: "#465a5e", enamel: "#267573",
    copper: "#64958a", copperLight: "#99bb9c", slate: "#596977",
    pane: "#718e98", windowDark: "#364858", warm: "#f3c778", white: "#ede7d0",
    timber: "#9c7758", commuterRed: "#d74b38", cherry: "#a64739", apple: "#bc4b36", pear: "#9eaa58",
    leaf: "#ae6641", maple: "#cc7b44", shadow: "#4f5055",
    tileJoint: "#8c7661", quarry: "#b48f70", quarryLight: "#c59e7c", quarryDark: "#a98069",
    sillStone: "#d5c3a2", ashlar: "#c6ad8d", courtStone: "#abaca2",
    canopyEdge: "#38595a", brass: "#c2a15e", timberDark: "#73503d",
    glassGreen: "#93b8af", glassLight: "#b1c7b8", glassShade: "#809f99",
    linen: "#e6d8ae", awningBlue: "#648498", awningRed: "#9b5446", amberFruit: "#d29451"
};
export const materials = Object.fromEntries(Object.entries(colors).map(([name,color]) => [name,{color}]));
function finish(names, kind, cell, metres, strength, roughness, specular) {
    for (const name of names) materials[name].surface = {kind,cell,metres,strength,roughness,specular};
}
finish(["brick","wine","buff"],"limestone",0,1.72,.85,.94,.07);
finish(["road","sidewalk","granite","curb"],"limestone",1,1.6,.62,.88,.12);
finish(["slate","enamel","copper","copperLight","iron","darkIron"],"brushed-metal",2,1.1,.56,.63,.29);
finish(["timber"],"limestone",3,.85,.68,.89,.08);
finish(["ashlar","sillStone","courtStone"],"limestone",1,1.15,.49,.85,.13);
finish(["quarry","quarryLight","quarryDark"],"limestone",1,.80,.33,.66,.19);
finish(["canopyEdge","brass"],"brushed-metal",2,.7,.47,.50,.38);
finish(["timberDark"],"limestone",3,.82,.65,.83,.09);
for(const name of ["glassGreen","glassLight","glassShade"])
    materials[name].surface={kind:"glass",metres:.76,strength:.18,roughness:.31,specular:.38};
materials.pane.surface = {kind:"glass",metres:1.2,strength:.15,roughness:.22,specular:.45};

import {box, mesh, strut} from "../../depot/geometry.js";

// The parlour, short stair and kitchen share a sightline from street to back gallery.
export function greenDoorHome(layout) {
    const home = mesh("montreal-green-door-home");
    const block = (material,x,y,z,width,height,depth) =>
        box(home,material,x,y,z,width,height,depth);
    const rod = (material,a,b,size) => strut(home,material,a,b,size);
    const colliders = Object.fromEntries(layout.blocks.filter(b=>b.id.startsWith("home-"))
        .map(b=>[b.id.slice(5),b]));

    for (const part of ["party-south","party-north","portal-south","portal-north"]) {
        const b=colliders[part];
        block(part.startsWith("party")?"linen":"cream",b.x,b.h/2,b.z,b.w,b.h,b.d);
    }
    // Leave real, unglazed openings in both elevations. Their sills stop a walking player.
    for (const [prefix,x,base,outside] of [["front",-14,.48,1],["court",-22,1.44,-1]]) {
        const south=colliders[prefix+"-south"], north=colliders[prefix+"-north"];
        block("wine",x,2.275,south.z,.32,4.55,south.d);
        const sill=base+.82, header=base+2.36;
        block("wine",x,sill/2,north.z,.32,sill,north.d);
        block("wine",x,(header+4.55)/2,north.z,.32,4.55-header,north.d);
        for (const z of [north.z-.99,north.z+.99])
            block("wine",x,(sill+header)/2,z,.32,header-sill,.44);
        block("sillStone",x,sill,north.z,.5,.12,1.76);
        block("cream",x,header,north.z,.37,.13,1.74);
        block("timberDark",x,(header+sill)/2,north.z,.085,header-sill,.055);
        const top=base+2.72;
        block("wine",x,(top+4.55)/2,9.44,.32,4.55-top,2.16);
        for(const z of [8.42,10.45]) block("enamel",x,base+1.36,z,.38,2.72,.115);
        block("enamel",x,top,9.44,.38,.15,2.16);
        if(prefix==="front") {
            const leafX=x-.83;
            block("enamel",leafX,base+1.23,8.48,1.58,2.46,.11);
            for(const px of [leafX-.36,leafX+.36]) {
                block("canopyEdge",px,base+.61,8.55,.59,.81,.05);
                block("glassGreen",px,base+1.77,8.55,.59,.78,.05);
            }
            block("brass",leafX-.62,base+1.12,8.59,.10,.10,.11);
        }
        const lightX=x+outside*.26;
        block("darkIron",lightX,base+2.07,8.03,.26,.51,.29);
        block("warm",lightX+outside*.05,base+2.07,8.03,.24,.34,.22);
    }
    block("cream",-17.74,3.93,9.43,.24,1.24,2.04);
    block("timberDark",-17.74,3.29,9.43,.31,.14,2.10);
    block("linen",-18,4.48,10,7.84,.14,5.52);

    for (const s of layout.walkSurfaces.filter(s=>s.id.startsWith("home-"))) {
        const isRamp=s.startY!==s.endY;
        const n=isRamp?Math.round(Math.abs(s.startY-s.endY)/.16):1;
        for(let step=0;step<n;step++) {
            const t=(step+.5)/n, x=s.x+(t-.5)*s.width;
            const y=s.startY+(s.endY-s.startY)*t;
            const material=s.id==="home-stoop"?"sillStone":s.id==="home-kitchen"?"tileJoint":"timber";
            block(material,x,y/2,s.z,s.width/n,y,s.depth);
            if(isRamp) block("quarryLight",x,y+.013,s.z,s.width/n,.026,s.depth);
        }
    }
    for(let z=7.49;z<12.7;z+=.24) block("timberDark",-15.84,.481,z,3.59,.005,.014);
    for(let i=0;i<5;i++) for(let j=0;j<10;j++)
        block((i+j)%2?"quarryLight":"ashlar",-21.70+i*.56,1.447,7.48+j*.56,.54,.014,.54);
    for(const z of [8.14,10.72]) {
        rod("timberDark",[-19.15,2.35,z],[-17.65,1.39,z],.07);
        for(const t of [.1,.9]) block("darkIron",-19.15+t*1.5,1.89-t*.96,z,.045,.9,.045);
    }
    // A striped flatweave and a buttoned two-seat sofa identify the street parlour.
    block("awningRed",-15.85,.494,10.06,2.26,.019,1.55);
    for(const x of [-16.83,-16.73,-14.97,-14.87]) block("linen",x,.506,10.06,.046,.01,1.53);
    const sofa=colliders.sofa;
    block("timberDark",sofa.x,.68,sofa.z,sofa.w,.25,sofa.d);
    block("canopyEdge",sofa.x,1.02,12.36,2.05,.67,.22);
    for(const x of [-16.36,-15.41]) {
        block("enamel",x,.88,11.99,.90,.23,.61);
        block("canopyEdge",x,1.15,12.23,.89,.46,.18);
        for(const dx of [-.21,.21]) block("brass",x+dx,1.17,12.13,.04,.04,.025);
    }
    for(const x of [-16.86,-14.9]) block("enamel",x,.97,12.02,.16,.39,.72);
    block("timberDark",-15.65,.91,7.65,1.58,.86,.56);
    block("timber",-15.65,1.37,7.65,1.67,.09,.60);
    for(let i=0;i<6;i++) block(["wine","cream","enamel"][i%3],-16.25+i*.11,1.56,7.65,.09,.27+(i%3)*.04,.29);
    block("brass",-15.09,1.60,7.65,.07,.40,.07);
    block("linen",-15.09,1.88,7.65,.39,.27,.35);
    block("timberDark",-15.87,2.38,12.64,1.05,.77,.055);
    block("awningBlue",-15.87,2.38,12.60,.91,.62,.035);
    block("sillStone",-15.87,2.22,12.57,.91,.14,.03);

    // Lacquered kitchen fronts, a tiled splashback, a lip around the sink and four hob rings.
    const counter=colliders.counter;
    block("enamel",counter.x,1.91,counter.z,counter.w,.94,counter.d);
    block("cream",counter.x,2.40,counter.z,2.41,.09,.95);
    for(const x of [-21.40,-20.60,-19.80]) {
        block("glassShade",x,1.95,11.57,.70,.66,.045);
        block("brass",x,2.15,11.53,.19,.043,.048);
    }
    for(let i=0;i<7;i++) for(let j=0;j<3;j++)
        block((i+j)%3===0?"glassGreen":"white",-21.57+i*.33,2.55+j*.18,12.66,.32,.17,.035);
    block("iron",-21.10,2.453,11.98,.71,.022,.52);
    block("windowDark",-21.10,2.466,11.98,.57,.008,.39);
    rod("brass",[-21.1,2.45,12.29],[-21.1,2.81,12.29],.052);
    rod("brass",[-21.1,2.8,12.29],[-21.1,2.8,12.02],.052);
    const range=colliders.range;
    block("cream",range.x,1.91,range.z,range.w,.94,range.d);
    block("windowDark",range.x,1.88,8.20,.61,.43,.04);
    block("iron",range.x,2.39,range.z,.85,.07,.76);
    for(const dx of [-.2,.2]) for(const dz of [-.17,.17])
        block("darkIron",range.x+dx,2.44,range.z+dz,.22,.035,.23);
    block("timber",-20.0,2.47,12.04,.55,.05,.34);
    for(const [dx,dz,m] of [[0,0,"apple"],[.14,.04,"pear"],[-.15,-.03,"amberFruit"]])
        block(m,-20.0+dx,2.56,12.04+dz,.13,.13,.13);
    block("timberDark",-20.6,3.15,12.46,2.10,.10,.39);
    for(const x of [-21.2,-20.9,-20.55]) block("white",x,3.29,12.43,.17,.19,.17);

    for(const id of ["balcony-end","balcony-south","balcony-north"]) {
        const b=colliders[id];
        block("enamel",b.x,2.40,b.z,b.w,.075,b.d);
        const alongZ=b.d>b.w, len=alongZ?b.d:b.w, n=Math.ceil(len/.32);
        for(let i=0;i<=n;i++) {
            const d=len*(i/n-.5);
            block("darkIron",b.x+(alongZ?0:d),1.92,b.z+(alongZ?d:0),.042,.96,.042);
        }
    }
    // Low garden beds behind the gallery leave the western service lane clear.
    for(const z of [6.3,13.6]) {
        block("timberDark",-24.4,.27,z,1.24,.54,1.61);
        for(let i=0;i<5;i++) block(i%2?"pear":"leaf",-24.65+(i%2)*.52,.67,z-.45+i*.22,.44,.34,.4);
    }
    for (const z of [6.0,13.8]) block("timberDark",-25.35,1.65,z,.13,3.3,.13);
    rod("iron",[-25.35,3.16,6.0],[-25.35,3.05,13.8],.035);
    for (const [z,m] of [[7.25,"linen"],[8.35,"awningBlue"],[10.1,"white"],[11.3,"awningRed"]])
        block(m,-25.35,2.75,z,.04,.69,.76);
    return home;
}

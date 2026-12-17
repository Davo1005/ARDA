import {box, face, mesh, strut} from "/assets/depot/geometry.js";

const colors = {
    wagasaWood: "#765037", wagasaEnd: "#be9264", wagasaIron: "#373b39",
    wagasaScreen: "#31444a", wagasaScreenEdge: "#596467", wagasaBamboo: "#ebbb77",
    wagasaSplit: "#ab7445", wagasaCane: "#d29055", wagasaThread: "#b36756",
    wagasaKnot: "#eee1b5", wagasaPaper: "#cc4a34", wagasaRusset: "#b14332",
    wagasaFlame: "#de6043", wagasaCream: "#f3d79b", wagasaRim: "#702e2c",
    wagasaPatch: "#354f69", wagasaPatchLight: "#49667d", wagasaSeam: "#86402d"
};
export const umbrellaSpecimenMaterials = Object.fromEntries(
    Object.entries(colors).map(([name,color]) => [name,{color}])
);

const count = 24;
const step = 2*Math.PI/count;
const slope = .18, upright = Math.sqrt(1-slope*slope);
const stations = [[0,.244],[.34,.210],[.68,.103],[.86,-.021],[.89,-.045]];

function crownDepth(radius) {
    for (let i=1;i<stations.length;i++) {
        const [r1,d1]=stations[i],[r0,d0]=stations[i-1];
        if (radius<=r1) return d0+(d1-d0)*(radius-r0)/(r1-r0);
    }
    return stations.at(-1)[1];
}

function display(m,cx,covered) {
    const cz=-13.05;
    // A tilted meridian plane keeps the ribs on their real crown while revealing their depth.
    const at=(u,v,d)=>[cx+u,1.48+upright*v+slope*d,cz-slope*v+upright*d];
    const radial=(angle,r,d,side=0)=>at(r*Math.cos(angle)-side*Math.sin(angle),
        r*Math.sin(angle)+side*Math.cos(angle),d);
    const part=(color,u,y,z,w,h,depth)=>box(m,color,cx+u,y,cz+z,w,h,depth);
    const rod=(col,a,b,width)=>strut(m,col,a,b,width);

    // Low joiner's trestle and recessed indigo display cloth. The exposed tips stand clear of the cloth.
    for (const sign of [-1,1]) {
        part("wagasaWood",sign*.69,.158,-.11,.113,.268,.74);
        part("wagasaEnd",sign*.69,.061,-.10,.204,.073,.80);
        part("wagasaWood",sign*.79,1.20,-.448,.105,2.30,.112);
        rod("wagasaWood",[cx+sign*.79,.29,cz+.23],[cx+sign*.79,.85,cz-.429],.062);
    }
    part("wagasaWood",0,.327,-.105,1.97,.116,.76);
    part("wagasaEnd",0,.398,-.096,2.00,.048,.79);
    part("wagasaIron",0,1.426,-.493,1.973,1.972,.073);
    part("wagasaScreen",0,1.426,-.449,1.916,1.904,.014);
    for (const sign of [-1,1]) {
        part("wagasaScreenEdge",0,1.426+sign*.92,-.437,1.85,.015,.005);
        part("wagasaScreenEdge",sign*.92,1.426,-.437,.015,1.854,.005);
    }
    // Shaft and sliding runner anchored to a forked bracket.
    rod("wagasaWood",at(0,0,-.405),at(0,0,.278),.072);
    for (const sign of [-1,1])
        rod("wagasaEnd",at(sign*.18,-.29,-.33),at(sign*.04,0,-.27),.049);

    // Identical split bamboo crest in each of the 24 meridians on *both* exhibits.
    const radii=[.043,.34,.68,.86,.89];
    function crest(angle,r,w) {
        const d=crownDepth(r);
        return [radial(angle,r,d,-w),radial(angle,r,d+.009),radial(angle,r,d,w)];
    }
    for (let i=0;i<count;i++) {
        const a=i*step,b=(i+1)*step;
        rod("wagasaCane",at(.045*Math.cos(a),.045*Math.sin(a),-.255),
            radial(a,.565,crownDepth(.565)-.012),.017);
        for (let j=0;j<radii.length-1;j++) {
            const lo=radii[j],hi=radii[j+1],width=r=>.013-.003*r/.89;
            const l=crest(a,lo,width(lo)),h=crest(a,hi,width(hi));
            face(m,"wagasaBamboo",[l[0],h[0],h[1],l[1]]);
            face(m,"wagasaSplit",[l[1],h[1],h[2],l[2]]);
        }
        // Lacquered ferrules bind the tips. The same two rows of lacing locate the paper ribs.
        rod("wagasaKnot",radial(a,.853,crownDepth(.853)+.008),radial(a,.88,crownDepth(.88)+.008),.028);
        for (const [r,thread] of [[.34,"wagasaThread"],[.675,"wagasaKnot"]]) {
            const middle=radial(a+step*.5,r*.992,crownDepth(r)-.030);
            rod(thread,radial(a,r,crownDepth(r)-.004),middle,.010);
            rod(thread,middle,radial(b,r,crownDepth(r)-.004),.010);
        }
    }

    // Each paper gore lies directly over its two measured rib crests, with a shallow fold halfway.
    if (covered) {
        const sheet=(sector,f,r,raise=0)=>{
            const angle=(sector+f)*step;
            const fold=(1-Math.abs(2*f-1))*.019*r/.89;
            return radial(angle,r,crownDepth(r)+.015-fold+raise);
        };
        const rings=[.042,.34,.525,.540,.552,.59,.68,.754,.772,.792,.813,.856,.873];
        const panelFinish=(r,sector,half)=>{
            if ((r>=.525&&r<.540)||(r>=.552&&r<.59)||(r>=.772&&r<.792)) return "wagasaCream";
            if (r>=.856 || r>=.754&&r<.772 || r>=.792&&r<.813) return "wagasaRim";
            return half ? "wagasaPaper" : sector%3===0 ? "wagasaFlame":"wagasaRusset";
        };
        for (let i=0;i<count;i++) {
            for (const f of [0,.5]) for (let j=0;j<rings.length-1;j++) {
                const lo=rings[j],hi=rings[j+1];
                face(m,panelFinish(lo,i,f),[sheet(i,f,lo),sheet(i,f,hi),sheet(i,f+.5,hi),sheet(i,f+.5,lo)]);
            }
            // A tapered darker paper seam follows the bamboo beneath it.
            face(m,"wagasaSeam",[sheet(i,0,.067,.0015),sheet(i,0,.522,.0015),
                sheet(i,.023,.522,.0015),sheet(i,.071,.067,.0015)]);
        }
        // The indigo patch crosses two gores. Split it at the same folds and meridian
        // stations as the paper underneath so its stitches stay on the curved canopy.
        const patchRings=[.374,.525,.540,.552,.59,.68,.722];
        for (const sector of [3,4]) {
            const low=sector===3?.055:0, high=sector===4?.945:1;
            for (const [f,g,color] of [[low,.5,"wagasaPatch"],[.5,high,"wagasaPatchLight"]]) {
                for (let j=0;j<patchRings.length-1;j++) {
                    const lo=patchRings[j],hi=patchRings[j+1];
                    face(m,color,[sheet(sector,f,lo,.004),sheet(sector,f,hi,.004),
                        sheet(sector,g,hi,.004),sheet(sector,g,lo,.004)]);
                }
            }
            for(const r of [.389,.707]) for(const f of [.18,.42,.67])
                rod("wagasaKnot",sheet(sector,f,r,.010),sheet(sector,f+.135,r,.010),.009);
        }
        for (const [sector,f] of [[3,.105],[4,.865]]) for (const r of [.42,.47,.52,.57,.62,.67])
            rod("wagasaKnot",sheet(sector,f,r-.012,.010),sheet(sector,f+.036,r+.012,.010),.009);
    }

    // Concentric cap around the shaft, tied in indigo on the paper face.
    for (let i=0;i<count;i++) {
        const a=i*step,b=(i+1)*step;
        for (const [r1,d1,r2,d2,col] of [
            [.071,.246,.069,.274,"wagasaRim"],[.069,.274,.042,.287,"wagasaKnot"],
            [.042,.287,.023,.307,"wagasaPatch"]
        ]) face(m,col,[radial(a,r1,d1),radial(b,r1,d1),radial(b,r2,d2),radial(a,r2,d2)]);
        face(m,"wagasaEnd",[at(0,0,.310),radial(a,.023,.307),radial(b,.023,.307)]);
    }
    part("wagasaIron",0,.482,.155,.38,.106,.033);
    const marks=covered?2:1;
    for(let i=0;i<marks;i++)part("wagasaCream",(i-(marks-1)/2)*.044,.482,.175,.020,.067,.006);
}

export function buildUmbrellaSpecimens() {
    const model=mesh("tokyo-umbrella-specimens");
    display(model,47.15,false);
    display(model,50.28,true);
    return model;
}


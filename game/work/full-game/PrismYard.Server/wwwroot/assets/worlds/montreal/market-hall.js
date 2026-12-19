import {box, face, mesh, strut} from "../../depot/geometry.js";

function paving(model, material, x0, x1, z0, z1, y) {
    face(model, material, [[x0,y,z0], [x0,y,z1], [x1,y,z1], [x1,y,z0]]);
}

function marketFloor(model, entry, exit) {
    // A continuous field of quarry tile ends at the timber loading doors. Its two
    // limestone borders turn with the public aisle between the produce stands.
    const west = entry.x + .24, east = exit.x - .24;
    paving(model, "tileJoint", west, east, -6.75, 6.75, .041);
    const tones = ["quarry", "quarryLight", "quarry", "quarryDark", "quarryLight"];
    for (let row = 0; row < 12; row++) {
        const z = -6.75 + row * 1.125;
        const shift = row % 2 * .66;
        for (let column = -1; column < 11; column++) {
            const x = west + column * 1.32 + shift;
            const left = Math.max(west, x + .014), right = Math.min(east, x + 1.306);
            if (right > left) paving(model, tones[(row * 3 + column + 6) % tones.length],
                left, right, z + .014, z + 1.111, .047);
        }
    }
    for (const side of [-1,1]) {
        const offset = side * 1.12, bend = 7 - offset;
        const z0 = entry.z + offset, z1 = exit.z + offset;
        paving(model, "sillStone", west, bend, z0-.055, z0+.055, .052);
        paving(model, "sillStone", bend-.055, bend+.055, z0-.055, z1+.055, .052);
        paving(model, "sillStone", bend, east, z1-.055, z1+.055, .052);
    }
}

function stonePortal(model, door, street) {
    const sign = door.normal[0], half = door.width / 2;
    const x = door.x, z = door.z;
    for (const side of [-1,1]) {
        // The east lane runs parallel to the court wall. Keep the courtyard
        // face close to its stone skin so the jamb cannot hide players along
        // that sightline. Keep the full return inside the hall.
        const edge = z + side * half;
        for (let course = 0; course < 7; course++) {
            const foot = course === 0, capital = course === 6;
            const width = foot ? .78 : capital ? .84 : .60;
            const inside = foot || capital ? .43 : .37;
            // The bottom two courses overlap the wider granite plinth.
            const outside = street ? inside : course < 2 ? .2533 : .241;
            const relief = street ? .085 : .0007;
            const detailX = x+sign*(outside+(street ? .045 : .0012));
            box(model, course % 3 === 1 ? "sillStone" : "ashlar",
                x+sign*(outside-inside)/2, .245+course*.465,
                edge+side*(width/2+.02), inside+outside, .451, width);
            box(model, "sillStone", detailX, .245+course*.465,
                edge+side*.23, relief, .431, .20);
        }
        // Inner reveal and worn sill are visible on the return through the doorway.
        box(model, "darkIron", x-sign*.30, 1.63, edge+side*.10, .12, 3.22, .18);
    }
    const sillLength = street ? 1.8 : 1.22;
    paving(model, "sillStone", x-sillLength/2, x+sillLength/2, z-half, z+half, .058);
    box(model, street ? "canopyEdge" : "timberDark", x,3.31,z,.87,.18,door.width+.62);
    box(model, "ashlar", x,3.47,z,.72,.14,door.width+.92);
}

function streetMarquee(model, door) {
    const x = door.x, z = door.z, outer = x-2.12, inner = x-.32;
    const width = door.width + 1.96, side = width/2, bays = 7;
    // Granite setts fan out from the sill into the public pavement.
    const sett=(radius,angle)=>[x-.40-radius*Math.cos(angle),.049,z+radius*Math.sin(angle)];
    for(let course=0;course<5;course++){
        const inside=.44+course*.49, count=7+2*course;
        for(let n=0;n<count;n++){
            const a=-Math.PI/2+Math.PI*n/count+.008, b=a+Math.PI/count-.016;
            face(model,(n+course)%3===1?"courtStone":"sillStone",
                [sett(inside,a),sett(inside+.468,a),sett(inside+.468,b),sett(inside,b)]);
        }
    }
    for (let i = 0; i < bays; i++) {
        const a = z-side + i*width/bays, b = a+width/bays;
        const glass = [[outer,3.66,a],[inner,3.94,a],[inner,3.94,b],[outer,3.66,b]];
        face(model, i%3 === 1 ? "glassLight" : "glassGreen", [...glass].reverse());
        face(model, "glassShade", glass.map(([px,py,pz])=>[px,py-.028,pz]));
        strut(model, "canopyEdge", [outer,3.67,a], [inner,3.95,a], .048);
    }
    strut(model, "canopyEdge", [outer,3.67,z+side], [inner,3.95,z+side], .048);
    box(model, "enamel", outer,3.59,z,.13,.21,width+.16);
    box(model, "brass", outer-.068,3.65,z,.026,.033,width+.16);
    for (const s of [-1,1]) {
        const end = z+s*(side-.26);
        strut(model,"darkIron",[inner,2.78,end],[outer+.12,3.54,end],.09);
        strut(model,"enamel",[inner,3.58,end],[outer+.12,3.54,end],.075);
        for (let i=1;i<5;i++) {
            const t=i/5, atX=inner+(outer+.12-inner)*t;
            strut(model,"darkIron",[atX,2.78+.76*t,end],[atX,3.58-.04*t,end],.038);
        }
    }
}

function courtDoors(model, door) {
    const x = door.x, z = door.z;
    for (const side of [-1,1]) {
        const edge = z+side*(door.width/2+.62);
        // Sliding freight leaves park against the masonry on the hall side.
        for(let plank=0;plank<6;plank++) {
            box(model,plank%3 ? "timber" : "timberDark",x-.31,1.44,
                edge+side*(plank*.20+.10),.11,2.78,.19);
        }
        for(const y of [.45,2.36]) box(model,"timberDark",x-.39,y,edge+side*.6,.08,.12,1.20);
        strut(model,"timberDark",[x-.405,.46,edge],[x-.405,2.37,edge+side*1.19],.10);
        for(const t of [.22,.98]) box(model,"darkIron",x-.38,2.98,edge+side*t,.10,.30,.095);
    }
    box(model,"darkIron",x-.44,3.09,z,.12,.11,door.width+3.65);
    for(let i=0;i<5;i++) {
        const a = x+.28+i*.68;
        for(let j=0;j<4;j++) {
            const b=z-2.12+j*1.06;
            paving(model,(i+j)%3===0?"sillStone":"courtStone",a,a+.66,b,b+1.04,.055);
        }
    }
    for(let i=0;i<15;i++) {
        box(model,"darkIron",x+3.82,.053,z-1.96+i*.28,.19,.018,.18);
    }
}

function carriageCourt(model, house, open) {
    const {x,z,w,d,h}=house, front=z-d/2, side=x-w/2;
    const span=3.35, spring=2.36;
    // The open carriage arch faces the approach from the market. The cornice
    // wraps their corner to lead the eye along the adjoining courtyard lane.
    if(open) {
        for(const side of [-1,1])box(model,"sillStone",x+side*(w+span)/4,.27,front-.07,(w-span)/2,.53,.14);
    } else {
        box(model,"sillStone",x,.27,front-.07,w,.53,.14);
        box(model,"timberDark",x,1.15,front-.16,span,2.30,.12);
        for(let i=0;i<12;i++) {
            const px=x-span/2+(i+.5)*span/12;
            box(model,i%4===0?"canopyEdge":"enamel",px,1.18,front-.231,span/12-.018,2.27,.046);
        }
        for(const sign of [-1,1]){
            const px=x+sign*span*.25;
            for(const y of [.30,1.58])box(model,"canopyEdge",px,y,front-.265,span*.48,.095,.035);
            strut(model,"canopyEdge",[px-sign*.71,.38,front-.28],[px+sign*.71,1.48,front-.28],.10);
            box(model,"brass",x+sign*.16,1.06,front-.31,.07,.19,.055);
        }
    }
    box(model,"sillStone",side-.07,.27,z,.14,.53,d);
    box(model,"sillStone",x,h-.31,front-.14,w+.25,.22,.27);
    box(model,"sillStone",side-.14,h-.31,z,.27,.22,d+.25);
    for(const sign of [-1,1]){
        for(let row=0;row<5;row++)
            box(model,row%2?"ashlar":"sillStone",x+sign*(span/2+.15),.24+row*.47,front-.13,.29,.46,.26);
    }
    const point=(t,outer,depth)=>[x+(span/2+outer)*Math.cos(t),spring+(.58+outer)*Math.sin(t),front-depth];
    for(let k=0;k<13;k++){
        const a=Math.PI*k/13,b=Math.PI*(k+1)/13;
        const p=point(a,0,.16),q=point(b,0,.16);
        face(model,"glassShade",[[x,spring,front-.16],q,p]);
        face(model,k===6?"sillStone":"ashlar",[point(a,0,.27),point(b,0,.27),point(b,.23,.27),point(a,.23,.27)]);
        if(k%2===0)strut(model,"darkIron",[x,spring,front-.20],point(a,0,.20),.035);
    }
    for(const offset of [-1.72,0,1.72]) {
        const px=x+offset;
        box(model,"ashlar",px,4.09,front-.085,1.12,1.24,.16);
        box(model,"windowDark",px,4.11,front-.18,.90,1.04,.07);
        box(model,"pane",px,4.11,front-.22,.75,.86,.03);
        box(model,"cream",px,4.11,front-.25,.042,.92,.035);
        box(model,"cream",px,4.09,front-.25,.82,.043,.035);
        box(model,"sillStone",px,3.48,front-.16,1.24,.13,.31);
    }
    for(const offset of [-.29,0,.29]){
        const pz=z+offset*d, cy=h*.62;
        for(const s of [-1,1]){
            box(model,"timberDark",side-.085,cy,pz+s*.88,.15,1.91,.45);
            for(let slat=0;slat<6;slat++)
                box(model,"canopyEdge",side-.18,cy-.72+slat*.28,pz+s*.88,.04,.115,.36);
        }
        box(model,"sillStone",side-.12,cy-.95,pz,.28,.15,1.52);
    }
    box(model,"copper",side-.19,h*.45,front+.34,.13,h*.87,.13);
    // Flat runner and granite setts mark the turn out of the hall toward the maple.
    for(let row=0;row<8;row++){
        const z0=5.13+row*.48;
        for(let col=0;col<4;col++){
            const x0=15.76+col*.57;
            paving(model,(row+col)%4===0?"sillStone":"courtStone",x0,x0+.55,z0,z0+.46,.051);
        }
    }
}

function stall(model, counter) {
    const {x,z,w,d} = counter, outward = -Math.sign(z);
    const flowers = counter.id === "flower-counter";
    box(model,"enamel",x,.47,z,w*.95,.93,d*.94);
    box(model,"timberDark",x,.13,z,w*.96,.15,d*.95);
    box(model,"timber",x,.98,z,w,.13,d);
    const sideZ=z+outward*(d*.47+.012);
    for (let i=0;i<4;i++) {
        const px=x-w/2+(i+.5)*w/4;
        box(model,"canopyEdge",px,.5,sideZ,w*.20,.57,.045);
        box(model,"enamel",px,.5,sideZ+outward*.026,w*.20-.09,.47,.028);
    }
    const width=w*.91, back=z-outward*d*.48, front=z+outward*(d*.5+.03);
    for (let i=0;i<11;i++) {
        const left=x-width/2+i*width/11, right=left+width/11;
        const cloth=i%2 ? "linen" : flowers ? "awningBlue" : "awningRed";
        const top=[[left,2.61,back],[right,2.61,back],[right,2.39,front],[left,2.39,front]];
        face(model,cloth,top);
        face(model,cloth,[...top].reverse().map(([px,py,pz])=>[px,py-.018,pz]));
        const hem=[[left,2.39,front],[right,2.39,front],[right,2.27,front],
            [(left+right)/2,2.22,front],[left,2.27,front]];
        face(model,cloth,outward>0 ? [...hem].reverse() : hem);
        face(model,cloth,outward>0 ? hem : [...hem].reverse());
    }
    for (const side of [-1,1]) {
        const post=x+side*(width/2-.04);
        box(model,"canopyEdge",post,1.82,back,.06,1.60,.06);
        strut(model,"darkIron",[post,2.19,back],[post,2.39,front],.052);
    }
    for(let i=0;i<4;i++) {
        const cx=x-width/2+(i+.5)*width/4, crate=width/4-.12;
        for(const end of [-1,1]) {
            box(model,"timberDark",cx,1.16,z+end*d*.29,crate,.20,.045);
            box(model,"timber",cx+end*crate/2,1.16,z,.045,.20,d*.60);
        }
        for(let j=0;j<6;j++) {
            const px=cx+((j%3)-1)*crate*.26, pz=z+(Math.floor(j/3)-.5)*d*.27;
            const y=flowers ? 1.49+(j%3)*.09 : 1.25;
            const color=flowers ? ["maple","linen","cherry"][i%3] : ["apple","pear","amberFruit","cherry"][i];
            if(flowers) {
                strut(model,"enamel",[px,1.09,pz],[px,y,pz],.024);
                const leaf=[[px,1.18,pz],[px+.105,1.32,pz+.04],[px+.14,1.44,pz+.065],[px+.05,1.36,pz+.045]];
                face(model,"pear",leaf);
                face(model,"pear",[...leaf].reverse());
            }
            const radius=flowers ? .12 : .135;
            const ring=Array.from({length:6},(_,k)=>[px+radius*Math.cos(k*Math.PI/3),y,pz+radius*Math.sin(k*Math.PI/3)]);
            for(let k=0;k<6;k++) {
                const a=ring[k], b=ring[(k+1)%6];
                if(flowers) {
                    const theta=(k+.5)*Math.PI/3;
                    face(model,color,[a,[px+radius*Math.cos(theta),y+.095,pz+radius*Math.sin(theta)],b]);
                    face(model,"amberFruit",[b,[px,y+.018,pz],a]);
                } else {
                    const crown=[px+(a[0]-px)*.57,y+.077,pz+(a[2]-pz)*.57];
                    const next=[px+(b[0]-px)*.57,y+.077,pz+(b[2]-pz)*.57];
                    face(model,color,[a,crown,next,b]);
                    face(model,color,[crown,[px,y+.060,pz],next]);
                }
                face(model,color,[b,[px,y-.10,pz],a]);
            }
        }
    }
}

export function marketHall(layout) {
    const model=mesh("montreal-market-hall");
    const entry=layout.doors.find(d=>d.id==="market-street");
    const exit=layout.doors.find(d=>d.id==="market-court");
    marketFloor(model,entry,exit);
    stonePortal(model,entry,true);
    streetMarquee(model,entry);
    stonePortal(model,exit,false);
    courtDoors(model,exit);
    carriageCourt(model,layout.carriageHouse ?? layout.blocks.find(b=>b.id==="coach-house"),Boolean(layout.carriageHouse));
    for(const counter of layout.blocks.filter(b=>b.id.endsWith("-counter"))) stall(model,counter);
    return model;
}

import {box, face, mesh, strut} from "../../depot/geometry.js";

function stoop(model, x, z) {
    const height = 3.52, count = 19, sweep = 1.37 * Math.PI, end = -.5 * Math.PI;
    const point = (a,r,y) => [x+r*Math.cos(a),y,z+r*Math.sin(a)];
    box(model,"iron",x,height/2,z,.108,height,.108);
    for (let i=0; i<count; i++) {
        const a=end-sweep+sweep*i/count, b=a+sweep/count, y=height*(i+1)/count;
        const tread=[point(a,.21,y),point(b,.21,y),point(b,1.16,y),point(a,1.16,y)];
        face(model,"iron",tread);
        face(model,"slate",[tread[2],tread[3],point(a,1.16,y-.08),point(b,1.16,y-.08)]);
        face(model,"darkIron",[tread[0],tread[3],point(a,1.16,y-.13),point(a,.21,y-.13)]);
        strut(model,"darkIron",point(a,1.14,y-.02),point(a,1.14,y+.82),.034);
        strut(model,"enamel",point(a,1.14,y+.82),point(b,1.14,y+.82+height/count),.052);
    }
}
function transom(model,x,z) {
    for(let i=0;i<12;i++){
        const a=i*Math.PI/12,b=(i+1)*Math.PI/12;
        const arc=(t,r)=>[x,3.19+Math.sin(t)*r,z+Math.cos(t)*r];
        const outline=[arc(a,1.35),arc(b,1.35),arc(b,1.62),arc(a,1.62)];
        face(model,i%3?"cream":"granite",x<1?outline:outline.slice().reverse());
        if(i%2===0) strut(model,"iron",arc(a,.22),arc(a,1.33),.037);
    }
    strut(model,"iron",[x,3.2,z-1.38],[x,3.2,z+1.38],.065);
}
function lamp(model,x,y,z) {
    strut(model,"darkIron",[x,4.8,z],[x,y+.3,z],.036);
    box(model,"iron",x,y+.16,z,.47,.1,.47);
    box(model,"warm",x,y-.05,z,.31,.35,.31);
    box(model,"iron",x,y-.23,z,.39,.06,.39);
}
function endGable(model,x) {
    const triangle=[[x,4.79,-7],[x,7.05,0],[x,4.79,7]];
    face(model,"enamel",x<1?triangle:triangle.slice().reverse());
    face(model,"timber",x<1?triangle.slice().reverse():triangle);
    const front=x+(x<1?-.035:.035);
    for(let k=-2;k<=2;k++) {
        const z=k*1.52,h=1.44-.37*Math.abs(k);
        box(model,"cream",front,5.02+h/2,z,.085,h+.17,1.36);
        box(model,"pane",front,5.02+h/2,z,.11,h,1.18);
        box(model,"iron",front,5.02+h/2,z,.13,h,.05);
    }
}
function attic(model,x,z,w,d,h,tone) {
    box(model,tone,x,h/2,z,w,h,d);
    box(model,"granite",x,h+.1,z,w+.24,.28,d+.24);
    const towardCentre=z<0?1:-1, front=z+towardCentre*(d/2+.035);
    for(let j=1;j<=2;j++) for(let i=-1;i<=1;i++)
        box(model,"pane",x+i*w*.28,1+j*h*.25,front,.84,1.27,.09);
}
export function streetscape(layout) {
    const ironwork=mesh("montreal-curved-stoops"), interior=mesh("montreal-trusses-and-transoms");
    const neighbourhood=mesh("montreal-hillside-and-lofts");
    for(const b of layout.blocks.filter(b=>b.id.startsWith("front-stair"))) stoop(ironwork,b.x,b.z);
    for(const [x,z] of [[-.27,-2],[14.27,3]]) transom(interior,x,z);
    for(const x of [-.08,14.08]) endGable(interior,x);
    for(const x of [1.1,5,9,12.9]) {
        lamp(interior,x,3.63,0);
        for(const sign of [-1,1]){
            strut(interior,"iron",[x,4.76,sign*6.45],[x,5.63,sign*3.8],.072);
            strut(interior,"iron",[x,5.63,sign*3.8],[x,4.76,sign*1.4],.072);
        }
    }
    for(const [x,z] of [[17,10],[19,-2]]){
        // The grate and its four inlaid quadrants lie flush with the paving.
        box(interior,"iron",x,.045,z,1.55,.06,1.55);
        for(let i=-3;i<=3;i++)box(interior,"granite",x+i*.19,.082,z,.035,.014,1.4);
    }
    // Layers beyond the district boundary give open streets a roofline and a low wooded ridge.
    for(const sign of [-1,1]){
        for(let i=0;i<8;i++){
            const x=-31+i*8.5,z=sign*(31+(i%3)*2);
            attic(neighbourhood,x,z,6.8+(i%2),5.5,6+(i*7%5),i%3?"brick":"buff");
        }
    }
    for(const side of [-1,1]) for(let i=0;i<4;i++)
        attic(neighbourhood,side*(32+i%2*3),-17+i*12,6,8,7+i%3,side>0?"wine":"buff");
    for(let i=0;i<20;i++) {
        const x=-104+i*10,t=i/20, n=(i+1)/20;
        const ridge=u=>10+16*Math.sin(u*Math.PI)**2+2*Math.sin(u*Math.PI*5);
        face(neighbourhood,"slate",[[x,-1,68],[x,ridge(t),68],[x+10,ridge(n),68],[x+10,-1,68]]);
    }
    return [ironwork,interior,neighbourhood];
}

import { band, device, jewel, slab, strut } from "./forms.js";

const art=device("tempo-dial",{skinPanel:"#9db76a", casing:"#414c45", ivory:"#e8e5c4", lime:"#c9ed7a"});
const part=art.mesh;
slab(part,[[-0.063,-0.071],[0.018,-0.067],[0.053,0.094],[-0.037,0.103]],0.056,"casing","ivory");
slab(part,[[-0.155,0.024],[0.174,0.025],[0.183,0.064],[0.144,0.089],[-0.128,0.088]],0.127,"casing","ivory");
slab(part,[[-0.122,0.085],[-0.077,0.24],[0.063,0.261],[0.139,0.09]],0.106,"skinPanel","casing");
// The tilted metronome and lozenge weight give this clock a tall, asymmetric crest.
strut(part,"ivory",[0,0.171,0.025],[0,0.381,0.158],0.022);
jewel(part,[[0.09,0.324],[0.132,0.372],[0.178,0.336],[0.136,0.293]],0.046,"lime","casing");
for(const x of [-0.058,0.058]) {
  band(part,-0.005,0.162,0.055,0.055,0.009,0.009,12,"ivory","casing",x);
  strut(part,"lime",[x,0.162,-0.005],[x,0.184,0.021],0.008);
}
export default art;

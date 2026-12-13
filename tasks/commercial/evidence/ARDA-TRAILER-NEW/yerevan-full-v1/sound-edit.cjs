// Studio's 50-second edit. Supply a destination for the uncompressed mix.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const root=__dirname,first=path.join(root,'../yerevan-platform-01'),rate=48000,seconds=50;
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const clamp=x=>Math.max(0,Math.min(1,x));
const smooth=x=>{const n=clamp(x);return n*n*(3-2*n)};
function readWave(file){
  const b=fs.readFileSync(file); let channels,hz,pcm;
  for(let at=12;at+8<=b.length;){const len=b.readUInt32LE(at+4),start=at+8,name=b.toString('ascii',at,at+4);
    if(name==='fmt '){if(b.readUInt16LE(start)!==1||b.readUInt16LE(start+14)!==16)throw Error('PCM16 required: '+file);channels=b.readUInt16LE(start+2);hz=b.readUInt32LE(start+4)}
    if(name==='data')pcm=b.subarray(start,start+len);at=start+len+(len%2)}
  const size=pcm.length/(2*channels);
  return Array.from({length:channels},(_,c)=>Float32Array.from({length:Math.round(size*rate/hz)},(_,i)=>{
    const n=i*hz/rate,j=Math.min(size-1,Math.floor(n)),k=Math.min(size-1,j+1);
    return (pcm.readInt16LE((j*channels+c)*2)*(1-(n-j))+pcm.readInt16LE((k*channels+c)*2)*(n-j))/32768;
  }));
}
function wave(channels){
  const n=channels[0].length,count=channels.length,b=Buffer.alloc(44+2*n*count);
  b.write('RIFF');b.writeUInt32LE(b.length-8,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);
  b.writeUInt16LE(count,22);b.writeUInt32LE(rate,24);b.writeUInt32LE(rate*count*2,28);b.writeUInt16LE(count*2,32);
  b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(b.length-44,40);
  for(let i=0;i<n;i++)for(let c=0;c<count;c++)b.writeInt16LE(Math.round(32767*Math.max(-1,Math.min(1,channels[c][i]))),44+2*(i*count+c));
  return b;
}
function voice(name,kind){
  const [raw]=readWave(path.join(root,'voices',name+'.wav'));let hi=0,lo=0,peak=0;
  const hp=1-Math.exp(-2*Math.PI*(kind==='radio'?290:kind==='station'?200:75)/rate);
  const lp=1-Math.exp(-2*Math.PI*(kind==='radio'?2900:kind==='station'?3850:9200)/rate);
  const out=raw.map(v=>{hi+=hp*(v-hi);lo+=lp*(v-hi-lo);const s=Math.tanh(lo*(kind==='radio'?2.0:1.4));peak=Math.max(peak,Math.abs(s));return s});
  return out.map(v=>.78*v/peak);
}
const channels=[new Float32Array(seconds*rate),new Float32Array(seconds*rate)],events=[];
function place(t,track,gain=1,pan=0,speed=1){
  const at=Math.round(t*rate),span=Math.min(Math.floor(track.length/speed),seconds*rate-at);
  for(let i=0;i<span;i++){const s=track[Math.floor(i*speed)]*gain;channels[0][at+i]+=s*Math.sqrt((1-pan)/2);channels[1][at+i]+=s*Math.sqrt((1+pan)/2)}
}
function utterance(name,start,kind,gain,pan){
  const track=voice(name,kind);place(start,track,gain,pan);
  events.push({name,start,end:+(start+track.length/rate).toFixed(4),perspective:kind});
  return track;
}
const wind=readWave(path.join(first,'platform-wind.wav'));
for(let c=0;c<2;c++){
  channels[c].set(wind[c]);
  for(let i=10*rate;i<seconds*rate;i++){
    const t=i/rate,a=wind[c][Math.floor(((t-10)%7.6+1)*rate)],b=wind[1-c][Math.floor(((t-10)%8.3+.7)*rate)];
    const lull=1-.98*smooth((t-16.12)/.35)*(1-smooth((t-17.67)/.7));
    const gain=(.27+.27*smooth((t-14.4)/.45)*(1-smooth((t-16.1)/.6)))*lull*smooth((t-10)/.28)*(1-smooth((t-46.6)/2.8));
    channels[c][i]=(a*.72+b*.35)*gain;
  }
}
const pa=utterance('station-announcement',10.70,'station',.89,-.14);
place(10.775,pa,.15,.36);place(10.885,pa,.065,-.32);
const [knocks]=readWave(path.join(first,'later-glass-three.wav'));
place(16.68,knocks,.91,-.15);events.push({name:'inside-glass-knocks',onsets:[16.76,17.11,17.52]});
let seed=0x62e59a;const noise=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2147483648-1};
function texture(t,dur,gain,shape,pan){
  let high=0,low=0;
  const track=Float32Array.from({length:Math.round(rate*dur)},(_,i)=>{const x=i/(rate*dur),n=noise();high+=.28*(n-high);low+=.035*(n-low);return (high-low)*Math.sin(Math.PI*x)**1.5*shape(x)});
  place(t,track,gain,pan);
}
texture(20.24,1.57,.23,x=>.5+.5*Math.sin(3.2*x)**2,-.12);
for(const [t,d,g] of [[25.48,.12,.85],[25.68,.19,.62],[25.96,.09,.77],[31.92,.075,.53],[40.47,.12,.52],[41.61,.09,.48],[43.18,.17,.42]])texture(t,d,g,x=>.60+.40*Math.sin(27*x)**2,.23);
const tokyo=voice('tokyo-dry','radio'),tokyoFile='tokyo-radio-performance.wav';
fs.writeFileSync(path.join(root,tokyoFile),wave([tokyo]));
// The reusable performance itself feeds the film. Static and wind are separate tracks.
const [printedTokyo]=readWave(path.join(root,tokyoFile));place(26.20,printedTokyo,.94,.16);
events.push({name:'Tokyo',source:tokyoFile,start:26.20,end:26.20+printedTokyo.length/rate,sha256:hash(fs.readFileSync(path.join(root,tokyoFile)))});
utterance('player-reply',32.08,'near',1,0);
utterance('city-rio',40.68,'radio',.88,.12);
const calls=['city-tokyo','city-yerevan','city-rio'].map(id=>voice(id,'radio'));
// Only city callsigns from the approved scene. Rio is alone before the chorus.
for(const [time,id,pan,gain,speed] of [[41.75,0,-.20,.55,.99],[42.26,1,.30,.62,1.04],[42.88,2,.05,.48,.94],
  [43.07,0,-.31,.49,1.09],[43.47,1,.23,.46,.94],[43.67,2,-.05,.37,1.1],
  [44.02,0,.22,.44,.96],[44.30,1,-.24,.47,1.08],[44.58,2,.14,.41,.98],[44.81,0,-.10,.38,1.05],[45.07,1,.31,.3,1.05]]){
  place(time,calls[id],gain,pan,speed);
}
const peak=channels.reduce((max,ch)=>ch.reduce((p,v)=>Math.max(p,Math.abs(v)),max),0);
if(peak>.99)for(const ch of channels)for(let i=10*rate;i<ch.length;i++)ch[i]*=.99/peak;
fs.writeFileSync(process.argv[2],wave(channels));
fs.writeFileSync(path.join(root,'mix-events.json'),JSON.stringify({durationSeconds:seconds,sampleRateHz:rate,dialogueAndKnocks:events,
  silentMouth:{line:'How many of us are there?',start:34.58,end:37.72},radioChorus:[41.75,46.1],title:[46.45,50],tokyoPerformanceSha256:hash(fs.readFileSync(path.join(root,tokyoFile)))},null,2)+'\n');

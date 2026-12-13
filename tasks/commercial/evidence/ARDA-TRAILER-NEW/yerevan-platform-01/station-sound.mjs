// Studio originals. The opening mix contains only wind. The three glass knocks
// are a separate source for the later carriage beat, after the announcement.
import { writeFile } from 'node:fs/promises';
const rate=48000, turn=2*Math.PI;
const smooth=x=>{const n=Math.max(0,Math.min(1,x));return n*n*(3-2*n)};
function random(seed){
    return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2147483648-1};
}
function windFilter(seed){
    const noise=random(seed);
    let rumble=0, floor=0, air=0, mid=0, whisper=0;
    return (gust,t)=>{
        const n=noise();
        rumble+=.010*(n-rumble);floor+=.0028*(n-floor);
        mid+=(.061+.036*gust)*(n-mid);
        air+=(.212+.091*gust)*(n-air);
        whisper+=.42*(n-whisper);
        return (rumble-floor)*1.48+(air-mid)*(.18+.25*gust)
            +(whisper-air)*(.028+.018*Math.sin(t*1.2));
    };
}
function makeWind(){
    const center=windFilter(38511), left=windFilter(74281), right=windFilter(19605);
    return t=>{
        const gust=smooth((t-2.36)/.84)*(1-smooth((t-4.60)/2.1));
        const level=(.46+.50*gust+.05*Math.sin(t*1.2))*smooth(t/.22)*(1-.99*smooth((t-9.62)/.38));
        const shared=.61*center(gust,t);
        return [(shared+.53*left(gust,t))*level,(shared+.53*right(gust,t))*level];
    };
}
function glass(t){
    let sample=0;
    for(const [start,strength] of [[.08,.9],[.43,1],[.84,.81]]){
        const age=t-start;
        if(age<0)continue;
        const attack=-Math.expm1(-age/.0018);
        const ring=(f,d)=>Math.sin(turn*f*age)*Math.exp(-age/d);
        sample+=strength*attack*(.29*ring(232,.035)+.22*ring(611,.048)+.12*ring(1129,.026));
    }
    return [sample*.88,sample];
}
function render(seconds, sample, peak){
    const count=rate*seconds, samples=new Float32Array(count*2);
    let maximum=0;
    for(let n=0;n<count;n++){
        const pair=sample(n/rate);
        for(let c=0;c<2;c++){samples[2*n+c]=pair[c];maximum=Math.max(maximum,Math.abs(pair[c]))}
    }
    const wav=Buffer.alloc(44+samples.length*2);
    wav.write('RIFF');wav.writeUInt32LE(wav.length-8,4);wav.write('WAVEfmt ',8);
    wav.writeUInt32LE(16,16);wav.writeUInt16LE(1,20);wav.writeUInt16LE(2,22);
    wav.writeUInt32LE(rate,24);wav.writeUInt32LE(rate*4,28);
    wav.writeUInt16LE(4,32);wav.writeUInt16LE(16,34);wav.write('data',36);wav.writeUInt32LE(samples.length*2,40);
    for(const [n,v] of samples.entries())wav.writeInt16LE(Math.round(32767*v*peak/maximum),44+2*n);
    return wav;
}
await writeFile(new URL('platform-wind.wav',import.meta.url),render(10,makeWind(),.45));
await writeFile(new URL('later-glass-three.wav',import.meta.url),render(1.4,glass,.56));

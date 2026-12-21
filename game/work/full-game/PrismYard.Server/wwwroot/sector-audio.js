const preferences = 'arda.sector-audio.v1';
const weatherBands = {
    rain: [2100, .083], snow: [290, .056], ash: [790, .045],
    dust: [1100, .059], pollen: [490, .048], mist: [440, .045]
};
// Ground resonance in Hz, decay time, and fraction of granular noise in the sole strike.
const soles = {
    metal: [202, .21, .24], wood: [135, .13, .30], stone: [93, .10, .63],
    earth: [68, .16, .77], snow: [58, .20, .86]
};

function noiseGenerator(seed) {
    return () => {
        seed=(Math.imul(seed,1664525)+1013904223)>>>0;
        return seed/2147483648-1;
    };
}

function createNoise(context) {
    const length=Math.round(context.sampleRate*3.17);
    const buffer=context.createBuffer(2,length,context.sampleRate);
    const next=noiseGenerator(7627);
    for(let ch=0;ch<2;ch++){
        const data=buffer.getChannelData(ch);
        for(let i=0;i<length;i++)data[i]=next();
    }
    return buffer;
}

function soleBuffer(context, material) {
    const [frequency,duration,grit]=soles[material];
    const buffer=context.createBuffer(1,Math.ceil(context.sampleRate*duration),context.sampleRate);
    const data=buffer.getChannelData(0), noise=noiseGenerator(173);
    let low=0;
    for(let i=0;i<data.length;i++){
        const t=i/context.sampleRate, raw=noise();
        low+=.28*(raw-low);
        const heel=Math.sin(2*Math.PI*frequency*t)*Math.exp(-t*46);
        const body=material==='metal' ? .22*Math.sin(2*Math.PI*frequency*2.73*t)*Math.exp(-t*20) : 0;
        const crunch=(raw-low)*Math.exp(-t*48)+low*Math.exp(-Math.abs(t-.047)*38);
        data[i]=(heel*(1-grit)+body+grit*crunch)*Math.min(1,t*600,(duration-t)*160);
    }
    return buffer;
}

function groundMaterial(view,player,weather) {
    // The portable inspection deck sits above the district's original paving.
    const onDeck=player.y>.04 && view.scene.frontline?.walkSurfaces?.some(surface=>
        Math.abs(player.x-surface.x)<=surface.width/2 && Math.abs(player.z-surface.z)<=surface.depth/2);
    if(onDeck){
        if(weather==='snow')return 'snow';
        if(['vault','ribs'].includes(view.scene.atmosphere.skyline))return 'wood';
        return 'metal';
    }
    const name=view.floorAt?.(player.x,player.z) ?? '';
    if(/metal|grate|iron|steel|grill|rail|zinc/i.test(name))return 'metal';
    if(/timber|plank|board|ply|cedar|wood|oak/i.test(name))return 'wood';
    if(/snow|frost/i.test(name))return 'snow';
    if(/soil|earth|gravel|sand|grass|mulch|sedge/i.test(name))return weather==='snow' ? 'snow' : 'earth';
    return 'stone';
}

function spatialize(pan,level,position,player,yaw,gain,time) {
    const dx=position.x-player.x,dz=position.z-player.z,range=Math.hypot(dx,dz);
    pan.pan.setTargetAtTime((dx*Math.cos(yaw)-dz*Math.sin(yaw))/Math.max(1,range),time,.12);
    level.gain.setTargetAtTime(gain/(1+range*range/400),time,.16);
}

export class SectorAudio {
    constructor(game) {
        this.game=game;
        this.readMix();
        this.nodes=[];
        this.sources=[];
        this.strikes=new Set();
        const doc=globalThis.document;
        if(!doc)return;
        const connect=()=>{
            for(const [id,setting] of [['sector-bed','bed'],['sector-steps','steps']]){
                const input=doc.getElementById(id);
                if(!input)continue;
                input.checked=this[setting];
                input.addEventListener('click',event=>{if(input.checked)void game.activate(event);});
                input.addEventListener('change',()=>{
                    this[setting]=input.checked;
                    this.stop();
                    try { globalThis.localStorage.setItem(preferences,JSON.stringify({bed:this.bed,steps:this.steps})); }
                    catch { /* Keep the selection for this visit. */ }
                });
            }
        };
        if(doc.readyState==='loading')doc.addEventListener('DOMContentLoaded',connect,{once:true});
        else connect();
        doc.addEventListener('visibilitychange',()=>{if(doc.hidden)this.stop();});
        globalThis.addEventListener?.('pagehide',()=>this.stop());
    }

    readMix() {
        let saved;
        try { saved=JSON.parse(globalThis.localStorage?.getItem(preferences) ?? '{}'); }
        catch { /* A fresh visit uses the silent mix. */ }
        this.bed=saved?.bed===true;
        this.steps=saved?.steps===true;
    }

    restoreSettings(key) {
        if(key!==null && key!==preferences)return;
        this.stop();
        this.readMix();
        for(const [id,setting] of [['sector-bed','bed'],['sector-steps','steps']]){
            const input=globalThis.document?.getElementById(id);
            if(input)input.checked=this[setting];
        }
    }

    start(view,profile) {
        const ctx=this.game.context;
        if(this.bufferContext!==ctx){
            this.bufferContext=ctx;
            this.noise=null;
            this.soles=new Map();
        }
        const node=(value,parent)=>{
            this.nodes.push(value);
            if(parent)value.connect(parent);
            return value;
        };
        const source=(value,parent)=>{
            this.sources.push(node(value,parent));
            return value;
        };
        this.scene=view.scene;
        this.bus=node(ctx.createGain(),this.game.mix);
        this.bus.gain.value=.64;
        this.room=node(ctx.createGain(),this.bus);
        this.room.gain.value=0;
        const echo=node(ctx.createDelay(.15),this.room);
        echo.delayTime.value=.087;
        this.dry=node(ctx.createGain(),this.bus);
        this.dry.connect(echo);
        this.nextMix=-Infinity;
        this.duckUntil=-Infinity;
        this.travel=0;
        this.stride=0;
        if(!this.bed)return;

        const [cutoff,level]=weatherBands[profile.weather] ?? weatherBands.mist;
        this.weatherTone=node(ctx.createBiquadFilter(),this.dry);
        this.weatherTone.type='lowpass';
        this.weatherTone.Q.value=.55;
        this.weatherTone.frequency.value=cutoff;
        this.weatherLevel=node(ctx.createGain(),this.weatherTone);
        this.weatherLevel.gain.value=level;
        this.noise??=createNoise(ctx);
        const weather=source(ctx.createBufferSource(),this.weatherLevel);
        weather.buffer=this.noise;
        weather.loop=true;
        weather.start();

        this.motorPan=node(ctx.createStereoPanner(),this.dry);
        this.motorLevel=node(ctx.createGain(),this.motorPan);
        this.motorLevel.gain.value=0;
        const motorColor=node(ctx.createBiquadFilter(),this.motorLevel);
        motorColor.type='lowpass';
        motorColor.frequency.value=profile.machine==='forge' ? 250 : 370;
        this.motor=source(ctx.createOscillator(),motorColor);
        this.motor.type=profile.machine==='lens' ? 'triangle' : 'sawtooth';
        this.motor.frequency.value=profile.frequency*.71;
        this.motor.start();

        this.radioPan=node(ctx.createStereoPanner(),this.dry);
        this.radioLevel=node(ctx.createGain(),this.radioPan);
        this.radioLevel.gain.value=0;
        const receiver=node(ctx.createBiquadFilter(),this.radioLevel);
        receiver.type='bandpass';
        receiver.frequency.value=1140+profile.frequency*2;
        receiver.Q.value=2.6;
        const staticNoise=source(ctx.createBufferSource(),receiver);
        staticNoise.buffer=this.noise;
        staticNoise.loop=true;
        staticNoise.playbackRate.value=.83;
        staticNoise.start(0,.61);
    }

    update(view,player,yaw,active) {
        const ctx=this.game.context, profile=view?.scene?.atmosphere;
        if((!this.bed&&!this.steps) || !Number.isFinite(profile?.frequency) || !player ||
           globalThis.document?.hidden || this.game.muted || this.game.volume<=0 || ctx?.state!=='running'){
            if(this.scene)this.stop();
            return;
        }
        if(this.scene!==view.scene){
            this.stop();
            this.start(view,profile);
        }
        const now=ctx.currentTime;
        if(now>=this.nextMix){
            this.nextMix=now+.10;
            const inside=view.sheltered===true;
            const mix=now<this.duckUntil || this.game.voices.size>0 ? .24 : active ? .52 : .64;
            this.bus.gain.setTargetAtTime(mix,now,.075);
            this.room.gain.setTargetAtTime(inside ? .18 : 0,now,.14);
            if(this.bed){
                const [cutoff,level]=weatherBands[profile.weather] ?? weatherBands.mist;
                const gust=.81+.19*Math.sin(now*.61+profile.frequency)*Math.cos(now*.31);
                this.weatherTone.frequency.setTargetAtTime(cutoff*(inside ? .33 : gust),now,.35);
                this.weatherLevel.gain.setTargetAtTime(level*gust*(inside ? .33 : 1),now,.25);
                const stations=view.scene.frontline?.cover ?? [];
                const cycle=.5+.5*Math.sin(now*.82+profile.frequency*.1);
                this.motor.frequency.setTargetAtTime(profile.frequency*(.66+.11*cycle),now,.24);
                spatialize(this.motorPan,this.motorLevel,stations[1]??{x:14,z:18},player,yaw,.032+.012*cycle,now);
                const squelch=Math.max(0,Math.sin(now*.97+profile.frequency)*Math.cos(now*2.19)-.52);
                spatialize(this.radioPan,this.radioLevel,stations[0]??{x:-17,z:14},player,yaw,.14*squelch,now);
            }
        }
        if(!this.steps)return;
        const old=this.previous;
        const grounded=player.grounded ?? (Math.abs((player.y??0)-(view.floorAt?.heightAt?.(player.x,player.z)??0))<.085);
        this.previous={x:player.x,z:player.z,time:now,grounded,id:player.id,spawn:player.spawnSequence};
        if(!grounded || !old?.grounded || now-old.time>.4 || old.id!==player.id || old.spawn!==player.spawnSequence){
            this.travel=0;
            return;
        }
        const distance=Math.hypot(player.x-old.x,player.z-old.z);
        if(distance>Math.max(.65,(now-old.time)*13+.18)){this.travel=0;return;}
        this.travel+=distance;
        const stride=player.sprinting ? 1.72 : player.crouching ? 1.12 : 1.46;
        if(this.travel>=stride){
            this.travel%=stride;
            this.strike(groundMaterial(view,player,profile.weather),player.crouching===true);
        }
    }

    duck(duration) {
        if(!this.scene)return;
        const now=this.game.context.currentTime;
        this.duckUntil=Math.max(this.duckUntil,now+duration);
        this.bus.gain.cancelScheduledValues(now);
        this.bus.gain.setTargetAtTime(.24,now,.012);
    }

    strike(material,quiet) {
        const ctx=this.game.context;
        if(!this.soles.has(material))this.soles.set(material,soleBuffer(ctx,material));
        const foot=ctx.createBufferSource(), level=ctx.createGain(), pan=ctx.createStereoPanner();
        foot.buffer=this.soles.get(material);
        foot.playbackRate.value=[1,.94,1.06,.97][this.stride%4];
        pan.pan.value=(this.stride++%2 ? 1 : -1)*.19;
        level.gain.value=quiet ? .09 : .19;
        foot.connect(level).connect(pan).connect(this.dry);
        this.strikes.add(foot);
        foot.onended=()=>{this.strikes.delete(foot);foot.disconnect();level.disconnect();pan.disconnect();};
        foot.start();
    }

    stop() {
        for(const source of this.sources)source.stop();
        for(const foot of this.strikes)foot.stop();
        this.strikes.clear();
        for(const node of this.nodes)node.disconnect();
        this.sources.length=0;
        this.nodes.length=0;
        this.previous=null;
        this.scene=null;
    }
}

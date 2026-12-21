"""Exercise two native Chrome WebSockets in temporary, isolated contexts during an 8v8 volley."""
from base64 import b64encode, b64decode
from hashlib import sha256
import subprocess
import re

from playwright.async_api import async_playwright
import crossing_wss as w


CLIENT = """revision => {
  const url = 'wss://' + location.host + '/ws/REJOIN?size=1&world=yerevan&gameMode=casual';
  let previous, sock, round;
  const upgrades=[], welcomes=[];
  window.rejoin = () => new Promise((resolve,reject)=>{
    const start=performance.now();
    const timer=setTimeout(()=>reject(Error('waiting for welcome')),8000);
    const path=previous ? url+'&preferredTeam='+previous.team : url;
    sock=new WebSocket(path,previous ? ['py-return.v1.'+previous.returnProof] : []);
    window.phase='connecting';
    sock.onopen=()=>upgrades.push(performance.now()-start);
    sock.onclose=e=>{window.phase='closed';reject(Error('early close '+e.code))};
    sock.onmessage=e=>{
      const state=JSON.parse(e.data);
      if (state.mapRevision!==revision) return reject(Error('map changed'));
      if(state.type==='welcome'){
        clearTimeout(timer);
        if(state.room!=='REJOIN'||state.returned!==Boolean(previous)||!state.returnProof||
            (previous && (state.id!==previous.id||state.team!==previous.team||
              state.returnProof===previous.returnProof))) return reject(Error('wrong seat or proof'));
        previous=state;
        welcomes.push(performance.now()-start);
        resolve(state.team);
      }else if(state.type==='state'&&state.phase==='playing'){
        round??=state.roundId;
        if(state.roundId!==round||state.players.some(p=>p.isBot)) window.failed=true;
        window.phase=state.heldCount===1&&state.activeCount===1?'held':
          state.heldCount===0&&state.activeCount===2?'paired':'other';
      }
    };
  });
  window.queue = () => new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(Error('waiting for queue')),8000);
    const match=new WebSocket('wss://'+location.host+'/ws/queue/join?world=yerevan&size=1&gameMode=casual');
    match.onclose=()=>reject(Error('queue closed'));
    match.onmessage=e=>{
      const s=JSON.parse(e.data);
      if(s.mapRevision!==revision)return reject(Error('unexpected queue map'));
      if(s.type==='welcome'){
        window.queueRoom=s.room;
        window.queueTeam=s.team;
      }else if(s.type==='state'&&s.phase==='playing'&&s.activeCount===2){
        clearTimeout(timer);
        match.close(1000,'leave');
        resolve([window.queueRoom,window.queueTeam]);
      }
    };
  });
  window.drop = () => new Promise(resolve=>{
    sock.addEventListener('close',()=>resolve(true),{once:true});
    sock.close(1000);
  });
  window.report = () => ({failed:!!window.failed,upgrades,welcomes});
}"""


async def probe(url,users,revision,cert):
    # Limit trust to the public key of this fixture's temporary certificate.
    tool=w.shutil.which('openssl')
    if not tool:
        tool=w.Path(w.shutil.which('git')).resolve().parents[1]/'usr/bin/openssl.exe'
    pem=subprocess.check_output([str(tool),'x509','-in',str(cert),'-noout','-pubkey'])
    pin=b64encode(sha256(b64decode(b''.join(pem.splitlines()[1:-1]))).digest()).decode()
    async with async_playwright() as pw:
        async with await pw.chromium.launch(channel='chrome',args=[
                '--ignore-certificate-errors-spki-list='+pin,'--disable-background-timer-throttling']) as browser:
            pages=[]
            for user in users:
                ctx=await browser.new_context()
                page=await ctx.new_page()
                def diagnostic(message):
                    if message.type=='error' and 'WebSocket' in message.text:
                        print('Chrome WSS error',re.findall(r'\b[45]\d\d\b|ERR_[A-Z_]+',message.text),flush=True)
                page.on('console',diagnostic)
                await page.goto(url+'/health')
                protocol=await page.evaluate('performance.getEntriesByType("navigation")[0].nextHopProtocol')
                print('Chrome protocol',protocol,flush=True)
                assert protocol=='h2' and page.url==url+'/health'
                assert await page.evaluate('''async fields=>{
                    const post=(path,obj)=>fetch('/api/'+path,{method:'POST',
                      headers:{'Content-Type':'application/json'},body:JSON.stringify(obj)});
                    if(!(await post('profile',{})).ok||!(await post('identity/login',fields)).ok)return false;
                    const me=await (await fetch('/api/identity/me')).json();
                    return me.verified&&me.authenticated;
                }''',user.fields)
                await page.evaluate(CLIENT,revision)
                pages.append(page)
            teams=[await page.evaluate('rejoin()') for page in pages]
            assert set(teams)=={'cyan','amber'}
            async def paired():
                for page in pages:
                    await page.wait_for_function("phase==='paired'",polling=10,timeout=4000)
            await paired()
            for n in range(64):
                i=n%2
                if n%8==0:
                    print('Chrome WSS return',n+1,flush=True)
                await pages[i].evaluate('drop()')
                await pages[1-i].wait_for_function("phase==='held'",polling=10,timeout=4000)
                assert await pages[i].evaluate('rejoin()')==teams[i]
                await paired()
                await pages[i].wait_for_timeout(40)
            records=[await page.evaluate('report()') for page in pages]
            assert all(not r['failed'] and len(r['upgrades'])==len(r['welcomes'])==33 for r in records)
            import asyncio
            await asyncio.gather(*(page.evaluate('drop()') for page in pages))
            seats=await asyncio.gather(*(page.evaluate('queue()') for page in pages))
            assert seats[0][0]==seats[1][0] and {s[1] for s in seats}==set(teams)
            def timing(key):
                times=sorted(v for r in records for v in r[key])
                return dict(count=len(times),medianMs=round(times[32],2),maxMs=round(max(times),2))
            return dict(chrome=browser.version,https=protocol,queuedPair=True,returns=64,world='yerevan',teams=teams,roundStable=True,
                        proofRotation=True,upgrade=timing('upgrades'),welcome=timing('welcomes'))

"""Record public ranked score and rating changes, retaining no profile or match IDs."""
from roundtrip_series import READ,save,join,digest,focus

STATE="""async()=>{
    const s=audit.state, p=audit.me;
    const [pass,ranked]=await Promise.all(['/api/pass','/api/ranked/me'].map(async url=>{
        const response=await fetch(url,{cache:'no-store'});
        if(!response.ok)throw Error(url+' '+response.status);
        return response.json();
    }));
    const result=ranked.lastResult;
    return {
        phase:s.phase,round:s.series.round,history:s.series.history.length,wins:s.series.wins,
        team:p.team,passXP:pass.xp,rating:ranked.rating,mode:s.roomConfig.mode,
        size:s.roomConfig.teamSize,active:s.activeCount,bots:s.players.filter(a=>a.isBot).length,
        scores:s.scores,matchCompleted:s.matchCompleted,matchWinner:s.matchWinner,
        ranked:s.ranked?.status??null,winner:s.series.winner,
        last:result?{outcome:result.outcome,delta:result.delta,after:result.after,before:result.before,
            current:s.matchId===result.matchId}:null,
        current:s.matchId===s.ranked?.matchId,
        ms:audit.edges.at(-1).now-(audit.edges.at(-2)?.now??0),
        sequence:audit.edges.map(x=>x.phase)
    }
}"""

def capture(tabs,here,data,name):
    views=[]
    for p in tabs[:2]:
        row=p.evaluate(READ)
        row['rating']=p.locator('#ranked-match').inner_text()
        row['geometry']=p.evaluate("""()=>{
          const box=id=>{const {left,top,right,bottom}=document.querySelector(id).getBoundingClientRect();
             return [left,top,right,bottom].map(Math.round)};
          return {card:box('#phase-card'),play:box('#restart'),score:box('.scoreboard'),arena:box('#arena-view')}
        }""")
        views.append(row)
    profiles=[p.evaluate(STATE) for p in tabs]
    page=tabs[0]
    image=here/(name+'.jpg')
    page.screenshot(path=image,type='jpeg',quality=87)
    data['steps'][name]=dict(seats=profiles,hud=[row['hud'] for row in views],rating=[row['rating'] for row in views],
        geometry=views[0]['geometry'],photo=digest(image))
    print(name,profiles[0]['phase'],profiles[0]['round'],profiles[0]['matchCompleted'],views[0]['hud']['restart-label'],
        profiles[0]['passXP'],views[0]['rating'],flush=True)
    save(here/'live.json',data)

def finish(tabs,here):
    result=dict(steps={})
    host,peer=tabs[:2]
    for i in (1,2,3):
        for p in tabs:
            p.wait_for_function('n=>audit.state.phase==="finished"&&audit.state.series.round===n',arg=i,timeout=101000)
        if i==3:
            host.wait_for_timeout(580)
        capture(tabs,here,result,f'round{i}')
        host.locator('#restart').press('Enter')
        for p in tabs:
            p.wait_for_function('audit.state.phase==="playing"',timeout=6500)
        host.wait_for_timeout(420)
        capture(tabs,here,result,f'new{i}')
    records=[p.evaluate("audit.edges.filter(e=>e.phase!=='waiting').map(e=>[e.id,e.match,e.phase])") for p in tabs]
    result['allSameIds']=all(row==records[0] for row in records)
    result['rounds']=len({x[0] for x in records[0]})
    result['matches']=len({x[1] for x in records[0]})
    for p in tabs[:2]:
        p.locator('#leave').click()
        p.locator('#join').wait_for(state='visible')
    join(tabs[:2],'casual','DEMO-NEXT')
    focus(peer)
    peer.keyboard.press('2')
    host.wait_for_timeout(720)
    capture(tabs[:2],here,result,'casual')
    result['casualSlots']=[p.evaluate('audit.me.activeSlot') for p in tabs[:2]]
    return result

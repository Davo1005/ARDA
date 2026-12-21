"""Check automatic holds, empty magazines and delayed real weapon changes in Chrome."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from secrets import token_hex
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from keyslot_switch import DELAY, STATUS, prepare, wait
from lastseat_browser import DEFAULT, SETTINGS
from roundtrip_series import digest, focus, join, setup
from verify_web_package import environment, local_game, require


def exercise(browser,url,out,record,reference,side,slot,capacity):
    errors=[]
    tabs=setup(browser,url,errors,prepare)
    join(tabs,'casual','RF-'+token_hex(4))
    a,b=tabs[side],tabs[1-side]
    focus(a)
    label=a.evaluate('track.raw.team')
    states={}
    photos={}
    swaps=[]

    def sample(name,photo=True):
        s=a.evaluate(STATUS)
        other=b.evaluate("""()=>{
          const p=audit.state.players.find(p=>p.id!==audit.id),m=p.longAmmo;
          return [p.activeSlot,p.equipSequence,p.spawnSequence,m.loaded,m.reserve,p.pulseSequence,
                  m.reloadStartedSequence,m.reloadCompletedSequence,m.reloading];
        }""")
        assert other==[s['slot'],s['equip'],s['spawn'],*s['ammo'],s['started'],s['completed'],s['reloading']],(name,s,other)
        states[name]=s
        if photo:
            f=out/(label+'-'+name+'.png')
            a.screenshot(path=f,mask=[a.locator('#room-display')],mask_color='#303e49')
            photos[f.name]=digest(f)
        print(label,name,s['slot'],s['equip'],s['ammo'],s['hint'],flush=True)
        return s

    def choose():
        a.locator('#loadout-toggle').click()
        a.locator(f'#loadout-options [data-slot="{slot}"]').click()
        wait(a,f'track.raw.activeSlot==={slot}&&track.raw.weaponReady')
        focus(a)
        assert a.evaluate('track.raw.longAmmo.automatic')

    def drain():
        wait(a,'track.raw.longAmmo.loaded===0',11500)
        wait(b,'audit.state.players.find(p=>p.id!==audit.id).longAmmo.loaded===0')
        a.wait_for_timeout(390)
        assert a.evaluate('!track.raw.longAmmo.reloading&&!track.raw.longAmmo.emptySequence')

    def switch(name,back=False,stale=False):
        # The inbound gate observes the first pistol state. It keeps the
        # real payloads in order and never delays the other player's feed.
        start=a.evaluate('track.sent.length')
        origin=a.evaluate('[track.raw.activeSlot,track.raw.equipSequence]')
        a.evaluate('ms=>{Object.assign(track,{at:0,ms:0,expect:true,delay:ms})}',DELAY)
        a.keyboard.press('6')
        wait(a,'track.at&&track.raw.activeSlot===23')
        if back:
            a.keyboard.press('1')
            wait(a,'track.raw.activeSlot===19')
        if stale:
            # The shooter still sees the old empty magazine. A fresh Fire
            # and R must not reload either the new weapon or a return to it.
            a.keyboard.up('Space')
            a.keyboard.down('Space')
            a.keyboard.press('r')
        wait(a,'track.ms>0')
        a.wait_for_timeout(340)
        row=a.evaluate('''i=>({ms:Math.round(track.ms),packets:track.count,commands:track.sent.slice(i)})''',start)
        assert row['ms']>=DELAY-1 and row['packets']>0
        if stale:
            assert [c['type'] for c in row['commands']]==['pulse','reload']
            assert all(c['delayed'] and [c['seenSlot'],c['seenEquip']]==origin and c['equip']!=origin[1]
                       for c in row['commands'])
        else:
            assert not row['commands']
        swaps.append(dict(name=name,**row))
        a.keyboard.up('Space')
        return sample(name)

    for p in tabs:
        assert p.evaluate('audit.state.mapRevision')==record['worlds']['depot']
        assert p.evaluate('audit.state.players.length===2&&audit.state.players.every(p=>!p.isBot)')
    assert a.evaluate('track.raw.activeSlot===19&&track.raw.longAmmo.automatic')
    a.keyboard.down('Space')
    wait(a,'track.raw.pulseSequence===3')
    a.keyboard.press('1')  # M4A4 is already selected
    if reference:
        a.wait_for_timeout(930)
    else:
        drain()
    held=sample('reselected')
    assert held['equip']==0 and held['ammo']==([9,24,3] if reference else [0,24,12])
    if reference:
        a.keyboard.up('Space')
        a.keyboard.down('Space')
        drain()
    empty=sample('empty',False)
    assert empty['ammo']==[0,24,12] and empty['hint']=='Empty · R to reload'
    returned=switch('returned',back=True,stale=True)
    assert returned['equip']==2 and returned['ammo']==[0,24,12] and not returned['started']

    # A fresh press on empty intentionally starts a reload. Keeping that
    # press down through completion must not fire the next magazine.
    a.keyboard.down('Space')
    wait(a,'track.raw.longAmmo.reloading')
    wait(a,'track.raw.longAmmo.reloadCompletedSequence===1')
    a.wait_for_timeout(485)
    loaded=sample('loaded',False)
    assert loaded['ammo']==[12,12,12]
    a.keyboard.up('Space')
    a.keyboard.down('Space')
    wait(a,'track.raw.pulseSequence===13')
    pistol=switch('held-swap')
    assert pistol['equip']==3 and pistol['ammo']==[8,16,13] and not pistol['started']
    a.keyboard.press('Space')
    wait(a,'track.raw.pulseSequence===14&&track.raw.weaponReady')

    # Exercise the MP7 on Cyan and the MAC-10 on Amber. The target pistol
    # is missing a round, so a wrong reload would be visible to both sides.
    choose()
    a.keyboard.down('Space')
    drain()
    last=sample('last')
    assert last['hint']=='Empty · R to reload' and last['ammo']==[0,capacity*2,14+capacity]
    pistol=switch('empty-swap',stale=True)
    assert pistol['equip']==5 and pistol['ammo']==[7,16,14+capacity] and not pistol['started']
    choose()
    assert a.evaluate('track.raw.longAmmo.loaded===0&&!track.raw.longAmmo.reloading')
    a.keyboard.press('r')
    wait(a,'track.raw.longAmmo.reloadCompletedSequence===1')
    a.keyboard.press('Space')
    wait(a,f'track.raw.pulseSequence==={15+capacity}&&track.raw.weaponReady')
    a.wait_for_timeout(210)
    final=sample('fresh')
    assert final['equip']==6 and final['ammo']==[capacity-1,capacity,15+capacity]
    cues=a.evaluate('track.cues')
    assert cues==b.evaluate('track.cues')
    shots=sum(c[0]=='pulse' for c in cues)
    reloads=sum(c[0]=='long-reload-complete' for c in cues)
    assert shots==15+capacity and reloads==2 and sum(c[0]=='long-empty' for c in cues)==1
    assert a.evaluate(SETTINGS)==b.evaluate(SETTINGS)==DEFAULT and not errors
    for p in tabs:
        p.context.close()
    return dict(label=label,slot=slot,capacity=capacity,heldShots=held['ammo'][2],sameCues=True,
                staleActions=0,shots=shots,reloads=reloads,swaps=swaps,states=states,images=photos,cues=cues)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    game,out=args.game.resolve(),args.out.resolve()
    require(__debug__ and not out.is_relative_to(game),'Use assertions and a separate output folder')
    record=json.loads(args.receipt.read_bytes())
    assert digest(game/'SHA256SUMS')==record['inventorySha256']
    assert digest(game/'PrismYard.Server.dll')==record['serverSha256']
    for line in (game/'SHA256SUMS').read_text('utf8').splitlines():
        expected,name=line.split('  ',1)
        assert (game/name).resolve().is_relative_to(game) and digest(game/name)==expected
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp,sync_playwright() as pw:
        work=Path(tmp)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(
                channel='chrome',args=['--mute-audio','--disable-background-networking']) as browser:
            rows=[exercise(browser,f'http://127.0.0.1:{server.port}',out,record,args.reference,*case)
                  for case in [(0,28,18),(1,34,17)]]
            assert len({row['label'] for row in rows})==2
            data=dict(commit=record['commit'],archiveSha256=record['sha256'],chrome=browser.version,
                      rows=rows,reference=args.reference,world='depot',sound=DEFAULT)
    for row in rows:
        assert all(digest(out/name)==stamp for name,stamp in row['images'].items())
    raw=json.dumps(data,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost|RF-[0-9a-f]{8}',raw,re.I)
    (out/'summary.json').write_text(raw,encoding='utf8')
    print('Verified',len(rows),'two-player matches and',sum(len(row['images']) for row in rows),'masked frames')


if __name__=='__main__':
    main()

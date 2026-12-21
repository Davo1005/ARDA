"""Measure adjacent route stops and operate the crossing by keyboard."""
import argparse
from pathlib import Path
from bridgeview_keys import Tour, READ, SCRATCH, STAGES, SIZES, SECTORS, MODES, slug, write


def adjacent(browser,url,folder,world):
    t=Tour(browser,url,world,folder,'canvas',False)
    p=t.page
    out={}
    for label,button in (('approach','frontline'),('cross','frontline'),('relay','cover'),
                         ('back','district'),('outpost','frontline')):
        t.tap('inspect-'+button)
        for w in SIZES if label not in ('cross','back') else (1120,):
            if w!=p.viewport_size['width']:
                p.set_viewport_size(dict(width=w,height=SIZES[w]))
            key=label+'-'+str(w)
            out[key]=p.evaluate(READ)
            if label not in ('cross','back'):
                t.tap('journal-toggle')
                out[key+'-journal']=p.evaluate(READ)
                t.tap('journal-toggle')
        if p.viewport_size['width']!=1120:
            p.set_viewport_size(dict(width=1120,height=SIZES[1120]))
    t.tap('inspect-frontline')
    t.finish()
    write(folder/(slug(SECTORS[world]['name'])+'.json'),out)
    print(world,[(k,r['overflow'][1],r['missed']) for k,r in out.items() if not r['hint'] or r['missed']],flush=True)



def controls(browser,url,folder,mode):
    from place_postcard_check import download
    from seedrise_jar import FILTERS
    t=Tour(browser,url,'harbor',folder,mode,False)
    p=t.page
    p.evaluate("""async()=>{
        const {ArenaView}=await import('/arena.js'),draw=ArenaView.prototype.render;
        ArenaView.prototype.render=function(player,...args){
          if(this.canvas.id==='inspect-view'&&player.sprinting)window.sawSprint=true;
          return draw.call(this,player,...args);
        };
    }""")
    t.tap('inspect-frontline')
    t.tap('inspect-frontline')
    p.set_viewport_size(dict(width=800,height=500))
    p.locator('#inspect-view').focus()
    data={}
    def info(label):
        row=data[label]=p.evaluate(READ)
        row['postcardStatus']=p.locator('#postcard-status').inner_text()
        row['statusVisible']=p.locator('#postcard-status').evaluate("""e=>{
          const range=document.createRange(); range.selectNodeContents(e);
          const lines=[...range.getClientRects()];
          return lines.length>0 && lines.every(b=>b.x>=0&&b.right<=innerWidth&&b.y>=0&&b.bottom<=innerHeight&&
            e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)));
        }""")
        return row
    initial=info('initial')['pose']
    p.keyboard.press('z')
    assert info('zoom')['pose']['zoom']
    # Fail one encode, then use native encoding for the retry.
    p.evaluate("""()=>{
        const original=HTMLCanvasElement.prototype.toBlob;
        HTMLCanvasElement.prototype.toBlob=function(cb){
            HTMLCanvasElement.prototype.toBlob=original;
            cb(null);
        };
    }""")
    p.keyboard.press('p')
    p.wait_for_function("""()=>document.querySelector('#postcard-status').innerText.includes('Could not save')""")
    info('failed')
    t.tap('journal-toggle')
    info('failedOpen')
    t.tap('journal-toggle')
    p.locator('#inspect-view').focus()
    data['postcard']=download(p,'harbor','Raised crossing',folder/(mode+'.png'),trigger=lambda:p.keyboard.press('p'))
    info('saved')
    t.tap('journal-toggle')
    for option in FILTERS:
        p.locator('#journal-filter').select_option(option)
        info('filter-'+option)
    p.keyboard.press('Escape')
    p.locator('#field-journal').wait_for(state='hidden')
    info('closed')
    p.locator('#inspect-view').focus()
    p.keyboard.press('f')
    info('expanded')
    p.keyboard.press('Escape')
    info('restored')
    p.locator('#inspect-view').focus()
    p.keyboard.press('z')
    p.keyboard.down('c')
    p.wait_for_function('visit.crouch')
    p.keyboard.up('c')
    p.wait_for_function('!visit.crouch')
    p.keyboard.press('j')
    p.wait_for_function('visit.y>0')
    peak=p.evaluate('visit.y')
    p.wait_for_function('visit.y===0')
    p.keyboard.down('Shift')
    p.keyboard.down('w')
    p.wait_for_function('q=>window.sawSprint && Math.hypot(visit.x-q.x,visit.z-q.z)>.4',arg=initial)
    p.keyboard.up('w')
    p.keyboard.up('Shift')
    stepped=p.evaluate('visit')
    p.keyboard.down('ArrowRight')
    p.wait_for_function('q=>Math.cos(q.yaw-visit.yaw)<.99',arg=stepped)
    p.keyboard.up('ArrowRight')
    turned=p.evaluate('visit')
    p.keyboard.press('n')
    p.wait_for_function('visit.yaw===0')
    data['motion']=dict(crouch=True,air=peak,sprint=True,stepped=stepped,turned=turned,north=p.evaluate('visit'))
    p.keyboard.press('Escape')
    p.locator('#inspect-panel').wait_for(state='hidden')
    assert not t.errors and p.evaluate('document.activeElement.id')=='inspect-lobby'
    p.close()
    write(folder/(mode+'-keys.json'),data)
    print(mode,'motion',data['motion'],'filters',[(k,x['overflow'],x['missed'],x['hint']) for k,x in data.items() if 'overflow' in x],flush=True)


def run(args):
    from playwright.sync_api import sync_playwright
    url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7306')
    folder=args.folder/args.side/'adjacent'
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        if not args.keys_only:
            for world in args.sectors or SECTORS:
                adjacent(browser,url,folder,world)
        if not args.routes_only:
            for mode in MODES:
                controls(browser,url,folder,mode)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--sectors',choices=SECTORS,nargs='+')
    parser.add_argument('--routes-only',action='store_true')
    parser.add_argument('--keys-only',action='store_true')
    run(parser.parse_args())

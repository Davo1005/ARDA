"""Save, pin, reopen and export both first-stop views at compact touch size."""
import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright
from place_postcard_check import download_journal_copy
from towline_touch import Story, STAGES, SECTORS, slug, manifest, write, digest

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/moorleaf/pin'
SCRATCH=Path('.local-check/moorleaf-pin')
PROBE="""()=>{
    const by=id=>document.getElementById(id), j=by('field-journal'), panel=by('inspect-panel');
    const rect=b=>b.getBoundingClientRect(), box=rect(j), x0=box.left+j.clientLeft,y0=box.top+j.clientTop;
    function check(b){
        if(!b || !b.offsetWidth) return null;
        const r=rect(b),x=r.x+r.width/2,y=r.y+r.height/2;
        const l=Math.max(0,x0),t=Math.max(0,y0),right=Math.min(innerWidth,x0+j.clientWidth),
          bottom=Math.min(innerHeight,y0+j.clientHeight);
        const edge=Math.min(r.left-l,r.top-t,right-r.right,bottom-r.bottom);
        const hit=(x,y)=>b.contains(document.elementFromPoint(x,y));
        const samples=[r.left+3,x,r.right-3].flatMap(a=>[r.top+3,y,r.bottom-3].map(d=>hit(a,d)));
        return {xy:[x,y],size:[r.width,r.height],hit:hit(x,y),visible:samples.filter(Boolean).length,
          edge:Math.round(edge*100)/100,fit:b.scrollWidth<=b.clientWidth&&b.scrollHeight<=b.clientHeight,
          disabled:b.disabled};
    }
    const art=b=>Array.from(b.querySelectorAll('svg path'),p=>p.getAttribute('d'));
    const pin=by('journal-pin'), pins=by('journal-pins');
    const mark=pin.querySelector('svg'),label=by('journal-postcard-label');
    const range=document.createRange();
    range.selectNodeContents(label);
    const lines=[...range.getClientRects()];
    const readable=lines.length>0 && lines.every(r=>r.top>=y0-.5 && r.bottom<=y0+j.clientHeight+.5 &&
        r.left>=x0-.5 && r.right<=x0+j.clientWidth+.5 &&
        label.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)));
    const motif=mark?.dataset.motif, layers=mark?[...mark.querySelectorAll('path')].map(p=>{
        const r=p.getBBox();
        return {length:p.getTotalLength(),box:[r.x,r.y,r.x+r.width,r.y+r.height],
            color:getComputedStyle(p).stroke};
    }):[];
    return {label:label.innerText,readable,button:pin.innerText,art:art(pin),motif,layers,
      pinned:[...pins.querySelectorAll('li')].map(item=>({label:item.querySelector('span').innerText,art:art(item)})),
      scroll:[panel.scrollTop,j.scrollTop],width:j.clientWidth,height:j.clientHeight,
      overflow:[panel.scrollWidth-panel.clientWidth,panel.scrollHeight-panel.clientHeight,j.scrollWidth-j.clientWidth],
      pin:check(by('journal-pin')),recent:check(by('journal-postcard-open')),atlas:check(by('journal-atlas-open')),
      filter:check(by('journal-filter')),filterName:by('journal-filter').value,count:by('journal-pins').childElementCount,
      status:by('journal-pin-status').textContent,statusBox:check(by('journal-pin-status'))};
}"""


class Journal(Story):
    def settle(self):
        self.page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))')

    def probe(self):
        self.settle()
        return self.page.evaluate(PROBE)

    def photo(self,name):
        path=self.folder/name
        self.page.screenshot(path=path,quality=89)
        self.photos[name]=digest(path)

    def choose(self,filter_name):
        p=self.page
        p.locator('#journal-filter').select_option(filter_name)
        expect(p.locator('#journal-filter')).to_have_value(filter_name)
        if filter_name=='postcard':
            p.locator('#journal-latest').wait_for()
            if p.locator('#journal-postcard-thumb').is_visible():
                p.locator('#journal-postcard-thumb').evaluate('img=>img.decode()')
        else:
            p.locator('#journal-latest').wait_for(state='hidden')

    def show_card(self,caption):
        self.tap('journal-toggle')
        self.choose('postcard')
        expect(self.page.locator('#journal-postcard-label')).to_have_text(self.name+' · '+caption)
        return self.probe()

    def pin(self,initial):
        button=self.page.locator('#journal-pin')
        expect(button).to_be_enabled()
        if initial['pin']['edge']<-.5 or not initial['pin']['hit']:
            button.scroll_into_view_if_needed()
        ready=self.probe()
        assert ready['pin']['hit'],(self.name,ready)
        # A coordinate tap prevents Playwright from scrolling the pin into reach.
        self.page.touchscreen.tap(*ready['pin']['xy'])
        expect(self.page.locator('#journal-pin-status')).to_have_text('Postcard pinned.')
        expect(button).to_be_disabled()
        expect(button).to_contain_text('Pinned')
        done=self.probe()
        assert done['count']==initial['count']+1
        return dict(initial=initial,ready=ready,done=done)

    def export(self,card,source='#journal-pins li:first-child button:first-child',photo=None,xy=None):
        p=self.page
        button=p.locator(source)
        if xy is None:
            button.tap()
        else:
            p.touchscreen.tap(*xy)
        expect(p.locator('#postcard-preview-label')).to_have_text(SECTORS[card['world']]['name']+' · '+card['caption'])
        p.locator('#postcard-preview-image').evaluate('img=>img.decode()')
        if photo:
            self.photo(photo)
        download_journal_copy(p,card,lambda b:b.tap())
        self.tap('postcard-preview-close')
        p.locator('#postcard-preview').wait_for(state='hidden')
        expect(button).to_be_focused()

    def remove(self):
        p=self.page
        count=p.locator('#journal-pins li').count()
        p.locator('#journal-pins li:first-child button:last-child').tap()
        expect(p.locator('#journal-pins')).to_have_js_property('childElementCount',count-1)
        expect(p.locator('#journal-pin-status')).to_have_text('Postcard removed.')
        expect(p.locator('#journal-pin')).to_be_enabled()


def same_view(a,b):
    assert a['frame']==b['frame'] and a['choices']==b['choices']
    x,y=a['pose'],b['pose']
    assert dict(x,yaw=y['yaw'])==y and abs(x['yaw']-y['yaw'])<1e-10


def story(browser,url,world,folder):
    t=Journal(browser,url,world,folder)
    base=slug(t.name)
    origin=t.sample('entry')
    t.tap('inspect-story')
    pins=[]
    for i in range(2):
        if i:
            t.tap('inspect-magnify')
        row=t.sample('story')
        caption=row['clue'].split(' · ')[0]
        card=t.save(base+f'-{i}.png',caption)
        assert card['frame']==row['frame']
        snap=t.show_card(caption)
        if not i:
            t.photo(base+'.jpg')
        result=t.pin(snap)
        t.tap('journal-toggle')
        same_view(row,t.sample('restored'))
        t.show_card(caption)
        t.export(card)
        t.remove()
        t.choose('all')
        t.tap('journal-toggle')
        same_view(row,t.sample('removed'))
        pins.append(result)
    t.tap('inspect-frontline')
    assert t.sample('return')['pose']==origin['pose']
    package=dict(t.finish(),pins=pins)
    write(folder/(base+'.json'),package)
    print(t.name,[(r['initial']['pin']['edge'],r['initial']['scroll'],r['ready']['scroll']) for r in pins],flush=True)


def args_for(description):
    parser=argparse.ArgumentParser(description=description)
    parser.add_argument('side',choices=STAGES)
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--sectors',choices=SECTORS,nargs='+')
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    args.url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7304')
    return args


if __name__=='__main__':
    args=args_for(__doc__)
    folder=args.folder/args.side
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in args.sectors or ['harbor',*(k for k in SECTORS if k!='harbor')]:
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            story(browser,args.url,key,folder)

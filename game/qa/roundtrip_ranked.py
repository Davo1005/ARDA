"""Local Ranked 5v5 draw. Requires Python path including game/qa and Playwright."""
from pathlib import Path
from argparse import ArgumentParser
from playwright.sync_api import sync_playwright
from frontline_load_check import register,local_build
from roundtrip_series import setup,TAP,save
import os,tempfile
from contextlib import contextmanager

HERE=Path('.local-check/roundtrip-final/ranked').resolve()

@contextmanager
def sandbox():
    HERE.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=HERE) as private:
        old=tempfile.tempdir
        keys=('Ranked__StorePath','Moderation__StorePath')
        previous={k:os.environ.get(k) for k in keys}
        try:
            os.environ.update(Ranked__StorePath=str(Path(private)/'ranked.sqlite3'),
                              Moderation__StorePath=str(Path(private)/'moderation.sqlite3'))
            tempfile.tempdir=private
            yield
        finally:
            tempfile.tempdir=old
            for key,value in previous.items():
                if value is None:
                    os.environ.pop(key,None)
                else:
                    os.environ[key]=value

def run(package):
    errors=[]
    with sandbox():
        with local_build(package) as origin,sync_playwright() as pw:
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                tabs=setup(browser,origin,errors)
                for index,p in enumerate(tabs):
                    p.locator('#room-code').fill('DEMO-FIVE')
                    if index==0:
                        p.locator('#panorama-mode-menu summary').click()
                        p.locator('[name="gameMode"][value="ranked"]').check()
                    p.locator('#join').click()
                    p.wait_for_function("()=>audit.state?.roomConfig.mode==='ranked'",timeout=8000)
                    print('Joined',index,p.evaluate('audit.me.team'),flush=True)
                for i in range(2,10):
                    p=browser.new_page()
                    p.add_init_script('('+TAP+')()')
                    register(p,origin)
                    p.evaluate("""async i=>{
                      const {ensurePlayerProfile}=await import('./player-profile.js');
                      await ensurePlayerProfile();
                      window.seat=new WebSocket('ws://'+location.host+'/ws/DEMO-FIVE?name=Spare'+i+'&world=depot&gameMode=ranked&size=5&modelId=fitter&accessMode=open');
                    }""",i)
                    p.wait_for_function('()=>audit.state?.roomConfig.mode==="ranked"',timeout=7000)
                    tabs.append(p)
                    print('Joined',i,p.evaluate('audit.me.team'),flush=True)
                tabs[0].wait_for_function("audit.state.phase==='playing'")
                print('Ranked series started',flush=True)
                tabs[0].wait_for_function("audit.state.phase==='finished'",timeout=100000)
                from roundtrip_ranked_result import finish
                report=finish(tabs,HERE)
                assert not errors, errors
                save(HERE/'report.json',report)
                from roundtrip_ranked_verify import verify
                save(HERE/'summary.json',verify(report,HERE))

if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions.')
    p=ArgumentParser(description=__doc__)
    p.add_argument('package',type=Path)
    run(p.parse_args().package)

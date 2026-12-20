"""Repeat the original 120 invisible-offset camera poses on a modified build."""
from pathlib import Path
from sys import argv
from claywing_checks_edges import OPEN,load,measure,write,sync_playwright


def compare(root,url):
    controls=load(root/'before-local.json')
    current=load(root/'after-local.json')
    for key,row in controls['results'].items():
        assert row['config']==current['results'][key]['config']
    # Selection is by baseline visibility only. A successful reveal stays in scope.
    controls['revision']=current['revision']
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        result=measure(page,load(root/'after-damage.json'),controls)
    assert result['rows'].keys()==load(root/'before-edges.json')['rows'].keys()
    write(root/'after-edges.json',result)
    print('Measured all',len(result['rows']),'original angles')


if __name__=='__main__':
    compare(Path(argv[1]),argv[2])

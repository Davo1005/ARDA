"""Four fresh Canvas pairs, each with four immediate reopens and complete plantings."""
from argparse import ArgumentParser
from statistics import median
import json
from claylight_timing import ROOT, STAGES, sync_playwright, visit, describe


def capture(urls):
    pairs=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio','--disable-webgl']) as browser:
        for n in range(4):
            pairs.append({tag:visit(browser,urls[tag],5) for tag in (STAGES if n%2==0 else STAGES[::-1])})
        return dict(browser=browser.version,pairs=pairs)


def summarize(data):
    pairs=data['pairs']
    assert len(pairs)==4
    sector=json.loads((ROOT/'atlas.json').read_bytes())['sectors']['seoul']
    for n,pair in enumerate(pairs):
        assert tuple(pair)==(STAGES if n%2==0 else STAGES[::-1])
        for tag in STAGES:
            assert len(pair[tag])==5
            for r in pair[tag]:
                assert r['meta']['revision']==sector[tag] and r['meta']['reused']==(tag=='after')
                for step in ('open','repair','sow'):
                    assert r[step]['software'] and r[step]['active']
                    assert r[step]['pose']==pair['before'][0][step]['pose']
                    assert 0<=r[step]['draw']<=r[step]['ms']+.01
    result={}
    for step in ('open','repair','sow'):
        for metric in ('ms','draw'):
            a,b=([r[step][metric] for p in pairs for r in p[tag][1:]] for tag in STAGES)
            delta=[round(y-x,3) for x,y in zip(a,b)]
            result[step+'-'+metric]=dict(before=describe(a),after=describe(b),
                pairedMedian=round(median(delta),3),faster=sum(d<0 for d in delta))
    return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=('capture','verify'))
    parser.add_argument('--before',default='http://127.0.0.1:5081')
    parser.add_argument('--after',default='http://127.0.0.1:7298')
    args=parser.parse_args()
    output=ROOT/'repeat.json'
    if args.task=='capture':
        data=capture({stage:getattr(args,stage) for stage in STAGES})
        data['summary']=summarize(data)
        output.write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
    data=json.loads(output.read_bytes())
    assert summarize(data)==data['summary']
    print('Four Canvas pairs with four reopens each verified')

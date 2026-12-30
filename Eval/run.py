#!/usr/bin/env python3
"""Run with python3 run.py. Exit 1 signals a regression, 2 an incomplete run."""
import os
from fixture import make_book
import argparse, datetime, json, pathlib, platform, plistlib, statistics, subprocess, tempfile, time
here=pathlib.Path(__file__).resolve().parent
apps={'Leaf':here.parent/'Leaf.app','Books':pathlib.Path('/System/Applications/Books.app')}
keys={'launch_ms':'Launch (ms)','main_mib':'Main footprint (MiB)','attributed_mib':'With helpers (MiB)','peak_main_mib':'Peak main (MiB)','main_cpu_ms':'Main CPU (ms)','main_rss_mib':'Main RSS (MiB)'}
# Relative tolerances with an absolute noise floor. CPU and RSS are diagnostic.
limits={'launch_ms':(.25,80),'attributed_mib':(.2,20),'main_mib':(.2,10),'peak_main_mib':(.2,10)}
def median(rows):
    return {app:{k:round(statistics.median([r[k] for r in rows if r['app']==app]),2)
                 for k in keys if all(k in r for r in rows if r['app']==app)} for app in apps}
def check(current,reference):
    alerts=[]
    for k,(frac,floor) in limits.items():
        if k not in reference['Leaf']:continue
        if k not in current['Leaf']:raise ValueError('Missing measurement '+k)
        old=reference['Leaf'][k]
        if current['Leaf'][k]>old+max(old*frac,floor):alerts.append(keys[k])
    return alerts
def collect(n, cold=False):
    samples=[]
    with tempfile.TemporaryDirectory() as tmp:
        binary=pathlib.Path(tmp)/'launch'
        subprocess.run(['xcrun','clang','-O2','-fobjc-arc','-framework','AppKit',here/'launch.m','-o',binary],check=True)
        book=pathlib.Path(tmp)/'Harbor.epub'
        make_book(book)
        env=dict(os.environ,LEAF_FIXTURE=str(book),LEAF_COLD='1' if cold else '0')
        for trial in range(n):
            for app in (['Leaf'] if cold else list(apps) if trial%2==0 else list(reversed(apps))):
                result=subprocess.run([binary,apps[app]],stdout=subprocess.PIPE,text=True,check=True,env=env)
                row=json.loads(result.stdout)
                if row['app']!=app or row.get('unreadable',0):raise ValueError('Invalid sample')
                if app=='Leaf':
                    if not row.get('book_open_ms'):raise ValueError('Missing first page measurement')
                    print(f"  First EPUB layout {row['book_open_ms']:.1f} ms, preloaded={row['preloaded']}",flush=True)
                row['pair']=trial+1
                samples.append(row)
                print(f"{trial+1}/{n} {app} {row['launch_ms']:.0f} ms, {row['main_mib']:.1f} MiB main, {row.get('attributed_mib',0):.1f} MiB attributed",flush=True)
                time.sleep(.65)
    return samples
def launch_phases(samples):
    rows=[r for r in samples if r['app']=='Leaf']
    if not rows or any('timeline_ms' not in r for r in rows):
        return []
    lines=['','## Leaf launch checkpoints','',
           'All values are elapsed milliseconds from the same launch request. The macOS launch signal can arrive before the delegate starts creating the window.','',
           '| Pair | Blood entry trace | AppKit initialized | macOS launch signal | Delegate | Window | First shelf |',
           '|---|---:|---:|---:|---:|---:|---:|']
    for r in rows:
        t=r['timeline_ms']
        values=[t['main'],t['appkit'],r['launch_ms'],t['delegate'],t['window'],t['shelf']]
        lines.append(f"| {r['pair']} | " + ' | '.join(f'{x:.1f}' for x in values) + ' |')
    misses = [r for r in rows if r['launch_ms'] >= 145]
    if misses:
        early = sum(r['timeline_ms']['appkit'] >= 145 for r in misses)
        before = sum(r['timeline_ms']['main'] >= 145 for r in misses)
        signal = sum(r['launch_ms'] <= r['timeline_ms']['delegate'] for r in misses)
        lines += ['', f"Of {len(misses)} missed launches, {before} reached 145 ms before the Blood entry trace and {early} had reached it by the end of AppKit initialization. The launch signal preceded or coincided with delegate entry in {signal} of these misses."]
    if all('run' in r['timeline_ms'] for r in rows):
        lines+=['','### Before the launch signal','',
                'Elapsed intervals split the macOS launch measurement. Delegate setup includes creation of the delegate and draining the initial autorelease pool. AppKit run includes the time for the observer to see the signal.','',
                '| Pair | Before Blood (ms) | AppKit init (ms) | Delegate setup (ms) | AppKit run to signal (ms) |',
                '|---|---:|---:|---:|---:|']
        for r in rows:
            t=r['timeline_ms']
            intervals=[t['main'], t['appkit']-t['main'], t['run']-t['appkit'], r['launch_ms']-t['run']]
            lines.append(f"| {r['pair']} | " + ' | '.join(f'{x:.2f}' for x in intervals) + ' |')
    if all('startup_thread_ms' in r for r in rows):
        lines+=['','### Main thread during AppKit initialization','',
                'The interval starts at the first uptime read in Blood and ends when sharedApplication returns. Off-CPU time includes waiting for services and scheduling. It does not identify which service caused a delay.','',
                '| Pair | Elapsed (ms) | Main-thread CPU (ms) | Off CPU (ms) |',
                '|---|---:|---:|---:|']
        for r in rows:
            elapsed=r['timeline_ms']['appkit']-r['timeline_ms']['main']
            cpu=r['startup_thread_ms']
            lines.append(f"| {r['pair']} | {elapsed:.1f} | {cpu:.1f} | {elapsed-cpu:.1f} |")
    return lines

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--runs',type=int,default=5)
    ap.add_argument('--baseline',action='store_true',help='Create baseline once, never overwrite')
    ap.add_argument('--cold-reader',action='store_true',help='Run the same Leaf fixture with preloading disabled')
    ap.add_argument('--self-test',action='store_true')
    args=ap.parse_args()
    if args.self_test:
        base={'Leaf':{k:100 for k in limits}}
        assert not check(base,base)
        for k in limits:assert check({'Leaf':{**base['Leaf'],k:250}},base)==[keys[k]]
        print('Threshold checks passed');return 0
    if not 3<=args.runs<=20:ap.error('Choose 3 to 20 pairs')
    if args.cold_reader:
        samples=collect(args.runs,True)
        stats={'build':plistlib.loads((apps['Leaf']/'Contents/Info.plist').read_bytes())['CFBundleVersion'],'median_ms':statistics.median(r['book_open_ms'] for r in samples),'samples':samples}
        (here/'cold-reader.json').write_text(json.dumps(stats,indent=2))
        print('On-demand reader median',stats['median_ms']);return 0
    path=here/'baseline.json'
    if path.exists()==args.baseline:ap.error('Baseline already exists' if args.baseline else 'Create a baseline with --baseline first')
    old=None if args.baseline else json.loads(path.read_text())
    meta={a:plistlib.loads((url/'Contents/Info.plist').read_bytes())['CFBundleVersion'] for a,url in apps.items()}
    samples=collect(args.runs)
    med=median(samples)
    alerts=check(med,old['median']) if old else []
    launches=[row['launch_ms'] for row in samples if row['app']=='Leaf']
    shelves=[row['shelf_ms'] for row in samples if 'shelf_ms' in row and row['app']=='Leaf']
    target=statistics.median(launches)<145
    if len(shelves)!=args.runs:raise ValueError('Initial shelf was not confirmed for every Leaf launch')
    status=('REGRESSION' if alerts else 'PASS') if old else 'BASELINE'
    report={'status':status,'created':datetime.datetime.now().astimezone().isoformat(),'macOS':platform.mac_ver()[0],'arch':platform.machine(),'versions':meta,'samples':samples,'median':med,'alerts':alerts,'target_under_145_ms':target,'shelf_median_ms':statistics.median(shelves)}
    report["all_launches_under_145"] = max(launches) < 145
    openings=[r['book_open_ms'] for r in samples if r['app']=='Leaf']
    report['book_median_ms']=statistics.median(openings)
    with (path if args.baseline else here/'latest.json').open('x' if args.baseline else 'w') as f:json.dump(report,f,indent=2)
    lines=['# Leaf and Apple Books','',f"Baseline comparison {status} · Leaf {meta['Leaf']} · {args.runs} alternating pairs · macOS {report['macOS']} · {report['created'][:10]}",'','| Median | Leaf | Books | Leaf vs Books | Previous Leaf baseline |','|---|---:|---:|---:|---:|']
    for k,label in keys.items():
        if not all(k in med[a] for a in apps):continue
        l,b=(med[a][k] for a in apps)
        ref=old['median']['Leaf'].get(k,'—') if old else '—'
        delta=f'{(l/b-1)*100:+.1f}%' if b else '—'
        lines.append(f'| {label} | {l:.1f} | {b:.1f} | {delta} | {ref} |')
    lines+=['',f"**Every launch under 145 ms — {'met' if max(launches)<145 else 'missed'}**. Range {min(launches):.2f}–{max(launches):.2f} ms.",'',f"**Leaf under 145 ms — {'met' if target else 'missed'}** based on the median. {sum(v<145 for v in launches)} of {args.runs} launches were under 145 ms.",'',f"Leaf created its first shelf in {statistics.median(shelves):.1f} ms at the median. This measures creation of the book tiles, before all cover images necessarily finish decoding. Apple Books does not expose this internal measurement.",'', '| Pair | Leaf launch (ms) | Books launch (ms) | Leaf first shelf (ms) |','|---|---:|---:|---:|']
    for i in range(1,args.runs+1):
        pair={r['app']:r for r in samples if r['pair']==i}
        lines.append(f"| {i} | {pair['Leaf']['launch_ms']:.1f} | {pair['Books']['launch_ms']:.1f} | {pair['Leaf']['shelf_ms']:.1f} |")
    lines+=launch_phases(samples)
    lines+=['','## EPUB opening','',f"Leaf took **{statistics.median(openings):.1f} ms** at the median from the open request to the first laid-out chapter. The reader was ready before selection in {sum(bool(r.get('preloaded')) for r in samples)} of {args.runs} runs.",'', 'Individual times in ms: '+', '.join(f'{v:.1f}' for v in openings)+'.','', 'The fixture is a local 24-section EPUB. This includes archive extraction, parsing and pagination. The test does not measure screen refresh or an iCloud download. Apple Books has no equivalent layout callback.']
    warm=[r for r in samples if r['app']=='Leaf' and 'reader_warmup_ms' in r]
    if len(warm)==args.runs:
        lines+=['','## Reader startup','',
                'Warmup measures the last WebKit view creation through its ready callback. Warnings count macOS memory pressure notifications before the first layout. Exits count WebKit content process terminations.','',
                '| Pair | Warmup (ms) | Ready on selection | Warnings | Exits |','|---|---:|---|---:|---:|']
        for r in warm:
            lines.append(f"| {r['pair']} | {r['reader_warmup_ms']:.1f} | {r['preloaded']} | {r['pressure_warnings']} | {r['reader_exits']} |")
    control=here/'cold-reader.json'
    if control.exists() and json.loads(control.read_text()).get('build')==meta['Leaf']:
        cold=json.loads(control.read_text())['median_ms']
        lines+=['',f'The on-demand control took {cold:.1f} ms. The preloaded run changed opening time by {(statistics.median(openings)/cold-1)*100:+.1f}%.']
    lines+=['','Flags: '+(', '.join(alerts) or 'none'),'', 'The timer ends at the macOS finished-launching signal for a new background process. It excludes time to a readable page. Memory is sampled three seconds later. CPU is cumulative main-process CPU time through that sample. Peak covers the main process up to the sample. Helper attribution is approximate.','', 'The readers use their own libraries. Existing sessions, library contents, system load and disk caches can affect results. See README.md for details.']
    text='\n'.join(lines)+'\n'
    (here/('Baseline.md' if args.baseline else 'Latest.md')).write_text(text)
    print(text);return int(bool(alerts))
if __name__=='__main__':
    try:raise SystemExit(main())
    except (ValueError,OSError,subprocess.CalledProcessError) as ex:print('Incomplete:',ex);raise SystemExit(2)

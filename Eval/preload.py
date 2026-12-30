"""Alternate the order of two Leaf configurations to reduce time-dependent bias."""
import json, statistics, run
def report(rows):
    lines=['# Leaf reader preloading','', 'Five paired trials on the same build. The order alternates each pair. Each trial starts a fresh background process and opens the same local EPUB after 3.5 seconds.','', '| Median | On demand | Preloaded |','|---|---:|---:|']
    for label,fn in [('Launch (ms)',lambda r:r['launch_ms']),('Shelf setup (ms)',lambda r:r['timeline_ms']['shelf']),('First EPUB layout (ms)',lambda r:r['book_open_ms']),('Memory with helpers (MiB)',lambda r:r['attributed_mib'])]:
        vals=[statistics.median(fn(r) for r in rows if r['cold']==cold) for cold in [True,False]]
        lines.append(f'| {label} | {vals[0]:.1f} | {vals[1]:.1f} |')
    lines+=['','| Pair | Mode | Launch (ms) | Open (ms) | Ready before click |','|---|---|---:|---:|---|']
    for r in rows:
        mode='On demand' if r['cold'] else 'Preloaded'
        lines.append(f"| {r['pair']} | {mode} | {r['launch_ms']:.1f} | {r['book_open_ms']:.1f} | {r['preloaded']} |")
    lines+=['','Launch ends at the macOS finished-launching signal. Shelf setup ends at native tile creation. Book opening ends at the first layout callback. System load and filesystem caches can affect all timings.']
    (run.here/'Preload.md').write_text('\n'.join(lines)+'\n')

run.apps.pop('Books')
rows=[]
for i in range(5):
    for cold in ([True,False] if i%2==0 else [False,True]):
        r=run.collect(1,cold)[0]
        r.update(pair=i+1,cold=cold)
        rows.append(r)
        (run.here/'preload.json').write_text(json.dumps(rows,indent=2))
for cold in [True,False]:
    print('On demand' if cold else 'Preloaded',{k:statistics.median(r[k] for r in rows if r['cold']==cold) for k in ('launch_ms','book_open_ms','attributed_mib')})

report(rows)

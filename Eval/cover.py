"""Measure immediate selection and a 300 ms pointer dwell on the same build."""
import os, statistics, json, run
run.apps.pop('Books')
rows=[]
for i in range(5):
    for hover in ([False,True] if i%2==0 else [True,False]):
        os.environ['LEAF_HOVER']=str(int(hover))
        r=run.collect(1)[0]
        r.update(pair=i+1,hover=hover)
        rows.append(r)
        (run.here/'cover.json').write_text(json.dumps(rows,indent=2))
lines=['# Leaf opening times','','Both paths use a warmed reader. The cover trial simulates a 300 ms dwell by scheduling preparation 180 ms before selection, after the 120 ms pointer delay. Each trial launches a fresh background process. Order alternates across pairs.','','| Median | Immediate click | After hover |','|---|---:|---:|']
for k,label in [('book_open_ms','Click to first layout (ms)'),('launch_ms','Launch (ms)'),('attributed_mib','Shelf memory before hover (MiB)')]:
    a,b=[statistics.median(r[k] for r in rows if r['hover']==h) for h in (False,True)]
    lines.append(f'| {label} | {a:.1f} | {b:.1f} |')
lines+=['','| Pair | Hover | Reader ready | Book prepared | Opening (ms) |','|---|---|---|---|---:|']
for r in rows:
    lines.append(f"| {r['pair']} | {r['hover']} | {r['preloaded']} | {r['cover_hit']} | {r['book_open_ms']:.1f} |")
lines+=['','Timing ends at the first layout callback for a local 24-section EPUB. It excludes pointer dwell, display refresh and cloud downloads. The wait before selection is identical for both paths.']
(run.here/'Cover.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))

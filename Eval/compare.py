"""Usage: python3 -B compare.py /path/to/previous/Leaf.app"""
import os, run, sys, statistics, json
run.apps.pop('Books')
apps=[run.pathlib.Path(sys.argv[1]).resolve(),run.apps['Leaf']]
assert apps[0].name=='Leaf.app' and apps[0].exists()
rows=[]
for i in range(5):
    for idx in ([0,1] if i%2==0 else [1,0]):
        os.environ['LEAF_HOVER']='0'
        run.apps['Leaf']=apps[idx]
        r=run.collect(1)[0]
        r.update(pair=i+1,current=bool(idx))
        if len(rows)%2:assert rows[-1]['first_page_count']==r['first_page_count']
        rows.append(r)
        (run.here/'comparison.json').write_text(json.dumps(rows,indent=2))
lines=['# Immediate book opening','','Five alternating pairs of fresh background launches. Both versions open the same local 24-section EPUB after reader warmup, without hover. The page count matched within every pair.','','| Median | Previous | Current |','|---|---:|---:|']
for k,label in [('book_open_ms','Click to first layout (ms)'),('launch_ms','Launch (ms)'),('attributed_mib','Shelf memory before opening (MiB)')]:
    a,b=[statistics.median(r[k] for r in rows if r['current']==h) for h in (False,True)]
    lines.append(f'| {label} | {a:.1f} | {b:.1f} |')
lines+=['','| Pair | Previous (ms) | Current (ms) |','|---|---:|---:|']
for i in range(5):
    a,b=sorted(rows[2*i:2*i+2],key=lambda r:r['current'])
    lines.append(f"| {i+1} | {a['book_open_ms']:.1f} | {b['book_open_ms']:.1f} |")
lines+=['','Timing ends at the first layout callback and excludes display refresh and cloud downloads. Shelf memory excludes the open book.']
(run.here/'Comparison.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))

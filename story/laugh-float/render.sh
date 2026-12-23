#!/bin/bash
# full render: every frame, 540x960, 1 sample, shots split evenly (by frame count) across 2 background processes
cd "$(dirname "$0")"
read A B < <(python3 -c "
exec(open('shots_list.py').read())
a=[];b=[];na=nb=0
for n,t0,t1 in sorted(SH,key=lambda s:-(s[2]-s[1])):
    if na<=nb: a.append(n); na+=t1-t0
    else: b.append(n); nb+=t1-t0
order=[s[0] for s in SH]
print(','.join(sorted(a,key=order.index)), ','.join(sorted(b,key=order.index)))")
nohup python3 scene.py "$A" fr 540 960 1 1 > render_a.log 2>&1 &
nohup python3 scene.py "$B" fr 540 960 1 1 > render_b.log 2>&1 &
echo "$A | $B"

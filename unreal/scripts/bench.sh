#!/bin/zsh
# bench.sh <place> [execcmds]: plays the level in a game window from the player start and records frame times
W=$(mktemp -d); cd ${0:A:h}/..; D=~/Library/Application\ Support/Epic/UnrealEngine/5.8/Saved/Profiling/CSV; touch $W/stamp
"/Users/Shared/Epic Games/UE_5.8/Engine/Binaries/Mac/UnrealEditor-Cmd" $PWD/Sbitar36Slice/Sbitar36Slice.uproject /Game/Maps/L_$1 -game -windowed -resx=${RX:-1920} -resy=${RY:-1080} -RenderOffscreen -unattended -nosplash -NoVSync -csvCaptureFrames=300 -csvStartFrame=0 -ExecCmds="csvprofile exitoncompletion,csvprofile start delay=500 frames=300${2:+,$2}" -stdout -FullStdOutLogOutput > $W/bench.log 2>&1 &
P=$!; for i in {1..24}; do sleep 5; kill -0 $P 2>/dev/null || break; done; kill $P 2>/dev/null
find "$D" $PWD/Sbitar36Slice/Saved/Profiling -newer $W/stamp -name "*.csv" 2>/dev/null | tail -1 > $W/csv.txt; cat $W/csv.txt
python3 - "$(cat $W/csv.txt)" <<'P'
import sys,csv,numpy as np
csv.field_size_limit(10**9)
R=list(csv.reader(open(sys.argv[1]))); H=R[0]
for k in ('FrameTime','GameThreadTime','RenderThreadTime','GPUTime'):
    if k in H:
        i=H.index(k); v=[]
        for r in R[1:]:
            try: v.append(float(r[i]))
            except Exception: pass
        v=v[len(v)//2:]; print(k,len(v),'median',round(np.median(v),1),'p95',round(np.percentile(v,95),1))
P

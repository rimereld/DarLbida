#!/bin/zsh
# render_place.sh <place> [log] : renders the picture(s) set up by `PLACE_STEPS=level scripts/ue.sh place`. Unreal sometimes hangs while closing, so it is stopped 20 s after the last picture.
D=${0:A:h}; cd $D/..; N=$1; LOG=${2:-/tmp/render_$N.log}
"/Users/Shared/Epic Games/UE_5.8/Engine/Binaries/Mac/UnrealEditor-Cmd" $PWD/Sbitar36Slice/Sbitar36Slice.uproject /Game/Maps/L_$N -game -LevelSequence="/Game/Cine/LS_$N.LS_$N" -MoviePipelineConfig="/Game/Cine/MRQ_$N.MRQ_$N" -windowed -resx=1280 -resy=720 -RenderOffscreen -unattended -nosplash -stdout -FullStdOutLogOutput > $LOG 2>&1 &
P=$!; caffeinate -i -w $P &
while kill -0 $P 2>/dev/null; do
  sleep 3
  if grep -qE "Movie Pipeline completed|Finished rendering last shot|LogExit: Preparing to exit" $LOG; then for i in {1..10}; do kill -0 $P 2>/dev/null || break; sleep 2; done; kill -9 $P 2>/dev/null; break; fi
  [ $(df -m /System/Volumes/Data | tail -1 | awk '{print $4}') -lt 1200 ] && { echo "disk nearly full, stopped"; kill -9 $P; break; }
done
grep -E "Fatal|Movie Pipeline completed" $LOG | cut -c1-150

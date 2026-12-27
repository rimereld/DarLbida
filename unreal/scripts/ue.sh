#!/bin/zsh
# ue.sh build | light | render     (env R2_ONLY / R2_MESH / R2_SUN / R2_EV / R2_CAM are read by the build script)
D=${0:A:h}; P=$D/../Sbitar36Slice/Sbitar36Slice.uproject; P=${P:A}; UE="/Users/Shared/Epic Games/UE_5.8/Engine/Binaries/Mac/UnrealEditor-Cmd"
case $1 in
  build|light) [[ $1 == light ]] && export R2_ONLY=light; "$UE" "$P" -ExecutePythonScript="$D/ue_build_r2.py" -RenderOffscreen -unattended -nosplash -stdout -FullStdOutLogOutput 2>&1 | grep -E "R2:|LogPython: (Error|Warning)|Error|error:|Fatal|Success" | grep -vE "LogAutomationTest|LogActorFactory" ;;
  render) "$UE" "$P" /Game/Maps/L_R2 -game -LevelSequence="/Game/Cine/LS_R2.LS_R2" -MoviePipelineConfig="/Game/Cine/MRQ_R2.MRQ_R2" -windowed -resx=1280 -resy=720 -RenderOffscreen -unattended -nosplash -notexturestreaming -stdout -FullStdOutLogOutput 2>&1 | grep -E "MovieRender|MoviePipe|Error|Fatal|Shader.*left|Nanite" | tail -${2:-25} ;;
esac

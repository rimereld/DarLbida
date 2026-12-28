#!/bin/zsh
# Double-click this. Unreal opens, then Epic's own sign-in page opens in the browser.
cd "${0:A:h}"; mkdir -p Sbitar36Slice/Saved
echo "Starting Unreal. In a minute or two, Epic's sign-in page opens in your browser."
echo "Sign in there and allow access. Unreal then closes by itself."
"/Users/Shared/Epic Games/UE_5.8/Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor" "$PWD/Sbitar36Slice/Sbitar36Slice.uproject" -ExecCmds="py $PWD/scripts/ue_mh_signin.py" -nosplash -stdout -FullStdOutLogOutput > Sbitar36Slice/Saved/mh_signin.log 2>&1
echo; echo "Result: $(cat Sbitar36Slice/Saved/mh_signin.txt)"; echo "You can close this window."

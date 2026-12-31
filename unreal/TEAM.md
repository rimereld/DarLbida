# DarLbida: working as a team

Three roles, one branch each. Everything for the Unreal game is in `unreal/`. The rest of this repository is the old web game and is not used any more.

| Role | Branch | Works in | Leaves alone |
|---|---|---|---|
| Places | `claude/project-thread-72ftfx` | `blender/`, `scripts/`, one level per place (`L_` + place) | gameplay, characters |
| Gameplay | `gameplay` | its own test level, `Content/Gameplay` | place levels and their scripts |
| People and story | `people-story` | `Content/People`, clothes and people scripts, dialogue files | place levels, gameplay |

`darlbida` is the shared branch: the last version that works for everybody.

## Every work session
1. `git fetch origin && git merge origin/darlbida` in your own branch.
2. Work only on your role. Save often.
3. Commit with one line on what changed, then push **your own** branch.

## Once a week
Each person opens a pull request from their branch into `darlbida`. Merge one after the other, open the game, play it together, and write what feels wrong as an issue.

## Unreal files
Levels, people, cars and textures (`Sbitar36Slice/Content`, `people/`, `kit/`) are **not** in git. They are too large, and part of them may not be published. They are shared separately. Unreal files cannot be merged: only one person edits a level or asset at a time, so say in the group which one you are opening.

## Never commit
Passwords, keys, Epic or MetaHuman files, real brands or logos, or photos somebody else took.

## Set up
Unreal Engine 5.8 (the same version for everybody), Blender 5.3 for places and people, and Xcode on a Mac. Then follow `README.md`.

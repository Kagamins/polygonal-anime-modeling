# go.sh: weights and pack folder pk/, then the scene for the game. Set GODOT (the program), GAME (your Godot project) and LIVE (the body whose skeleton and clips you keep, as .scn)
cd "$(dirname "$0")" && H=$PWD; python3 rig_ik.py
"${GODOT:-godot}" --headless --path "$GAME" -s "$H/../pack_cf.gd" -- "$LIVE" "$H/pk" "$H/npc_innkeeper.scn"

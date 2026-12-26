#!/bin/bash
# From: hands of the whole cast, 24-25 Dec 2026 (tested, Godot 4.7.2). fix, apply, dump again, sample poses, for a list of ids.
# Paths to change: work/hf (work folder), work/gn (Godot project), work/ins/wires, work/gd.
# doit.sh ids... : fix, apply, read back, poses
G=work/gd/Godot_v4.7.2-stable_linux.x86_64; H=work/hf; cd $H; [ -n "$NOFIX" ] || python3 fix.py "$@" || exit 1; cd work/gn
$G --headless --path . -s $H/apply.gd -- $H/orig $H/p $H/new "$@" 2>&1 | grep -E '^A |CHILD|SCRIPT|assert|Assert|at: .*apply' 
$G --headless --path . -s $H/dump.gd -- $H/new $H/e "$@" 2>&1 | grep -E 'SCRIPT|Parse'
$G --headless --path . -s $H/poses.gd -- $H/new $H/e "$@" 2>&1 | grep -E 'SCRIPT|Parse'
exit 0

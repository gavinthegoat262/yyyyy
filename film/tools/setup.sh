#!/bin/bash
# one-time setup in a fresh container: Blender as a python module, body model, recorded motion. Then paint the backgrounds with paint.sh
set -e
S="${ANIM:-/home/user/anim}"; mkdir -p "$S/src" "$S/slots"; cd "$S"
[ -x bv/bin/python ] || python3.13 -m venv bv
bv/bin/python -c "import bpy,OpenEXR,cv2,scipy,skia" 2>/dev/null || bv/bin/pip install -q bpy==5.3.1 numpy==2.5.3 opencv-python-headless==5.1.0.95 OpenEXR==3.5.5 scipy==1.18.1 skia-python==144.1 pillow
[ -d src/mpfb2 ] || git clone -q --depth 1 https://github.com/makehumancommunity/mpfb2 src/mpfb2
[ -d src/cmu-mocap ] || git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/una-dinosauria/cmu-mocap src/cmu-mocap
# clips the film uses; add more names here or as arguments: setup.sh 02_05 144_01
C="02_07 02_09 09_06 104_54 132_20 132_44 135_04 137_41 140_01 143_21 144_20 14_01 15_13 16_55 17_01 17_10 49_04 56_05 76_11 81_12 90_13 $*"; P=()
for c in $C; do n=${c%_*}; P+=("data/$(printf %03d $((10#$n)))/$c.bvh"); done
git -C src/cmu-mocap checkout -q HEAD -- "${P[@]}"
echo "ready in $S"

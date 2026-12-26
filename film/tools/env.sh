# . film/tools/env.sh  -> S (work folder outside git), PLATES, MOCAP, py (python through a 4-slot CPU queue); cds to film/mech (or film/$PROJ)
T="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export T S="${ANIM:-/home/user/anim}" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export PLATES="${PLATES:-$S/plates_mech/}" MPFB="$S/src/mpfb2/src/mpfb/data" CMU="$S/src/cmu-mocap/data" MOCAP=
py(){ "$T/slot" "$S/bv/bin/python" "$@"; }
cd "$T/../${PROJ:-mech}"

# mts.sh OUT ACT "shot:f,f shot:f" ["more shots for a second process"]   -> $S/mech/OUT/NNNN.jpg (1920x1080) and sheet $S/mech/OUT.png. W=1440 default working width (2880 = final quality)
. "$(dirname "$0")/env.sh"; o=$1; a=$2; shift 2; mkdir -p $S/mech; rm -rf $S/mech/$o $S/mech/$o.png; i=0
for w in "$@"; do i=$((i+1)); (export ACTS=$a; py film.py $S/mech/$o ${W:-1440} $w > $S/mech/$o.log$i 2>&1) & done; wait; grep -hE "Error|^done|line [0-9]|CUT" $S/mech/$o.log?; rm -f $S/mech/$o.log?
cd $S/mech/$o 2>/dev/null && C=${COLS4:-4} "$S/bv/bin/python" - $o <<'P'
import cv2,glob,sys,os,numpy as np
c=int(os.environ['C']);w=2400//c;F=sorted(glob.glob('*.jpg'));I=[cv2.resize(cv2.imread(f),(w,w*9//16),interpolation=cv2.INTER_AREA) for f in F]
for f,i in zip(F,I): cv2.putText(i,f[:4],(6,20),0,.6,(0,0,255),2)
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(f'../{sys.argv[1]}.png',np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]))
P

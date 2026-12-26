# pic.sh out rows...  -> work/<out>.jpg
o=$1; shift; rm -f out/side/$o*; TM=400 bash run.sh side.gd out/side/$o "$@" | grep "T:\|SCRIPT"
python - $o $# <<'P'
import cv2,numpy as np,sys
o,n=sys.argv[1],int(sys.argv[2])
im=np.vstack([np.hstack([cv2.imread(f'work/gt/out/side/{o}_{r:02d}_{k}.png') for k in range(6)]) for r in range(n)])
cv2.imwrite(f'work/{o}.jpg',cv2.resize(im,None,fx=.6,fy=.6,interpolation=3))
P

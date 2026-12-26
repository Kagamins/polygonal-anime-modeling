# Silver V5 build order
cd work/s5; python3 scage.py >/dev/null; python3 flat.py >/dev/null; START=${J0:-joints.json} python3 skin_s.py ${1:-0} | grep "new "; python out5.py work/gt/silver_F.glb work/gt/silver_5.glb | tail -2

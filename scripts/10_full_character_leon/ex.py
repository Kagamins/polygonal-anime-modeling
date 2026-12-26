# polygonal-anime-modeling / scripts/10_full_character_leon/ex.py
# Origin: Leon C-E, 22-23 Dec 2026. Contact sheet of 16 expressions through Godot (view_shots.gd).
# Paths under work/leon are from the build machine: change them.
import subprocess
K=['Fcl_ALL_Angry','Fcl_ALL_Fun','Fcl_ALL_Joy','Fcl_ALL_Sorrow','Fcl_ALL_Surprised','Fcl_EYE_Close','Fcl_EYE_Close_L','Fcl_EYE_Joy','Fcl_EYE_Angry','Fcl_EYE_Surprised','Fcl_MTH_Angry','Fcl_MTH_A','Fcl_MTH_I','Fcl_MTH_U','Fcl_MTH_E','Fcl_MTH_O']
S=['e%d:%d:1.625:.19:0:::0:%s=1'%(i,0 if i%2==0 else 25,k) for i,k in enumerate(K)]
E=dict(__import__('os').environ,W='420',H='420');subprocess.run(['../v.sh','work/leon/e5/Leon.glb','work/leon/e5/x']+S,env=E)
subprocess.run(['montage']+['x_e%d.png'%i for i in range(16)]+['-tile','8x2','-geometry','420x420+2+2','x.jpg'])

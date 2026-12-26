"""the same cage with a flat chest: what the chest plate lies on"""
import forms;forms.BUST=[.070,1.312,.0005,.050,.050]
import scage,bcage as bc,numpy as np
bc.BUST=forms.BUST;B,S,G_,H,X,N,mp=bc.fitted(steps=0,log=False);np.savez('flat.npz',S=S);print('flat',S.shape)

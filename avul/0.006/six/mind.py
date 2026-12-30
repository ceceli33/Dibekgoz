"""Yalnız bağlam okuma ve açı."""
import numpy as np
import recall
def context(h,e,c,q):
    return recall.reduce(e,c,h.reshape(*h.shape[:2],-1),'nearest').reshape(-1,5,8)
def angle(y):return np.arctan2(y[:,0],y[:,1])

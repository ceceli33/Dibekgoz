"""Öğrenciler bu modülde yalnız gözlenebilen panoları ve sonraki algıyı alır."""
import numpy as np
import ileri,importlib
def model(s):
    return importlib.import_module(s+'42')
def fit(x,y,m,seed,steps):
    if m=='mlp':return ileri.fit(x.reshape(len(x),-1),y,seed,steps)
    return model(m).fit(x,y,seed,steps)
def predict(p,x,m):
    if m=='mlp':return ileri.predict(p,x.reshape(len(x),-1))
    return model(m).predict(p,x)

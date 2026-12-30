"""Model sınav kimliği, işlem, hedef veya seçenek almaz."""
import numpy as np
import importlib
import recall

def train(cfg,x,q,y,seed):
    return importlib.import_module(cfg['model']).fit(x,q,y,seed,cfg['steps'],**cfg['kw'])

class Learner:
    def __init__(self,cfg,p,old=None):
        self.old=old
        self.params=p
        self.head=importlib.import_module(cfg['model']).predict
        self.mode=cfg['memory']
    def predict(self,data):
        if isinstance(data,np.ndarray):return self.old(data)
        history,cues,cue,query=data
        z=recall.reduce(cues,cue,history.reshape(*history.shape[:2],-1),self.mode)
        return self.head(self.params,z.reshape(-1,5,8),query)
    def stream(self,history,cues,cue,query,other):
        # Geçici belleğe sunulan her pano kendi sorgusuna cevap üretir.
        # İzleyen koşullar bu yanıtların doğruluğunu öğrenmez.
        state=[]; keys=[]; trial=[]
        for h,e,q in zip(history.transpose(1,0,2,3),cues.swapaxes(0,1),other.swapaxes(0,1)):
            state.append(h.copy());keys.append(e.copy())
            trial.append(self.head(self.params,h,q))
        return self.predict((np.stack(state,1),np.stack(keys,1),cue,query)),np.stack(trial,1)

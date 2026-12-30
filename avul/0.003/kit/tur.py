from lab import *
def avg(rows,m):
    v=[a for a in rows if a['model']==m]
    d=np.mean([a['alan'] for a in v],0)
    return {'alan':d,'ortalama':d.mean(),'zayif':(d-limit).min(),'egrisi':np.mean([a['egri'] for a in v],0),'istek':np.mean([a['talep']/a['n'] for a in v]),'bayt':v[0]['bayt']}
def profile(rows,names):
    return {m:avg(rows,m) for m in names}
def group(no,name,steps,n=2):
    v=run([name],range(n),steps,1,192,'t'+str(no))
    write(root/f't{no}.json',v)
    evt(no,profile(v,[name]))
def pilot():
    for no,m in enumerate(['avul','capraz','trafo','ani'],6):group(no,m,384 if m!='ani' else 0,2 if m!='ani' else 1)
    a=[read(root/f't{no}.json') for no in range(6,10)]
    evt(10,{x[0]['model']:{'yanlis':sum(b['yanlis'] for b in x),'duzelen':sum(b['duzelen'] for b in x),
      'bozulan':sum(b['bozulan'] for b in x),'ilk':sum(b['ilk'] for b in x),'son':sum(b['son'] for b in x),
      'hepsi':sum(b['hepsi'] for b in x),'rastgele':sum(b['rastgele'] for b in x)} for x in a})
def deep():
    for no,m in enumerate(['baglanti','uzay','yanki','serbest3'],11):group(no,m,384)
    q={}
    for no in (6,7,8,11,12,13,14):
        rows=read(root/f't{no}.json');m=rows[0]['model']
        q[m]=avg(rows,m)
        q[m]['mac']=int(importlib.import_module(m).train_mac())
    evt(15,q)
if __name__=='__main__':
    if sys.argv[1]=='pilot':pilot()
    elif sys.argv[1]=='deep':deep()

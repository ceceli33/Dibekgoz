from temel9 import np
def gaps(x):
    d={}
    for k in ('static','move'):
        for a in ('native','A','V'):d[k+'~'+a]=x[k+'_new']-x[k+'_'+a]
    for k in ('swap','equal','old','full','free','content'):d['gate~'+k]=x['all_gate']-x['all_'+k]
    d['unique']=x['140_gate']-x['140_old']
    d['shared']=x['141_gate']-x['141_free']
    d['repair']=x['after']-x['before']
    d['delay']=x['last0']-x['now0']
    for k in ('wrong','direct'):d['weight~'+k]=x['avg_last']-x['avg_'+k]
    for a in ('g2','g3'):
        for k in ('ctrl','short','old'):d[a+'~'+k]=x[a+'_acc']-x[a+'_'+k]
    for a in ('geo','full'):d['open~'+a]=x['all_open']-x['all_'+a]
    return d
def decide(rows):
    rows=[{**x,**gaps(x)} for x in rows]
    assert len(rows)==12
    r=np.random.default_rng(34190001).integers(0,12,(10000,12))
    def stats(k):
        a=np.array([x[k] for x in rows],dtype=float)
        assert np.isfinite(a).all()
        lo,hi=np.quantile(a[r].mean(1),[.025,.975])
        return dict(mean=float(a.mean()),lo=float(lo),hi=float(hi),pos=int((a>0).sum()))
    v={k:stats(k) for k in rows[0]}
    def above(k,t):return v[k]['lo']>t
    def pos(k):return above(k,0) and v[k]['pos']>=8
    def keep(k):return v[k]['lo']>=-.02
    tests=[
        {**{k:keep(k) for k in ['static~native','static~A','static~V','move~native','move~V']},'move~A':pos('move~A')},
        {**{k:pos(k) for k in ['gate~swap','gate~equal']},**{k:keep(k) for k in ['unique','shared','gate~old','gate~full','gate~free','gate~content']}},
        dict(corrected=above('corrected',.8),protected=above('protected',.9),repair=pos('repair')),
        {'avg_last':above('avg_last',.7),'weight~wrong':pos('weight~wrong'),'weight~direct':keep('weight~direct'),'delay':keep('delay'),'bytes':max(a['bytes'] for a in rows)<17152},
        {**{k+'_both':above(k+'_both',1./i) for i,k in [(2,'g2'),(3,'g3')]},**{g+'~'+k:pos(g+'~'+k) for g in ('g2','g3') for k in ('ctrl','short','old')}},
        {k:pos(k) for k in ['open~geo','open~full']}]
    gates=[all(t.values()) for t in tests]
    return dict(gates=gates,passed=all(gates),tests=tests,values=v)

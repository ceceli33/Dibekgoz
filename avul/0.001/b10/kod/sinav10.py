from karar10 import *
import ek10,ayri10
def run(src,model,stage,p):
    stage=Path(stage)
    verify()
    assert choose(read(HERE/'gelisim/2.json'))==read(HERE/'secim.json')
    tags=read(HERE/'aday.json')
    evaluate(src,model,p,tags,stage)
    name=read(HERE/'secim.json')['secim'][2]+'.py'
    code=(ROOT/'b9/kod' if name=='ortak9b.py' else HERE/'kod')/name
    ayri10.main(stage,str(p),code)
    data=assess(read(stage/f'{p}.json'))
    dump(stage/f'{p}_karar.json',data)
    print('Havuz',p,data['ana']['gates'],data['arastirma'],[k for t in data['ana']['tests'] for k,v in t.items() if not v],flush=True)
    ek10.detail(model,int(p),stage)
    verify()
if __name__=='__main__':run(*sys.argv[1:])

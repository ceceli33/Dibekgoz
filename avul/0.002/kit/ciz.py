from temel import *
import havuz
def bank(n):
    rec=read(f'havuz/{n}.json')
    raw=havuz.build(n+1,rec['id'])[-1]
    assert digest(raw)==rec['sha256']
    return raw
if __name__=='__main__':
    kontrol()
    for i in range(int(sys.argv[1])):
        if (OUT/f'havuz/{i}.json').exists():continue
        raw=havuz.build(i+1)[-1]
        data={'id':havuz.ids(i+1),'sha256':digest(raw)}
        write(f'havuz/{i}.json',data)
        print(i,data['sha256'],flush=True)

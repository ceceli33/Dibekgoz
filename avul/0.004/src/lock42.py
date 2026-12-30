from ana42 import *
shaok('on.sha256');shaok('g.sha');shaok('f.sha')
assert len(list(Path('kilit').glob('*.npz')))==37
assert not any(Path(f'veri/b{i}.npz').exists() for i in range(3,7))
files=sorted([*[p for p in Path('src').glob('*.py') if p.name!='say42.py'],*Path('kilit').glob('*.npz'),*Path('../av004/kilit').glob('*.npz'),*Path('../av004/src').glob('*.py'),*Path('tur').glob('*.json'),*map(Path,['on.sha256','PLAN.md','../av004/taban.json'])])
assert Path('tur/49.json') in files and not Path('tur/50.json').exists()
dest=Path('KILIT.sha256')
dest.write_text(''.join(f'{h(p)}  {p}\n' for p in files))
rec(50,'Ağırlıklar, denetimler ve sınav kodlarını sabitleme',ozet=h(dest),dosya=len(files))

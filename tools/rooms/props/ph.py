# ph.py: Poly Haven (CC0): python3 ph.py tex <id> ... | model <id> ...: fetches the pictures (2k) or the model (1k pictures) once into lib/src/polyhaven/<id>/
import sys, json, subprocess, os
from pathlib import Path
SRC = Path(os.environ.get('ROOMLIB') or Path(__file__).resolve().parents[3] / 'lib') / 'src' / 'polyhaven'; API = 'https://api.polyhaven.com/files/'; UA = 'asset-fetch/1.0'

def get(pairs):      # [[url, file], ...] at once
    todo = [(u, f) for u, f in pairs if not Path(f).exists()]
    if not todo: return
    cfg = SRC / ('get%d.txt' % os.getpid()); cfg.write_text(''.join('url = "%s"\noutput = "%s.part"\n' % (u, f) for u, f in todo)); subprocess.run(['curl', '-sS', '-f', '-Z', '--create-dirs', '--parallel-max', '6', '-A', UA, '-K', str(cfg)]); cfg.unlink()
    for u, f in todo:
        if Path(str(f) + '.part').exists(): os.replace(str(f) + '.part', f)

def files(ids):
    get([(API + i, SRC / i / 'files.json') for i in ids]); return {i: json.loads((SRC / i / 'files.json').read_text()) for i in ids}

def tex(ids, res='2k'):      # diffuse, normal (OpenGL), roughness, height
    F = files(ids); want = []
    for i, f in F.items():
        for k, names in dict(color=('Diffuse', 'diffuse', 'Color', 'col1', 'coll1', 'col_01', 'col_1'), normal=('nor_gl',), rough=('Rough', 'rough'), height=('Displacement', 'disp')).items():
            n = next((x for x in names if x in f), None)
            if n: r = res if res in f[n] else sorted(f[n])[0]; e = 'jpg' if 'jpg' in f[n][r] else 'png'; want.append((f[n][r][e]['url'], SRC / i / f'{k}.{e}'))
            elif k == 'color': print(i, 'has', list(f))
    get(want)

def model(ids, res='1k'):
    F = files(ids); want = []
    for i, f in F.items():
        r = res if res in f['gltf'] else sorted(f['gltf'])[0]; g = f['gltf'][r]['gltf']; want.append((g['url'], SRC / i / 'model.gltf')); want += [(v['url'], SRC / i / k) for k, v in g['include'].items()]
    get(want)

def peek(ids):      # only a small color picture, to choose by eye: lib/src/polyhaven/<id>/peek.jpg
    F = files(ids); get([(next(f[n] for n in ('Diffuse', 'diffuse', 'col1', 'coll1', 'col_01', 'col_1') if n in f)['1k']['jpg']['url'], SRC / i / 'peek.jpg') for i, f in F.items() if any(n in f for n in ('Diffuse', 'diffuse', 'col1', 'coll1', 'col_01', 'col_1'))])

if __name__ == '__main__': dict(tex=tex, model=model, peek=peek)[sys.argv[1]](sys.argv[2:])

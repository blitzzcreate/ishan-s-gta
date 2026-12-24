# gl.py: reads shapes and pictures out of glTF files (the Berkeley objects as .glb, the Bistro as .gltf + .bin) with nothing but numpy and Pillow. What is read is data: nothing in it is run.
import json, struct, io, os
import numpy as np
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
LIB = Path(os.environ.get('ROOMLIB') or Path(__file__).resolve().parents[3] / 'lib'); SRC = LIB / 'src'
TYPE = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)


class GL:
    def __init__(g, path):
        path = Path(path); g.dir = path.parent; raw = path.read_bytes() if path.suffix == '.glb' else None
        if raw:
            assert raw[:4] == b'glTF'; at, g.bins, g.j = 12, [], None
            while at < len(raw):
                n, kind = struct.unpack_from('<II', raw, at); c = raw[at + 8:at + 8 + n]; at += 8 + n
                if kind == 0x4E4F534A: g.j = json.loads(c)
                else: g.bins.append(c)
        else: g.j = json.loads(path.read_text()); g.bins = [None] * len(g.j['buffers'])

    def buf(g, i):
        if g.bins[i] is None: g.bins[i] = (g.dir / g.j['buffers'][i]['uri']).read_bytes()
        return g.bins[i]

    def arr(g, i):
        a = g.j['accessors'][i]; v = g.j['bufferViews'][a['bufferView']]; w = WIDE[a['type']]; t = np.dtype(TYPE[a['componentType']]); at = v.get('byteOffset', 0) + a.get('byteOffset', 0); step = v.get('byteStride') or w * t.itemsize; b = g.buf(v['buffer'])
        q = np.frombuffer(b, np.uint8, count=step * (a['count'] - 1) + w * t.itemsize, offset=at)
        q = np.lib.stride_tricks.as_strided(q, (a['count'], w * t.itemsize), (step, 1)); r = np.frombuffer(q.tobytes(), t).reshape(a['count'], w)
        if a.get('normalized'): r = r / np.iinfo(t).max
        return r

    def mat4(g, n):
        n = g.j['nodes'][n]
        if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
        x, y, z, w = n.get('rotation', [0, 0, 0, 1]); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        M = np.eye(4); M[:3, :3] = R * np.array(n.get('scale', [1, 1, 1])); M[:3, 3] = n.get('translation', [0, 0, 0]); return M

    def prims(g, node=None):      # all pieces below a node (or of the whole file): points, normals, picture coordinates (v up), triangles, number of the surface
        out = []; roots = g.j['scenes'][g.j.get('scene', 0)]['nodes'] if node is None else [node]
        def go(n, M):
            M = M @ g.mat4(n) if not (n == node) else M; q = g.j['nodes'][n]
            if 'mesh' in q:
                for p in g.j['meshes'][q['mesh']]['primitives']:
                    at = p['attributes']; P = g.arr(at['POSITION']).astype(float); P = P @ M[:3, :3].T + M[:3, 3]; N = g.arr(at['NORMAL']).astype(float) @ np.linalg.inv(M[:3, :3]) if 'NORMAL' in at else None
                    U = g.arr(at['TEXCOORD_0']).astype(float).copy() if 'TEXCOORD_0' in at else np.zeros((len(P), 2)); U[:, 1] = 1 - U[:, 1]; F = (g.arr(p['indices']).astype(np.int64) if 'indices' in p else np.arange(len(P))).reshape(-1, 3); out.append(dict(p=P, n=N, uv=U, f=F, mat=p.get('material', 0)))
            for c in q.get('children', []): go(c, M)
        for r in roots: go(r, np.eye(4))
        return out

    def image(g, tex, size=None):      # a texture as a picture
        t = g.j['textures'][tex]; s = t.get('extensions', {}).get('MSFT_texture_dds', {}).get('source', t.get('source')); i = g.j['images'][s]
        if 'uri' in i: im = Image.open(g.dir / i['uri'])
        else: v = g.j['bufferViews'][i['bufferView']]; o = v.get('byteOffset', 0); im = Image.open(io.BytesIO(g.buf(v['buffer'])[o:o + v['byteLength']]))
        im.load()
        if size and max(im.size) > size: im = im.resize((max(1, im.width * size // max(im.size)), max(1, im.height * size // max(im.size))), Image.LANCZOS)
        return im


def abo(i, path):      # a Berkeley object by its number, fetched once
    d = SRC / 'abo' / 'glb'; f = d / (i + '.glb')
    if not f.exists():
        import subprocess; d.mkdir(parents=True, exist_ok=True); subprocess.run(['curl', '-sS', '-f', '-m', '300', '-o', str(f) + '.part', 'https://amazon-berkeley-objects.s3.us-east-1.amazonaws.com/3dmodels/original/' + path], check=True); os.replace(str(f) + '.part', f)
    return GL(f)


_b = []
def bistro():
    if not _b:
        d = SRC / 'bistro'
        if not (d / 'bistro.gltf').exists(): (d / 'bistro.gltf').write_bytes((LIB.parent.parent.parent / 'src3p' / 'bistro.gltf').read_bytes())
        _b.append(GL(d / 'bistro.gltf'))
    return _b[0]

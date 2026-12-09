"""Đổi du_lieu.json (của xuat_mau.py) sang MỘT file .glb để thử đường tải Open Cloud (Model .glb) so với plugin CreateAssetAsync.

  python -I -X utf8 tools/plugin_canh/xuat_glb.py <du_lieu.json> <ra.glb> [--bo-doi] [--co-part]

- Mỗi khối mesh -> 1 node (tên = ten, translation = cf) + 1 mesh (POSITION, NORMAL, TEXCOORD_0, chỉ số uint32).
- Texture nhúng PNG (bufferView). UV giữ nguyên: du_lieu.json đã theo quy ước Roblox/glTF (v=0 ở đỉnh ảnh).
- Node gốc quay 180° quanh Y: Roblox nhập glTF bị quay 180° (đo 09/12: lệch 0,002 stud sau khi quay bù).
- --bo-doi: trừ "o" (độ dời) để model nằm quanh gốc; --co-part: thêm Part cạnh sắc thành hộp 24 đỉnh.
"""
import argparse, base64, io, json, pathlib, struct


def hop(size):
    sx, sy, sz = [v / 2 for v in size]
    P, N, U, I = [], [], [], []
    mat = [((1, 0, 0), (0, 0, -1), (0, 1, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 1, 0), (1, 0, 0), (0, 0, -1)),
           ((0, -1, 0), (1, 0, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (-1, 0, 0), (0, 1, 0))]
    for n, a, b in mat:
        g = len(P) // 3
        for du, dv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            for k in range(3): P.append((n[k] + a[k] * du + b[k] * dv) * (sx, sy, sz)[k])
            N += list(n); U += [(du + 1) / 2, (1 - dv) / 2]
        I += [g, g + 1, g + 2, g, g + 2, g + 3]
    return P, N, U, I


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('vao'); ap.add_argument('ra')
    ap.add_argument('--bo-doi', action='store_true'); ap.add_argument('--co-part', action='store_true')
    a = ap.parse_args()
    from PIL import Image
    d = json.loads(pathlib.Path(a.vao).read_text(encoding='utf8'))
    o = d.get('o', [0, 0, 0]) if a.bo_doi else [0, 0, 0]
    bin_ = bytearray(); bvs, acc, meshes, nodes, mats, texs, imgs = [], [], [], [], [], [], []

    def them(b, target=None):
        while len(bin_) % 4: bin_.append(0)
        bv = dict(buffer=0, byteOffset=len(bin_), byteLength=len(b))
        if target: bv['target'] = target
        bin_.extend(b); bvs.append(bv); return len(bvs) - 1

    def accessor(arr, fmt, comp, typ, n, target, mm=False):
        bv = them(struct.pack('<%d%s' % (len(arr), fmt), *arr), target)
        x = dict(bufferView=bv, componentType=comp, count=n, type=typ)
        if mm:
            k = 3; x['min'] = [min(arr[i::k]) for i in range(k)]; x['max'] = [max(arr[i::k]) for i in range(k)]
        acc.append(x); return len(acc) - 1

    tex_idx = {}
    for ten, t in d.get('tex', {}).items():
        im = Image.frombytes('RGBA', (t['w'], t['h']), base64.b64decode(t['rgba']))
        bio = io.BytesIO(); im.save(bio, 'PNG')
        imgs.append(dict(bufferView=them(bio.getvalue()), mimeType='image/png', name=ten))
        texs.append(dict(source=len(imgs) - 1)); tex_idx[ten] = len(texs) - 1
    mat_idx = {}

    def vat_lieu(k):
        key = (k.get('tex'), k.get('mau'), bool(k.get('alpha')), bool(k.get('hai_mat')), bool(k.get('nhuom')))
        if key in mat_idx: return mat_idx[key]
        c = [int(k['mau'][i:i + 2], 16) / 255 for i in (0, 2, 4)]
        pbr = dict(metallicFactor=0.0, roughnessFactor=0.8)
        if k.get('tex') in tex_idx:
            pbr['baseColorTexture'] = dict(index=tex_idx[k['tex']])
            pbr['baseColorFactor'] = (c + [1.0]) if k.get('nhuom') else [1, 1, 1, 1]
        else:
            pbr['baseColorFactor'] = c + [1.0]
        m = dict(name='m%d' % len(mats), pbrMetallicRoughness=pbr, doubleSided=bool(k.get('hai_mat')))
        if k.get('alpha'): m['alphaMode'] = 'MASK'; m['alphaCutoff'] = 0.62
        mats.append(m); mat_idx[key] = len(mats) - 1; return mat_idx[key]

    for k in d['khoi']:
        if k['loai'] == 'mesh':
            P = list(struct.unpack('<%df' % (k['nv'] * 3), base64.b64decode(k['p'])))
            N = list(struct.unpack('<%df' % (k['nv'] * 3), base64.b64decode(k['n'])))
            U = list(struct.unpack('<%df' % (k['nv'] * 2), base64.b64decode(k['u'])))
            I = list(struct.unpack('<%dI' % (k['nt'] * 3), base64.b64decode(k['i'])))
        elif a.co_part:
            P, N, U, I = hop(k['size'])
        else:
            continue
        nv = len(P) // 3
        prim = dict(attributes=dict(POSITION=accessor(P, 'f', 5126, 'VEC3', nv, 34962, True), NORMAL=accessor(N, 'f', 5126, 'VEC3', nv, 34962),
                                    TEXCOORD_0=accessor(U, 'f', 5126, 'VEC2', nv, 34962)),
                    indices=accessor(I, 'I', 5125, 'SCALAR', len(I), 34963), material=vat_lieu(k))
        meshes.append(dict(name=k['ten'], primitives=[prim]))
        nd = dict(name=k['ten'], mesh=len(meshes) - 1, translation=[k['cf'][i] - o[i] for i in range(3)])
        if k.get('r9'):
            r = k['r9']  # hàng chính -> quaternion
            m00, m01, m02, m10, m11, m12, m20, m21, m22 = r
            tr = m00 + m11 + m22
            if tr > 0:
                s = (tr + 1) ** .5 * 2; q = [(m21 - m12) / s, (m02 - m20) / s, (m10 - m01) / s, s / 4]
            elif m00 > m11 and m00 > m22:
                s = (1 + m00 - m11 - m22) ** .5 * 2; q = [s / 4, (m01 + m10) / s, (m02 + m20) / s, (m21 - m12) / s]
            elif m11 > m22:
                s = (1 + m11 - m00 - m22) ** .5 * 2; q = [(m01 + m10) / s, s / 4, (m12 + m21) / s, (m02 - m20) / s]
            else:
                s = (1 + m22 - m00 - m11) ** .5 * 2; q = [(m02 + m20) / s, (m12 + m21) / s, s / 4, (m10 - m01) / s]
            nd['rotation'] = q
        nodes.append(nd)

    while len(bin_) % 4: bin_.append(0)
    gl = dict(asset=dict(version='2.0', generator='plugin_canh/xuat_glb.py'), scene=0, scenes=[dict(nodes=[len(nodes)])],
              nodes=nodes + [dict(name='goc', rotation=[0, 1, 0, 0], children=list(range(len(nodes))))], meshes=meshes, materials=mats, accessors=acc, bufferViews=bvs, buffers=[dict(byteLength=len(bin_))])
    if texs: gl.update(textures=texs, images=imgs, samplers=[dict(wrapS=10497, wrapT=10497)])
    for t in texs: t['sampler'] = 0
    js = json.dumps(gl, separators=(',', ':')).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bin_), 0x004E4942) + bytes(bin_)
    pathlib.Path(a.ra).write_bytes(out)
    print('glb: %d node, %d ảnh, %d vật liệu, %.1f MB' % (len(nodes), len(imgs), len(mats), len(out) / 1e6))


if __name__ == '__main__':
    main()

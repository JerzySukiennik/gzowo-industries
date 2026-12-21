"""Pack Blender's regular morph normals as glTF sparse accessors, in one GLB.

A tiny, uniform numerical residual on untouched vertices can prevent Blender
from recognizing sparse normal targets. Keep the actual deformations and
all named channels. No extensions or additional decoder are required.
"""
import json
from pathlib import Path
from struct import pack, unpack_from

import numpy as np


def chunk(tag, data, fill):
    data += fill * (-len(data) % 4)
    return pack('<I4s', len(data), tag) + data


def package(source: Path, destination: Path):
    raw = source.read_bytes()
    magic, version, size, jlen, typ = unpack_from('<4sIII4s',raw)
    assert magic == b'glTF' and version == 2 and size == len(raw) and typ == b'JSON'
    doc = json.loads(raw[20:20+jlen])
    blob = memoryview(raw)[28+jlen:]
    views = doc['bufferViews']
    parts = [blob[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in views]
    assert len(doc['buffers']) == 1
    # Preserve POSITION exactly. Only discard sub-0.03-degree normal noise.
    candidates = {t['NORMAL'] for m in doc['meshes'] for p in m['primitives']
                  for t in p.get('targets',[]) if 'NORMAL' in t}
    for idx in sorted(candidates):
        attr = doc['accessors'][idx]
        if 'sparse' in attr or 'bufferView' not in attr: continue
        i = attr['bufferView']
        view = views[i]
        if (attr['componentType']!=5126 or attr['type']!='VEC3' or
            attr['count']>=65535 or attr.get('byteOffset',0)!=0 or
            view.get('byteStride',12)!=12 or len(parts[i])!=attr['count']*12): continue
        normals = np.frombuffer(parts[i],dtype='<f4').reshape(-1,3)
        live = np.flatnonzero(np.linalg.norm(normals,axis=1)>.00048)
        if len(live)*14+248>=len(parts[i]): continue
        # A zero-initialized accessor with one explicit zero entry keeps
        # older importers and the validator in agreement on all-zero data.
        if len(live)==0: live=np.array([0])
        selected=normals[live].copy()
        selected[np.linalg.norm(selected,axis=1)<.00048]=0.
        parts[i] = selected.tobytes()
        views[i] = {'buffer':0}
        parts.append(live.astype('<u2').tobytes())
        views.append({'buffer':0})
        attr.pop('bufferView')
        attr.pop('byteOffset',None)
        attr['sparse']={'count':len(live),'indices':{'bufferView':len(views)-1,'componentType':5123},
                        'values':{'bufferView':i}}
    # Keep the asset notice with the file if the GLB is copied without the repo.
    doc['asset']['copyright']='Original Gzowo Industries character. Adapted from the CC0 MakeHuman hm08 mesh and MPFB targets.'
    data=bytearray()
    for view,part in zip(views,parts):
        data.extend(bytes(-len(data)%4))
        view.update(byteOffset=len(data),byteLength=len(part))
        data.extend(part)
    doc['buffers'][0]['byteLength']=len(data)
    blocks=chunk(b'JSON',json.dumps(doc,separators=(',',':')).encode(),b' ')+chunk(b'BIN\x00',data,b'\x00')
    build=source.with_suffix('.packed.glb')
    build.write_bytes(pack('<4sII',b'glTF',2,len(blocks)+12)+blocks)
    destination.parent.mkdir(exist_ok=True,parents=True)
    build.replace(destination)
    print(f'Packed {size/1048576:.1f} -> {(len(blocks)+12)/1048576:.1f} MiB')

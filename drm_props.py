#!/usr/bin/env python3
# Lista as propriedades dos conectores de vídeo direto do driver (DRM), sem root.
# Uso: python3 drm_props.py [/dev/dri/card1]
#
# Os formatos do struct ('4Q8I', '2Q3I4x'...) seguem o layout das structs
# drm_mode_card_res, drm_mode_obj_get_properties e drm_mode_get_property do
# drm_mode.h. São sempre duas chamadas, como na libdrm: a primeira, com
# ponteiros zerados, devolve só as quantidades, e a segunda preenche os buffers.
#
# Saída: um conector por linha. O HDMI é o que tem EDID e HDR preenchidos.
# 'max bpc' é só o teto pedido, não o que está saindo no cabo.
import ctypes, fcntl, struct, sys

def IOWR(nr, size):
    return (3 << 30) | (size << 16) | (ord('d') << 8) | nr

DRM_IOCTL_MODE_GETRESOURCES = 0xA0
DRM_IOCTL_MODE_GETPROPERTY = 0xAA
DRM_IOCTL_MODE_OBJ_GETPROPERTIES = 0xB9
DRM_MODE_OBJECT_CONNECTOR = 0xC0C0C0C0

card = open(sys.argv[1] if len(sys.argv) > 1 else '/dev/dri/card1', 'rb+', buffering=0)

def ioctl(nr, fmt, *vals):
    buf = bytearray(struct.pack(fmt, *vals))
    fcntl.ioctl(card, IOWR(nr, len(buf)), buf)
    return struct.unpack(fmt, buf)

# 1ª chamada descobre quantos conectores existem, a 2ª preenche os ids
res = ioctl(DRM_IOCTL_MODE_GETRESOURCES, '4Q8I', *[0] * 12)
conns = (ctypes.c_uint32 * res[6])()
ioctl(DRM_IOCTL_MODE_GETRESOURCES, '4Q8I',
      0, 0, ctypes.addressof(conns), 0, 0, 0, res[6], 0, 0, 0, 0, 0)

for cid in conns:
    # mesma lógica: primeiro a contagem, depois ids e valores das propriedades
    n = ioctl(DRM_IOCTL_MODE_OBJ_GETPROPERTIES, '2Q3I4x', 0, 0, 0, cid, DRM_MODE_OBJECT_CONNECTOR)[2]
    ids, vals = (ctypes.c_uint32 * n)(), (ctypes.c_uint64 * n)()
    ioctl(DRM_IOCTL_MODE_OBJ_GETPROPERTIES, '2Q3I4x',
          ctypes.addressof(ids), ctypes.addressof(vals), n, cid, DRM_MODE_OBJECT_CONNECTOR)

    props = {}
    for pid, val in zip(ids, vals):
        name = ioctl(DRM_IOCTL_MODE_GETPROPERTY, '2Q2I32s2I', 0, 0, pid, 0, b'', 0, 0)[4]
        props[name.rstrip(b'\0').decode()] = val
    print(cid, props)

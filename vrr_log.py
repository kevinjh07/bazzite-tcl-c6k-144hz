#!/usr/bin/env python3
# Mostra, a cada segundo, se o VRR está ligado na saída de vídeo e quantas
# vezes por segundo a tela está atualizando de verdade. Com VRR ativo e o jogo
# abaixo do máximo, essa taxa acompanha o FPS. Não precisa de root.
# Uso: python3 vrr_log.py [segundos] [/dev/dri/card1]
import ctypes, fcntl, struct, sys, time

def IOWR(nr, size):
    return (3 << 30) | (size << 16) | (ord('d') << 8) | nr

DRM_IOCTL_WAIT_VBLANK = 0x3A
DRM_IOCTL_MODE_GETRESOURCES = 0xA0
DRM_IOCTL_MODE_GETPROPERTY = 0xAA
DRM_IOCTL_MODE_OBJ_GETPROPERTIES = 0xB9
DRM_MODE_OBJECT_CRTC = 0xCCCCCCCC
DRM_VBLANK_RELATIVE = 0x1

dur = int(sys.argv[1]) if len(sys.argv) > 1 else 60
card = open(sys.argv[2] if len(sys.argv) > 2 else '/dev/dri/card1', 'rb+', buffering=0)

def ioctl(nr, fmt, *vals):
    buf = bytearray(struct.pack(fmt, *vals))
    fcntl.ioctl(card, IOWR(nr, len(buf)), buf)
    return struct.unpack(fmt, buf)

res = ioctl(DRM_IOCTL_MODE_GETRESOURCES, '4Q8I', *[0] * 12)
crtcs = (ctypes.c_uint32 * res[5])()
ioctl(DRM_IOCTL_MODE_GETRESOURCES, '4Q8I', 0, ctypes.addressof(crtcs), 0, 0, 0, res[5], 0, 0, 0, 0, 0, 0)

def vrr_enabled(crtc):
    n = ioctl(DRM_IOCTL_MODE_OBJ_GETPROPERTIES, '2Q3I4x', 0, 0, 0, crtc, DRM_MODE_OBJECT_CRTC)[2]
    ids, vals = (ctypes.c_uint32 * n)(), (ctypes.c_uint64 * n)()
    ioctl(DRM_IOCTL_MODE_OBJ_GETPROPERTIES, '2Q3I4x', ctypes.addressof(ids), ctypes.addressof(vals), n, crtc, DRM_MODE_OBJECT_CRTC)
    for pid, val in zip(ids, vals):
        name = ioctl(DRM_IOCTL_MODE_GETPROPERTY, '2Q2I32s2I', 0, 0, pid, 0, b'', 0, 0)[4]
        if name.rstrip(b'\0') == b'VRR_ENABLED':
            return val

def vblank_count(index):
    # pedir "0 vblanks a partir de agora" devolve na hora o contador atual
    tipo = DRM_VBLANK_RELATIVE | ((index << 1) & 0x3E)
    return ioctl(DRM_IOCTL_WAIT_VBLANK, 'IIqq', tipo, 0, 0, 0)[1], time.monotonic()

anterior = {}
fim = time.monotonic() + dur
while time.monotonic() < fim:
    linha = []
    for index, crtc in enumerate(crtcs):
        try:
            seq, t = vblank_count(index)   # CRTC desligada dá erro
        except OSError:
            continue
        hz = ''
        if index in anterior:
            seq0, t0 = anterior[index]
            hz = f'{(seq - seq0) / (t - t0):6.1f} Hz'
        anterior[index] = (seq, t)
        linha.append(f'crtc {crtc} VRR_ENABLED={vrr_enabled(crtc)} {hz}')
    print(time.strftime('%H:%M:%S'), ' | '.join(linha) or 'nenhuma tela ativa', flush=True)
    time.sleep(1)

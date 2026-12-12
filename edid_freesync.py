#!/usr/bin/env python3
# Copia o bloco FreeSync da AMD (que nessa TV fica no bloco 2 do EDID, só
# alcançável via HF-EEODB) para o espaço livre no fim do bloco 1, onde o
# amdgpu procura, e recalcula o checksum.
#
# Os offsets 111 e 47 são do EDID da TCL C6K (contados a partir dos data
# blocks na saída do edid-decode). Os asserts impedem que o script estrague
# o EDID de outra TV: se falharem, ajuste os offsets para o seu EDID.
#
# Uso: python3 edid_freesync.py edid-original.bin edid-freesync.bin
import sys

src = sys.argv[1] if len(sys.argv) > 1 else 'edid-original.bin'
dst = sys.argv[2] if len(sys.argv) > 2 else 'edid-freesync.bin'

d = bytearray(open(src, 'rb').read())
b1 = bytearray(d[128:256])
amd = d[256 + 47 : 256 + 47 + 16]        # bloco AMD dentro do bloco 2
assert amd[1:4] == b'\x1a\x00\x00'       # OUI da AMD
assert b1[111:127] == bytes(16)          # espaço livre no fim do bloco 1
b1[111:127] = amd
b1[2] = 127                              # novo fim da área de data blocks
b1[127] = (-sum(b1[:127])) & 0xff        # checksum
d[128:256] = b1
open(dst, 'wb').write(d)
print(f'{dst} gravado')

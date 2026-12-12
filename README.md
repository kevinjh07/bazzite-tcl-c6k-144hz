# Bazzite numa TV TCL C6K: 4K 144 Hz com VRR

Scripts e configurações do post [Bazzite numa TV TCL C6K: de 120 Hz sem VRR a 4K 144 Hz com VRR](https://www.tabnews.com.br/kevinjh07/bazzite-numa-tv-tcl-c6k-de-120-hz-sem-vrr-a-4k-144-hz-com-vrr-com-um-parametro-de-kernel-que-vinha-desligado), no TabNews. O post explica o diagnóstico e o porquê de cada passo; aqui ficam só os arquivos.

Testado no Bazzite 45.20261207 (imagem `deck`), kernel 7.3.6-ogc4.1, KDE Plasma 6.8.4, Mesa 26.3.1, com uma Radeon RX 9060 XT.

## Resumo da solução

```bash
# HDMI 2.1 (FRL) no amdgpu: some 0x400 ao valor atual de dcfeaturemask (aqui era 0x2)
cat /sys/module/amdgpu/parameters/dcfeaturemask
sudo rpm-ostree kargs --append-if-missing=amdgpu.dcfeaturemask=0x402

# tela preta ao desligar e ligar a TV
sudo rpm-ostree kargs --append-if-missing=amdgpu.runpm=0
```

Para desfazer: `sudo rpm-ostree kargs --delete-if-present=<parâmetro>`. Se a tela ficar preta depois de reiniciar, segure Esc no boot e escolha a implantação anterior no GRUB.

No Game Mode, copie a pasta `config/` para `~/.config/` e reinicie o Game Mode. Na Steam, ligue **Ativar taxa de atualização variável (VRR)** no menu de acesso rápido (botão "...") > Desempenho.

## Arquivos

| Arquivo | O que faz |
| --- | --- |
| `config/gamescope/scripts/tcl.c6k.lua` | Ensina o gamescope a gerar os modos de 60, 120 e 144 Hz da TV. Vai em `~/.config/gamescope/scripts/`. |
| `config/environment.d/gamescope-tv-144hz.conf` | Pede VRR ao gamescope e abre o limite de taxa da Steam até 144 Hz. Vai em `~/.config/environment.d/`. |
| `drm_props.py` | Lista as propriedades dos conectores (inclusive `vrr_capable`) direto do driver, sem root e sem `modetest`/`drm_info`. |
| `vrr_log.py` | A cada segundo, mostra se o VRR está ligado e a frequência real da tela. |
| `edid_freesync.py` | Copia o bloco FreeSync da AMD para onde o `amdgpu` procura. Feito para o EDID da TCL C6K; não é necessário para o VRR funcionar com FRL ligado. |

## Uso dos scripts

Só biblioteca padrão do Python. Troque `card1` e `HDMI-A-1` pelos da sua máquina (`ls /sys/class/drm/`).

```bash
python3 drm_props.py /dev/dri/card1

# roda como serviço de usuário para sobreviver à troca desktop <-> Game Mode
systemd-run --user --unit=vrr-log -p StandardOutput=file:$HOME/vrr-log.txt \
  /usr/bin/python3 $HOME/vrr_log.py 1800

cp /sys/class/drm/card1-HDMI-A-1/edid edid-original.bin
python3 edid_freesync.py edid-original.bin edid-freesync.bin
F=/sys/kernel/debug/dri/1/HDMI-A-1
sudo tee "$F/edid_override" < edid-freesync.bin > /dev/null
echo 1 | sudo tee "$F/trigger_hotplug"
# para voltar: printf reset | sudo tee "$F/edid_override" e trigger_hotplug de novo
```

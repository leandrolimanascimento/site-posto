# -*- coding: utf-8 -*-
"""
Fotos do topo do site (sorteio a cada abertura, conforme a estação).

Regras (Leandro, 05/12/2026): só foto autorizada do banco de parceiros, crédito
"Foto: @perfil", sem texto, marca de terceiros ou cena de pesca.
Estação: todas (pôr do sol, aves, fauna) | seca (maio–out: praias, bancos de areia,
ipê) | cheia (nov–abr: rio cheio, chuva, nublado).

Uso:
  python -I ferramentas/foto_topo.py incluir FOTO.jpg --perfil aruana360 --estacao todas [--simular]
  python -I ferramentas/foto_topo.py remover t05 [--simular]
  python -I ferramentas/foto_topo.py listar
Inclui: reduz para no máximo 1920 px (jpg 78%), salva em img/topo/ com o próximo
número (t/s/c + NN) e acrescenta a linha na lista FOTOS do index.html.
Não publica: depois rodar validar.py, conferir e fazer commit + push com o OK do Leandro.
"""
import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image

SITE = Path(__file__).resolve().parent.parent
HTML = SITE / "index.html"
PASTA = SITE / "img" / "topo"
PREFIXO = {"todas": "t", "seca": "s", "cheia": "c"}
RE_LISTA = re.compile(r"(var FOTOS = \[)(.*?)(\n  \];)", re.S)


def ler():
    html = HTML.read_text(encoding="utf-8")
    m = RE_LISTA.search(html)
    if not m:
        sys.exit("ERRO: lista FOTOS não encontrada no index.html")
    return html, m, json.loads("[" + m.group(2) + "]")


def gravar(html, m, fotos):
    corpo = ",".join("\n    " + json.dumps(f, ensure_ascii=False, separators=(",", ":")) for f in fotos)
    HTML.write_text(html[:m.start(2)] + corpo + html[m.end(2):], encoding="utf-8", newline="\n")


def incluir(a):
    html, m, fotos = ler()
    if a.estacao not in PREFIXO:
        sys.exit("ERRO: estação deve ser todas, seca ou cheia")
    pre = PREFIXO[a.estacao]
    usados = [int(f[0][1:3]) for f in fotos if f[0].startswith(pre)]
    usados += [int(p.stem[1:3]) for p in PASTA.glob(pre + "*.jpg") if p.stem[1:3].isdigit()]
    nome = f"{pre}{max(usados, default=0) + 1:02d}.jpg"
    im = Image.open(a.foto).convert("RGB")
    im.thumbnail((1920, 1920))
    if min(im.size) < 720:
        sys.exit(f"ERRO: foto pequena demais ({im.size[0]}x{im.size[1]}); mínimo 720 px no menor lado")
    perfil = a.perfil.lstrip("@")
    linha = [nome, perfil, a.estacao, im.size[0], im.size[1]]
    print(f"{'[SIMULAR] ' if a.simular else ''}incluir {nome}: @{perfil}, {a.estacao}, {im.size[0]}x{im.size[1]}")
    if a.simular:
        return
    im.save(PASTA / nome, quality=78, optimize=True, progressive=True)
    gravar(html, m, fotos + [linha])


def remover(a):
    html, m, fotos = ler()
    alvo = a.nome if a.nome.endswith(".jpg") else a.nome + ".jpg"
    resto = [f for f in fotos if f[0] != alvo]
    if len(resto) == len(fotos):
        sys.exit(f"ERRO: {alvo} não está na lista")
    print(f"{'[SIMULAR] ' if a.simular else ''}remover {alvo}")
    if a.simular:
        return
    gravar(html, m, resto)
    (PASTA / alvo).unlink(missing_ok=True)


def listar(_):
    _, _, fotos = ler()
    for est in ("todas", "seca", "cheia"):
        grupo = [f for f in fotos if f[2] == est]
        print(f"{est}: {len(grupo)} — " + ", ".join(f"{f[0]} @{f[1]}" for f in grupo))


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
s = p.add_subparsers(dest="cmd", required=True)
i = s.add_parser("incluir"); i.add_argument("foto"); i.add_argument("--perfil", required=True)
i.add_argument("--estacao", required=True); i.add_argument("--simular", action="store_true"); i.set_defaults(f=incluir)
r = s.add_parser("remover"); r.add_argument("nome"); r.add_argument("--simular", action="store_true"); r.set_defaults(f=remover)
s.add_parser("listar").set_defaults(f=listar)
a = p.parse_args()
a.f(a)

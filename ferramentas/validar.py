# -*- coding: utf-8 -*-
"""
Confere o site antes de publicar. Roda aqui (python -I ferramentas/validar.py)
e também no GitHub, sozinho, a cada envio (.github/workflows/conferir.yml).

O que confere:
  - novidades.json: abre sem erro; cada item tem data, título, texto e imagem;
    datas AAAA-MM-DD, hora HH:MM, "ate" não anterior à data; a imagem existe.
  - fotos do topo (lista FOTOS no index.html): arquivo existe, estação válida
    (todas/seca/cheia), crédito preenchido, largura e altura batem com o arquivo,
    nenhum arquivo repetido; avisa arquivo em img/topo/ que ficou fora da lista.
  - CNAME com www.postodopescador.com.br.
Saída: só os problemas e uma linha de resumo. Código de saída 1 se houver erro.
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image

SITE = Path(__file__).resolve().parent.parent
erros, avisos = [], []


def erro(msg):
    erros.append(msg)


def conferir_novidades():
    try:
        dados = json.loads((SITE / "novidades.json").read_text(encoding="utf-8"))
    except Exception as e:
        erro(f"novidades.json não abre: {e}")
        return 0
    itens = dados.get("itens", [])
    for n, i in enumerate(itens, 1):
        nome = f"novidade {n} ({i.get('titulo', 'sem título')})"
        for campo in ("data", "titulo", "texto", "imagem"):
            if not str(i.get(campo, "")).strip():
                erro(f"{nome}: falta '{campo}'")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(i.get("data", ""))):
            erro(f"{nome}: data fora do padrão AAAA-MM-DD")
        if "hora" in i and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(i["hora"])):
            erro(f"{nome}: hora fora do padrão HH:MM")
        if "ate" in i and str(i["ate"]) < str(i.get("data", "")):
            erro(f"{nome}: 'ate' antes da data")
        if i.get("imagem") and not (SITE / i["imagem"]).is_file():
            erro(f"{nome}: imagem não encontrada ({i['imagem']})")
    return len(itens)


def conferir_topo():
    html = (SITE / "index.html").read_text(encoding="utf-8")
    m = re.search(r"var FOTOS = \[(.*?)\n  \];", html, re.S)
    if not m:
        erro("index.html: lista FOTOS não encontrada")
        return 0
    fotos = json.loads("[" + m.group(1) + "]")
    vistos = set()
    for arq, perfil, estacao, w, h in fotos:
        if arq in vistos:
            erro(f"topo {arq}: repetida na lista")
        vistos.add(arq)
        if estacao not in ("todas", "seca", "cheia"):
            erro(f"topo {arq}: estação '{estacao}' inválida")
        if not perfil.strip():
            erro(f"topo {arq}: sem crédito")
        p = SITE / "img" / "topo" / arq
        if not p.is_file():
            erro(f"topo {arq}: arquivo não existe")
            continue
        real = Image.open(p).size
        if real != (w, h):
            erro(f"topo {arq}: lista diz {w}x{h}, arquivo tem {real[0]}x{real[1]}")
        if p.stat().st_size > 900_000:
            avisos.append(f"topo {arq}: {p.stat().st_size // 1000} KB, pesada")
    for p in (SITE / "img" / "topo").glob("*.jpg"):
        if p.name not in vistos:
            avisos.append(f"topo {p.name}: está na pasta mas fora do sorteio")
    return len(fotos)


def conferir_cname():
    c = (SITE / "CNAME").read_text(encoding="utf-8").strip() if (SITE / "CNAME").is_file() else ""
    if c != "www.postodopescador.com.br":
        erro(f"CNAME diferente do esperado: '{c}'")


n_nov = conferir_novidades()
n_topo = conferir_topo()
conferir_cname()
for a in avisos:
    print("AVISO:", a)
for e in erros:
    print("ERRO:", e)
print(f"{'OK' if not erros else 'FALHOU'}: {n_nov} novidades, {n_topo} fotos do topo, "
      f"{len(erros)} erro(s), {len(avisos)} aviso(s)")
sys.exit(1 if erros else 0)

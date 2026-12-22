"""Lê dados/ e gera dados.js, o único arquivo de dados que a página usa.

Uso: python3 scripts/gerar.py
Para atualizar: edite dados/jogos.csv (data, hora, estádio, TV, placar, xG do FotMob) e rode de novo.
"""
import csv
import datetime as dt
import hashlib
import json
import math
import pathlib
import re

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados"

base = json.loads((DADOS / "clubes.json").read_text(encoding="utf-8"))
CLUBES, MODELO = base["clubes"], base["modelo"]
CAL = json.loads((DADOS / "calendario.json").read_text(encoding="utf-8"))
OBJETIVOS = json.loads((DADOS / "objetivos.json").read_text(encoding="utf-8"))
ALERTAS = json.loads((DADOS / "alertas.json").read_text(encoding="utf-8"))
jogos = list(csv.DictReader(open(DADOS / "jogos.csv", encoding="utf-8")))
rodadas = list(csv.DictReader(open(DADOS / "rodadas.csv", encoding="utf-8")))

CLASSICOS = {frozenset(p) for p in [
    ("Flamengo", "Fluminense"), ("Flamengo", "Vasco"), ("Fluminense", "Vasco"),
    ("Corinthians", "Palmeiras"), ("Corinthians", "São Paulo"), ("Corinthians", "Santos"),
    ("Palmeiras", "São Paulo"), ("Palmeiras", "Santos"), ("Santos", "São Paulo"),
    ("Atlético-MG", "Cruzeiro"), ("Athletico-PR", "Coritiba"), ("Bahia", "Vitória")]}
GRANDES = {"Flamengo", "Fluminense", "Vasco", "Corinthians", "Palmeiras", "São Paulo", "Santos",
           "Atlético-MG", "Cruzeiro", "Grêmio"}


def poisson(media, k):
    return math.exp(-media) * media ** k / math.factorial(k)


def pontos_time_medio(adversario, em_casa):
    """Pontos esperados de um time médio da Série A contra o adversário, com o mando do jogo."""
    a = CLUBES[adversario]
    mu, mando = MODELO["mu"], MODELO["mando"]
    pro = math.exp(mu + (mando if em_casa else 0) - a["defesa"])
    contra = math.exp(mu + (0 if em_casa else mando) + a["ataque"])
    vitoria = empate = 0.0
    for i in range(14):
        for j in range(14):
            p = poisson(pro, i) * poisson(contra, j)
            if i > j:
                vitoria += p
            elif i == j:
                empate += p
    return 3 * vitoria + empate


def xpts(xg_pro, xg_contra):
    """Pontos esperados a partir do xG do jogo (Poisson): 3 x chance de vencer + 1 x chance de empatar."""
    p = [(poisson(xg_pro, i), poisson(xg_contra, i)) for i in range(14)]
    vitoria = sum(p[i][0] * p[j][1] for i in range(14) for j in range(i))
    return 3 * vitoria + sum(a * b for a, b in p)


def km(a, b):
    a, b = CLUBES[a], CLUBES[b]
    la, lb = math.radians(a["lat"]), math.radians(b["lat"])
    dla, dlo = lb - la, math.radians(b["lon"] - a["lon"])
    x = math.sin(dla / 2) ** 2 + math.cos(la) * math.cos(lb) * math.sin(dlo / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(x))


# ---- conferências: a tabela tem de fechar antes de ir para o ar
assert len(jogos) == 380, "são 380 jogos"
for o in OBJETIVOS:
    assert o["v"] + o["e"] + o["d"] == 38 and 3 * o["v"] + o["e"] == o["pontos"], f"campanha de {o['nome']} não fecha"
assert len({(j["mandante"], j["visitante"]) for j in jogos}) == 380, "jogo repetido"
for n in range(1, 39):
    em_campo = [t for j in jogos if int(j["rodada"]) == n for t in (j["mandante"], j["visitante"])]
    assert len(em_campo) == 20 and set(em_campo) == set(CLUBES), f"rodada {n} incompleta"

saida_jogos = []
for j in jogos:
    m, v = j["mandante"], j["visitante"]
    item = {"i": int(j["ref"]), "r": int(j["rodada"]), "m": m, "v": v}
    if frozenset((m, v)) in CLASSICOS:
        item["c"] = 1
    if m in GRANDES and v in GRANDES:
        item["g"] = 1
    if CLUBES[m]["uf"] == CLUBES[v]["uf"]:
        item["e"] = 1
    for campo, chave in (("data", "d"), ("hora", "h"), ("estadio", "es"), ("cidade", "ci"), ("tv", "tv")):
        if j[campo].strip():
            item[chave] = j[campo].strip()
    if j["gols_mandante"].strip() and j["gols_visitante"].strip():
        item["gm"], item["gv"] = int(j["gols_mandante"]), int(j["gols_visitante"])
        if j["xg_mandante"].strip() and j["xg_visitante"].strip():
            xm, xv = (float(j[c].replace(",", ".")) for c in ("xg_mandante", "xg_visitante"))
            item.update(xm=xm, xv=xv, pm=round(xpts(xm, xv), 3), pv=round(xpts(xv, xm), 3))
    saida_jogos.append(item)

viagem = {t: round(sum(2 * km(t, j["mandante"]) for j in jogos if j["visitante"] == t)) for t in CLUBES}
clubes = {t: {"s": c["slug"], "uf": c["uf"], "ci": c["cidade"], "copa": c["copa"], "obj": c["objetivo"], "km": viagem[t],
              "pc": round(pontos_time_medio(t, True), 4), "pf": round(pontos_time_medio(t, False), 4)}
          for t, c in CLUBES.items()}
saida = {
    "gerado": dt.date.today().isoformat(),
    "jogos": saida_jogos,
    "rodadas": [{"r": int(x["rodada"]), "b": x["data_base"], "d": x["datas_possiveis"].split()} for x in rodadas],
    "clubes": clubes, "eventos": CAL["eventos"], "faixas": CAL["faixas"], "alertas": ALERTAS, "objetivos": OBJETIVOS,
}
(RAIZ / "dados.js").write_text("const DADOS=" + json.dumps(saida, ensure_ascii=False, separators=(",", ":")) + ";\n",
                               encoding="utf-8")
# O endereço do dados.js muda junto com o conteúdo, para o navegador não misturar a página nova com dados antigos
versao = hashlib.md5((RAIZ / "dados.js").read_bytes()).hexdigest()[:8]
pagina = (RAIZ / "index.html").read_text(encoding="utf-8")
nova, n = re.subn(r'src="dados\.js(\?v=\w+)?"', f'src="dados.js?v={versao}"', pagina)
assert n == 1, "não achei o dados.js na página"
(RAIZ / "index.html").write_text(nova, encoding="utf-8")
print("dados.js gerado:", len(saida_jogos), "jogos,", sum("gm" in x for x in saida_jogos), "com placar,",
      sum("d" in x for x in saida_jogos), "com data confirmada")

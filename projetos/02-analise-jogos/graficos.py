"""
Imagens da análise de jogos (mesmo estilo escuro do SUBTMAXI).
Casa = magenta, fora = dourado, em todos os gráficos.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from mplsoccer import Pitch

from metricas import numero

AUTOR = "Hugo Pinheiro"
BG, PANEL, PANEL2, LINHA = "#0b0920", "#151236", "#1d1948", "#2f2a6b"
TXT, MUTED = "#f5f3ff", "#a9a4d6"
MAGENTA, VIOLETA, ROSA, OURO = "#e040fb", "#8b5cf6", "#ff4fa3", "#ffc83d"
COR = {"casa": MAGENTA, "fora": OURO}
CMAP = LinearSegmentedColormap.from_list("marca", [VIOLETA, MAGENTA, ROSA, OURO])
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": TXT, "axes.edgecolor": LINHA,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.labelcolor": MUTED})
COMPARAR_JOGO = ["Posse de bola (%)", "xG", "Remates", "Remates à baliza", "Grandes oportunidades",
                 "Toques na área adversária", "Passes certos", "Passes no meio-campo adversário",
                 "Duelos ganhos", "Interceções", "Cantos", "Faltas"]
COMPARAR_EPOCA = ["Golos por jogo", "Golos sofridos por jogo", "xG por jogo", "xG sofrido por jogo",
                  "Posse (%)", "Remates à baliza por jogo", "Recuperações no último terço por jogo",
                  "Cruzamentos certos por jogo", "Jogos sem sofrer"]


def _figura(titulo: str, subtitulo: str, inf: dict, tamanho=(12, 10)):
    fig = plt.figure(figsize=tamanho, facecolor=BG)
    faixa = fig.add_axes([0, 0.99, 1, 0.01])
    faixa.imshow(np.linspace(0, 1, 256)[None, :], aspect="auto", cmap=CMAP)
    faixa.axis("off")
    for gx in np.linspace(0.1, 0.9, 4):
        for gy in np.linspace(0.1, 0.85, 5):
            fig.text(gx, gy, AUTOR, rotation=28, fontsize=16, color="white", alpha=0.04, ha="center")
    fig.text(0.04, 0.955, titulo, fontsize=24, fontweight="bold", va="top")
    fig.text(0.04, 0.905, subtitulo, fontsize=12.5, color=MUTED, va="top")
    fig.text(0.04, 0.015, f"Dados: FotMob · {inf['competicao']} · jogo de {inf['data_utc'][:10]}", fontsize=9, color=MUTED)
    fig.text(0.96, 0.015, f"© {AUTOR}", fontsize=10.5, color=MAGENTA, fontweight="bold", ha="right")
    return fig


def _guardar(fig, f: Path) -> str:
    fig.savefig(f, dpi=150, facecolor=BG)
    plt.close(fig)
    return f.name


def _placar(inf: dict) -> str:
    c, f = inf["casa"], inf["fora"]
    return f"{c['nome']} {c['golos']}-{f['golos']} {f['nome']}" if inf["comecou"] else f"{c['nome']} x {f['nome']}"


# ------------------------------------------------------------- jogo disputado
def mapa_remates(d: dict, out: Path) -> str:
    inf, rem = d["info"], d["remates"]
    fig = _figura(_placar(inf), "Mapa de remates · tamanho = xG · preenchido = golo", inf, (13, 10))
    ax = fig.add_axes([0.03, 0.05, 0.94, 0.76])
    Pitch(pitch_type="custom", pitch_length=105, pitch_width=68, pitch_color=PANEL, line_color="#4a439c",
          linewidth=1.4).draw(ax=ax)
    for r in rem:
        if r["autogolo"]:
            continue
        # o FotMob põe todos a atacar para a direita; roda-se a equipa de fora
        x, y = (r["x"], r["y"]) if r["lado"] == "casa" else (105 - r["x"], 68 - r["y"])
        cor = COR[r["lado"]]
        ax.scatter(x, y, s=60 + 1500 * r["xg"], facecolor=cor if r["golo"] else "none", edgecolor=cor,
                   linewidth=1.8, alpha=0.95 if r["golo"] else 0.7, zorder=4 if r["golo"] else 3)
        if r["golo"]:
            ax.annotate(f"{r['apelido']} {r['minuto']}'", (x, y), xytext=(0, 8 + (60 + 1500 * r["xg"]) ** 0.5 / 2),
                        textcoords="offset points", ha="center", fontsize=10.5, fontweight="bold", zorder=5)
    for lado, x in (("fora", 26), ("casa", 79)):
        rs = [r for r in rem if r["lado"] == lado and not r["autogolo"]]
        ax.text(x, 69.3, f"{inf[lado]['nome']} · {len(rs)} remates · {sum(r['xg'] for r in rs):.2f} xG",
                ha="center", fontsize=13, fontweight="bold", color=COR[lado])
    return _guardar(fig, out / "01_remates.png")


def corrida_xg(d: dict, out: Path) -> str:
    inf, rem, mom = d["info"], d["remates"], d["momento"]
    fig = _figura(_placar(inf), "Em cima: xG acumulado e golos · em baixo: quem esteve por cima em cada minuto", inf)
    ax = fig.add_axes([0.08, 0.36 if mom else 0.1, 0.88, 0.47 if mom else 0.73], facecolor=PANEL)
    fim = max([95] + [r["minuto"] + r["desconto"] for r in rem])
    for lado in ("casa", "fora"):
        xs, ys, tot = [0], [0.0], 0.0
        for r in rem:
            if r["lado"] != lado or r["autogolo"]:
                continue
            t = r["minuto"] + r["desconto"]
            tot += r["xg"]
            xs.append(t)
            ys.append(tot)
            if r["golo"]:
                ax.scatter(t, tot, s=130, color=COR[lado], edgecolor=TXT, zorder=5)
                ax.annotate(f"{r['apelido']} {r['minuto']}'", (t, tot), xytext=(-8, 9), ha="right",
                            textcoords="offset points", fontsize=10.5, fontweight="bold")
        ax.step(xs + [fim], ys + [tot], where="post", color=COR[lado], lw=2.8,
                label=f"{inf[lado]['nome']} ({tot:.2f})")
    ax.set_ylabel("xG acumulado")
    ax.legend(facecolor=PANEL2, edgecolor=LINHA, labelcolor=TXT, loc="upper left", fontsize=11)
    ax.margins(y=0.14)
    eixos = [ax]
    if mom:
        am = fig.add_axes([0.08, 0.1, 0.88, 0.2], facecolor=PANEL)
        mi, va = np.array([p["minute"] for p in mom]), np.array([p["value"] for p in mom])
        am.bar(mi, va, width=1, color=np.where(va >= 0, COR["casa"], COR["fora"]))
        am.axhline(0, color=LINHA)
        am.set_yticks([])
        am.set_ylabel("Momento")
        am.set_xlabel("Minuto")
        eixos.append(am)
    else:
        ax.set_xlabel("Minuto")
    for a in eixos:
        a.set_xlim(0, fim)
        a.set_ylim(*((0, a.get_ylim()[1]) if a is ax else a.get_ylim()))
        a.set_xticks(range(0, int(fim) + 1, 15))
        a.axvline(45, color=LINHA, ls="--", lw=1)
        a.spines[["top", "right"]].set_visible(False)
    return _guardar(fig, out / "02_corrida_xg.png")


def _barras(fig, linhas: list[tuple], inf: dict) -> None:
    """linhas = (nome, valor casa, valor fora, texto casa, texto fora); barras a partir do centro."""
    ax = fig.add_axes([0.05, 0.06, 0.9, 0.76])
    ax.axis("off")
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(len(linhas) - 0.3, -1.1)
    for lado, s, ha in (("casa", -1, "right"), ("fora", 1, "left")):
        ax.text(s * 0.04, -0.75, inf[lado]["nome"], ha=ha, fontsize=15, fontweight="bold", color=COR[lado])
    for i, (nome, a, b, ta, tb) in enumerate(linhas):
        tot = max(a, b) or 1
        ax.text(0, i - 0.22, nome, ha="center", fontsize=11.5, color=MUTED)
        for v, s, lado, t, ha in ((a, -1, "casa", ta, "right"), (b, 1, "fora", tb, "left")):
            ax.barh(i + 0.1, s * v / tot, height=0.3, color=COR[lado], alpha=1 if v == tot else 0.5)
            ax.text(s * (v / tot + 0.03), i + 0.1, t, va="center", ha=ha, fontsize=12, fontweight="bold")


def comparacao_jogo(d: dict, out: Path) -> str | None:
    st, inf = d["estatisticas"].get("jogo", {}), d["info"]
    linhas = [(n, numero(st[n][0]) or 0, numero(st[n][1]) or 0, str(st[n][0]), str(st[n][1]))
              for n in COMPARAR_JOGO if n in st]
    if not linhas:
        return None
    fig = _figura(_placar(inf), "Estatísticas do jogo · barra mais forte = valor mais alto", inf, (12, 11))
    _barras(fig, linhas, inf)
    return _guardar(fig, out / "03_comparacao.png")


# ------------------------------------------------------------------ antevisão
def onzes(d: dict, out: Path) -> str | None:
    inf = d["info"]
    if not d["onze_casa"]["titulares"] or not d["onze_fora"]["titulares"]:
        return None
    tipo = "prováveis" if d["onze_casa"]["provavel"] else "confirmados"
    fig = _figura(_placar(inf), f"Onzes {tipo} · número por baixo = nota média nos últimos jogos", inf, (13.5, 10))
    ax = fig.add_axes([0.03, 0.05, 0.94, 0.76])
    Pitch(pitch_type="custom", pitch_length=105, pitch_width=68, pitch_color=PANEL, line_color="#4a439c",
          linewidth=1.4).draw(ax=ax)
    for lado in ("casa", "fora"):
        notas = {j["id"]: j["nota_media"] for j in d[f"forma_{lado}"]["jogadores"]}
        for j in d[f"onze_{lado}"]["titulares"]:
            # x da formação: 0 = direita, 1 = esquerda; y: 0 = baliza própria, 1 = ataque
            px, py = 2 + j["y"] * 53, 68 * j["x"]
            if lado == "fora":
                px, py = 105 - px, 68 - py
            ax.scatter(px, py, s=560, color=COR[lado], edgecolor=BG, lw=2, zorder=3)
            ax.text(px, py, j["numero"] or "", ha="center", va="center", color=BG, fontsize=12,
                    fontweight="bold", zorder=4)
            nota = notas.get(j["id"])
            ax.text(px, py - 3.6, j["apelido"] + (f"\n{nota:.1f}" if nota else ""), ha="center", va="top",
                    fontsize=9.5, zorder=4)
        ax.text(26 if lado == "casa" else 79, 69.3, f"{inf[lado]['nome']} · {d[f'onze_{lado}']['tatica']}",
                ha="center", fontsize=14, fontweight="bold", color=COR[lado])
    return _guardar(fig, out / "01_onzes.png")


def forma_recente(d: dict, out: Path) -> str | None:
    inf = d["info"]
    if not d["forma_casa"]["jogos"] or not d["forma_fora"]["jogos"]:
        return None
    fig = _figura(_placar(inf), "Últimos jogos oficiais · barra cheia = xG criado · contorno = xG permitido", inf)
    topo = max([1] + [v or 0 for la in ("casa", "fora") for j in d[f"forma_{la}"]["jogos"]
                      for v in (j["xg"], j["xg_sofrido"])]) * 1.15
    for k, lado in enumerate(("casa", "fora")):
        ax = fig.add_axes([0.07, 0.52 - 0.41 * k, 0.89, 0.29], facecolor=PANEL)
        js = d[f"forma_{lado}"]["jogos"][::-1]
        for i, j in enumerate(js):
            if j["xg"] is None:
                ax.text(i, topo * 0.1, "sem xG", ha="center", color=MUTED)
            else:
                ax.bar(i - 0.19, j["xg"], 0.34, color=COR[lado])
                ax.bar(i + 0.19, j["xg_sofrido"], 0.34, facecolor="none", edgecolor=TXT, lw=1.5)
                for dx, v in ((-0.19, j["xg"]), (0.19, j["xg_sofrido"])):
                    ax.text(i + dx, v + topo * 0.015, f"{v:.1f}", ha="center", fontsize=10)
        ax.set_xticks(range(len(js)), [f"{j['resultado']} {j['golos']}-{j['sofridos']}\n{j['adversario']} "
                                       f"({'C' if j['casa'] else 'F'})" for j in js], fontsize=10, color=TXT)
        ax.set_ylim(0, topo)
        ax.set_yticks([])
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.set_title(inf[lado]["nome"], color=COR[lado], fontweight="bold", fontsize=14, loc="left")
    return _guardar(fig, out / "02_forma.png")


def comparacao_epoca(d: dict, out: Path) -> str | None:
    inf, a, b = d["info"], d["epoca_casa"], d["epoca_fora"]
    linhas = [(n, a[n]["valor"], b[n]["valor"], *(f"{e[n]['valor']:g}  ({e[n]['posicao_liga']}º)" for e in (a, b)))
              for n in COMPARAR_EPOCA if n in a and n in b]
    if not linhas:
        return None
    ligas = [(d[f"classificacao_{la}"] or {}).get("liga") for la in ("casa", "fora")]
    nota = "entre parênteses: lugar na liga" + ("" if ligas[0] == ligas[1] else " de cada um (ligas diferentes!)")
    fig = _figura(_placar(inf), f"Época na liga · {nota}", inf, (12, 10))
    _barras(fig, linhas, inf)
    return _guardar(fig, out / "03_comparacao_epoca.png")


def gerar(d: dict, out: Path) -> list[str]:
    if d["info"]["comecou"]:
        feitos = ([mapa_remates(d, out), corrida_xg(d, out)] if d["remates"] else []) + [comparacao_jogo(d, out)]
    else:
        feitos = [onzes(d, out), forma_recente(d, out), comparacao_epoca(d, out)]
    return [f for f in feitos if f]

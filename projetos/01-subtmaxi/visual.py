"""
SUBTMAXI - visuais para LinkedIn (tema escuro, fotos dos jogadores, marca de água).
Usado por subtmaxi.py. As fotos e emblemas vêm do FotMob (dados/fotos, dados/emblemas).
"""
import unicodedata
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, to_rgba
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle
from mplsoccer import Pitch, Radar
from PIL import Image, ImageDraw

AUTOR = "Hugo Pinheiro"
BASE = Path(__file__).parent
FOTOS, EMBLEMAS = BASE / "dados" / "fotos", BASE / "dados" / "emblemas"

# ---- paleta (inspirada no FM26: navy/roxo profundo + magenta/violeta vibrantes)
BG, PANEL, PANEL2, LINHA = "#0b0920", "#151236", "#1d1948", "#2f2a6b"
TXT, MUTED = "#f5f3ff", "#a9a4d6"
MAGENTA, VIOLETA, ROSA, OURO = "#e040fb", "#8b5cf6", "#ff4fa3", "#ffc83d"
VERDE_SCP, VERDE = "#00b36b", "#39e07a"
CMAP = LinearSegmentedColormap.from_list("subtmaxi", [VIOLETA, MAGENTA, ROSA, OURO])
TITULO, CORPO = "Segoe UI", "Segoe UI"
plt.rcParams.update({"font.family": CORPO, "text.color": TXT, "axes.edgecolor": LINHA})

CLUBE_ID = {"Sporting CP": 9768, "Club Brugge": 8342, "AZ Alkmaar": 10229, "Salzburg": 10013,
            "Lorient": 8689, "Union SG": 7978, "Famalicão": 1634, "Bahia": 7877,
            "FC Utrecht": 9908, "Young Boys": 10192, "Gent": 9991, "PSV Eindhoven": 8640}


# ------------------------------------------------------------------ helpers
def slug(nome: str) -> str:
    s = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode()
    return s.lower().replace(" ", "_")


def foto(nome: str, anel: str = MAGENTA, px: int = 240, borda: int = 10) -> np.ndarray:
    """Foto do jogador recortada em círculo, com anel colorido e fundo do painel."""
    f = FOTOS / f"{slug(nome)}.png"
    img = Image.open(f).convert("RGBA") if f.exists() else Image.new("RGBA", (192, 192), PANEL2)
    interior = px - 2 * borda
    fundo = Image.new("RGBA", (interior, interior), PANEL2)
    img = img.resize((interior, interior), Image.LANCZOS)
    fundo.alpha_composite(img)
    mask = Image.new("L", (interior, interior), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, interior - 1, interior - 1), fill=255)
    out = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse((0, 0, px - 1, px - 1), fill=tuple(int(c * 255) for c in to_rgba(anel)))
    out.paste(fundo, (borda, borda), mask)
    return np.asarray(out)


def emblema(clube: str, px: int = 64) -> np.ndarray | None:
    f = EMBLEMAS / f"{CLUBE_ID.get(clube, 0)}.png"
    if not f.exists():
        return None
    img = Image.open(f).convert("RGBA")
    img.thumbnail((px, px), Image.LANCZOS)
    return np.asarray(img)


def colar(ax, arr, x, y, tamanho_pts, z=5):
    """Cola uma imagem centrada em (x, y) com tamanho em pontos."""
    if arr is None:
        return
    ab = AnnotationBbox(OffsetImage(arr, zoom=tamanho_pts / arr.shape[1]), (x, y),
                        frameon=False, zorder=z, box_alignment=(0.5, 0.5))
    ax.add_artist(ab)


def marca_agua(fig, fonte_dados: str):
    """Texto diagonal repetido + assinatura no rodapé."""
    for gx in np.linspace(0.08, 0.92, 4):
        for gy in np.linspace(0.06, 0.94, 6):
            fig.text(gx, gy, AUTOR, rotation=28, fontsize=17, color="white", alpha=0.045,
                     ha="center", va="center", fontfamily=TITULO, fontweight="bold", zorder=0)
    fig.text(0.985, 0.012, f"© {AUTOR}  ·  SUBTMAXI", ha="right", va="bottom",
             fontsize=11, color=MAGENTA, fontfamily=TITULO, fontweight="bold")
    fig.text(0.015, 0.012, fonte_dados, ha="left", va="bottom", fontsize=9, color=MUTED)


def faixa_titulo(fig, titulo, subtitulo, y=0.965):
    ax = fig.add_axes([0, y - 0.004, 1, 0.006])
    ax.imshow(np.linspace(0, 1, 256)[None, :], aspect="auto", cmap=CMAP)
    ax.axis("off")
    fig.text(0.04, y - 0.03, titulo, fontsize=30, fontweight="bold", fontfamily=TITULO,
             color=TXT, va="top")
    fig.text(0.04, y - 0.075, subtitulo, fontsize=13, color=MUTED, va="top")


def guardar(fig, caminho: Path):
    caminho.unlink(missing_ok=True)
    fig.savefig(caminho, dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)


# ------------------------------------------------------------- 1) capa top 10
def capa(df, rank, ref_nome, data, out: Path):
    W, H = 1080, 1350
    fig = plt.figure(figsize=(W / 100, H / 100), facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    marca_agua(fig, f"Dados: FotMob · {data} · época 2026/27 · valores por 90'")

    # cabeçalho
    ax.imshow(np.linspace(0, 1, 256)[None, :], extent=(0, W, 10, 0), aspect="auto", cmap=CMAP)
    ax.text(48, 62, "SUBTMAXI", fontsize=15, color=MAGENTA, fontfamily=TITULO, fontweight="bold")
    ax.text(48, 118, "Quem substitui Maxi Araújo?", fontsize=36, fontweight="bold",
            fontfamily=TITULO, color=TXT)
    ax.text(48, 158, "Top 10 laterais/alas esquerdos realistas para o Sporting CP",
            fontsize=14, color=MUTED)

    # cartão do Maxi
    ref = df[df["jogador"] == ref_nome].iloc[0]
    ax.add_patch(FancyBboxPatch((40, 190), W - 80, 150, boxstyle="round,pad=0,rounding_size=22",
                                fc=PANEL2, ec=VERDE_SCP, lw=2.5))
    colar(ax, foto(ref_nome, VERDE_SCP), 125, 265, 92)
    colar(ax, emblema(ref.clube, 80), W - 105, 265, 46)
    ax.text(200, 238, "REFERÊNCIA", fontsize=11, color=VERDE_SCP, fontweight="bold", fontfamily=TITULO)
    ax.text(200, 280, ref_nome, fontsize=26, fontweight="bold", fontfamily=TITULO)
    ax.text(200, 315, f"Sporting CP · {ref.idade} anos · canhoto · {ref.valor_m:.0f} M€",
            fontsize=12.5, color=MUTED)
    kpis = [("xA/90", ref.xa_p90), ("Toques área/90", ref.toques_area_p90),
            ("Dribles/90", ref.conducao_dribles_p90), ("Nota", ref.nota_fotmob)]
    for i, (k, v) in enumerate(kpis):
        x = 610 + i * 100
        ax.text(x, 262, f"{v:.2f}" if k != "Nota" else f"{v:.2f}", fontsize=17, fontweight="bold",
                ha="center", fontfamily=TITULO)
        ax.text(x, 290, k, fontsize=8.5, color=MUTED, ha="center")

    # lista
    ax.text(48, 382, "#", fontsize=11, color=MUTED)
    ax.text(200, 382, "JOGADOR", fontsize=11, color=MUTED, fontfamily=TITULO)
    for j, lab in enumerate(["SEMEL.", "QUALID.", "VIAB."]):
        ax.text(663 + j * 82, 382, lab, fontsize=11, color=MUTED, fontfamily=TITULO, ha="center")
    ax.text(W - 60, 382, "SCORE", fontsize=11, color=MUTED, ha="right", fontfamily=TITULO)
    smin, smax = rank["score"].min() - 5, rank["score"].max()
    y0, h = 400, 88
    for i, (_, r) in enumerate(rank.iterrows()):
        y = y0 + i * h
        cor = CMAP((r.score - smin) / (smax - smin))
        ax.add_patch(FancyBboxPatch((40, y + 6), W - 80, h - 12, boxstyle="round,pad=0,rounding_size=16",
                                    fc=PANEL if i % 2 else PANEL2, ec=LINHA, lw=1))
        ax.add_patch(Rectangle((40, y + 14), 6, h - 28, fc=cor, ec="none"))
        ax.text(78, y + h / 2 + 2, str(i + 1), fontsize=24, fontweight="bold", ha="center",
                va="center", fontfamily=TITULO, color=cor)
        colar(ax, foto(r.jogador, cor), 140, y + h / 2, 52)
        ax.text(188, y + h / 2 - 8, r.jogador, fontsize=17, fontweight="bold", fontfamily=TITULO, va="center")
        colar(ax, emblema(r.clube, 48), 198, y + h / 2 + 20, 13)
        ax.text(212, y + h / 2 + 21, f"{r.clube} · {r.liga} · {r.idade}a · {r.valor_m:.0f} M€",
                fontsize=10.5, color=MUTED, va="center")
        for j, k in enumerate(["semelhanca", "qualidade", "viabilidade"]):
            ax.text(663 + j * 82, y + h / 2 + 2, f"{r[k]:.0f}", fontsize=13, ha="center", va="center",
                    color=TXT if k != "viabilidade" else MUTED)
        # barra do score
        ax.add_patch(FancyBboxPatch((W - 170, y + h / 2 + 12), 110, 7, boxstyle="round,pad=0,rounding_size=3",
                                    fc=LINHA, ec="none"))
        ax.add_patch(FancyBboxPatch((W - 170, y + h / 2 + 12), 110 * r.score / 100, 7,
                                    boxstyle="round,pad=0,rounding_size=3", fc=cor, ec="none"))
        ax.text(W - 60, y + h / 2 - 4, f"{r.score:.0f}", fontsize=24, fontweight="bold", ha="right",
                va="center", fontfamily=TITULO, color=cor)
    ax.text(48, 1300, "Score = 45% semelhança de estilo + 35% qualidade (ajustada à liga) + 20% viabilidade",
            fontsize=10.5, color=MUTED)
    guardar(fig, out / "01_capa_top10.png")


# ------------------------------------------------------------ 2) mapa (relvado)
def mapa(df, rank, ref_nome, data, out: Path):
    pitch = Pitch(pitch_type="opta", pitch_color=BG, line_color="#3a3480", stripe=True,
                  stripe_color="#100d2c", line_zorder=1, linewidth=1.6)
    fig, ax = pitch.draw(figsize=(19.2, 14.4))
    fig.set_facecolor(BG)
    ax.set_position([0.02, 0.04, 0.96, 0.80])          # espaço para o título em cima
    ax.set_anchor("S")
    faixa_titulo(fig, "Rede de semelhança · substitutos de Maxi Araújo",
                 "Espessura da ligação = semelhança de estilo  ·  cor = score final  ·  #1 no topo, sentido horário")
    marca_agua(fig, f"Dados: FotMob · {data} · métricas por 90'")
    cx, cy, n = 50, 50, len(rank)
    smin, smax = rank["score"].min() - 5, rank["score"].max()
    for i, (_, r) in enumerate(rank.iterrows()):
        ang = np.pi / 2 - 2 * np.pi * i / n
        x, y = cx + 37 * np.cos(ang), cy + 31 * np.sin(ang)
        cor = CMAP((r.score - smin) / (smax - smin))
        lw = 1.5 + 9 * (r.semelhanca / 100) ** 1.5
        for mult, a in [(4, 0.06), (2.2, 0.14), (1, 0.85)]:           # efeito "glow"
            ax.plot([cx, x], [cy, y], color=cor, lw=lw * mult, alpha=a, zorder=2,
                    solid_capstyle="round")
        colar(ax, foto(r.jogador, cor), x, y, 74, z=6)
        ax.scatter(x - 3.4, y + 5.0, s=520, color=cor, edgecolors=BG, linewidths=2.5, zorder=7)
        ax.text(x - 3.4, y + 5.0, str(i + 1), ha="center", va="center", fontsize=12,
                fontweight="bold", color=BG, zorder=8, fontfamily=TITULO)
        sub = f"{r.clube} · {r.idade}a · {r.valor_m:.0f} M€   |   score {r.score:.0f}"
        if y >= cy:   # nós de cima: texto por cima da foto (subtítulo junto à foto)
            ax.text(x, y + 8.4, sub, ha="center", va="bottom", fontsize=10.5, color=MUTED, zorder=8)
            ax.text(x, y + 11.6, r.jogador, ha="center", va="bottom", fontsize=14,
                    fontweight="bold", fontfamily=TITULO, zorder=8)
        else:         # nós de baixo: texto por baixo da foto
            ax.text(x, y - 8.4, r.jogador, ha="center", va="top", fontsize=14,
                    fontweight="bold", fontfamily=TITULO, zorder=8)
            ax.text(x, y - 11.8, sub, ha="center", va="top", fontsize=10.5, color=MUTED, zorder=8)
    colar(ax, foto(ref_nome, VERDE_SCP, borda=14), cx, cy, 120, z=9)
    ax.text(cx, cy - 9.5, "MAXI ARAÚJO", ha="center", va="top", fontsize=16, fontweight="bold",
            fontfamily=TITULO, color=TXT, zorder=9,
            bbox=dict(boxstyle="round,pad=0.45,rounding_size=0.8", fc=VERDE_SCP, ec="none"))
    guardar(fig, out / "02_mapa_substitutos.png")


# -------------------------------------------------------------- 3) radares
def radar(df, nome, pos, ref_nome, atributos, data, out: Path):
    fig = plt.figure(figsize=(10.8, 13.5), facecolor=BG)
    marca_agua(fig, f"Dados: FotMob · {data} · atributos estilo FM (1-20) estimados a partir das estatísticas")
    faixa_titulo(fig, f"#{pos}  {nome}", "Comparação de atributos (estilo FM) com Maxi Araújo")
    a = df.set_index("jogador")
    r, m = a.loc[nome], a.loc[ref_nome]

    # cabeçalho com fotos
    axh = fig.add_axes([0, 0.70, 1, 0.16]); axh.set_xlim(0, 100); axh.set_ylim(0, 30); axh.axis("off")
    colar(axh, foto(ref_nome, VERDE_SCP), 14, 15, 95)
    colar(axh, foto(nome, MAGENTA), 86, 15, 95)
    colar(axh, emblema(m.clube, 96), 20.5, 6, 30, z=7)
    colar(axh, emblema(r.clube, 96), 92.5, 6, 30, z=7)
    axh.text(27, 19, ref_nome, fontsize=19, fontweight="bold", fontfamily=TITULO, color=VERDE_SCP)
    axh.text(27, 12, f"{m.clube} · {m.idade}a · {m.valor_m:.0f} M€", fontsize=11, color=MUTED)
    axh.text(73, 19, nome, fontsize=19, fontweight="bold", fontfamily=TITULO, color=MAGENTA, ha="right")
    axh.text(73, 12, f"{r.clube} · {r.idade}a · {r.valor_m:.0f} M€", fontsize=11, color=MUTED, ha="right")
    axh.text(50, 15, "vs", fontsize=22, color=MUTED, ha="center", va="center", fontfamily=TITULO)

    rd = Radar(atributos, [1] * len(atributos), [20] * len(atributos), round_int=[True] * len(atributos),
               num_rings=4, ring_width=1, center_circle_radius=1)
    ax = fig.add_axes([0.1, 0.17, 0.8, 0.52])
    rd.setup_axis(ax=ax, facecolor=BG)
    rd.draw_circles(ax=ax, facecolor=PANEL2, edgecolor=LINHA, lw=1.2)
    rd.draw_radar_compare(m[atributos].values, r[atributos].values, ax=ax,
                          kwargs_radar={"facecolor": VERDE_SCP, "alpha": 0.55, "edgecolor": VERDE, "lw": 2},
                          kwargs_compare={"facecolor": MAGENTA, "alpha": 0.5, "edgecolor": "#f5a3ff", "lw": 2})
    rd.draw_range_labels(ax=ax, fontsize=9, color=MUTED)
    rd.draw_param_labels(ax=ax, fontsize=13, color=TXT, fontfamily=TITULO)

    # rodapé com os 4 números do modelo
    axf = fig.add_axes([0.06, 0.05, 0.88, 0.1]); axf.set_xlim(0, 4); axf.set_ylim(0, 1); axf.axis("off")
    for i, (k, lab) in enumerate([("score", "SCORE"), ("semelhanca", "SEMELHANÇA"),
                                  ("qualidade", "QUALIDADE"), ("viabilidade", "VIABILIDADE")]):
        axf.add_patch(FancyBboxPatch((i + 0.06, 0.05), 0.88, 0.9, boxstyle="round,pad=0,rounding_size=0.08",
                                     fc=PANEL2, ec=MAGENTA if k == "score" else LINHA, lw=2 if k == "score" else 1))
        axf.text(i + 0.5, 0.58, f"{r[k]:.0f}", fontsize=30, fontweight="bold", ha="center", va="center",
                 fontfamily=TITULO, color=MAGENTA if k == "score" else TXT)
        axf.text(i + 0.5, 0.22, lab, fontsize=10.5, ha="center", va="center", color=MUTED, fontfamily=TITULO)
    guardar(fig, out / f"03_radar_{pos}_{slug(nome)}.png")


def gerar_tudo(df, rank, ref_nome, atributos, data, out: Path):
    capa(df, rank, ref_nome, data, out)
    mapa(df, rank, ref_nome, data, out)
    for i, nome in enumerate(rank["jogador"].head(3), start=1):
        radar(df, nome, i, ref_nome, atributos, data, out)

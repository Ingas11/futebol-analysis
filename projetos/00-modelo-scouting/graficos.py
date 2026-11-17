"""
PASSO 3 - Visualizar: ranking em barras + radares (referência vs. candidatos).
Corre depois de scouting.py (ou este script chama-o automaticamente).
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from mplsoccer import Radar

import scouting as sc

ROTULOS = {
    "golos_p90": "Golos", "xg_p90": "xG", "assist_p90": "Assist.", "xa_p90": "xA",
    "cruzamentos_certos_p90": "Cruzamentos\ncertos", "passes_progressivos_p90": "Passes\nprogressivos",
    "conducoes_progressivas_p90": "Conduções\nprogressivas", "dribles_sucesso_p90": "Dribles\nc/ sucesso",
    "toques_area_p90": "Toques na\nárea", "desarmes_intercecoes_p90": "Desarmes +\ninterceções",
    "duelos_def_ganhos_pct": "Duelos def.\nganhos %", "recuperacoes_campo_adv_p90": "Recuperações\ncampo adv.",
}
COR_REF, COR_CAND = "#1b8a5a", "#e07b39"   # verde Sporting vs. laranja


def percentis(df: pd.DataFrame) -> pd.DataFrame:
    """Percentil de cada métrica vs. todos os laterais/alas esq. com minutos suficientes."""
    base = df[df["posicao"].isin(sc.FILTROS["posicoes"])
              & (df["minutos"] >= sc.FILTROS["minutos_min"])]
    base = pd.concat([base, df[df["jogador"] == sc.REFERENCIA]]).drop_duplicates("jogador")
    pct = base[list(sc.PESOS)].rank(pct=True) * 100
    pct.index = base["jogador"]
    return pct.round(0)


def grafico_ranking(ranking: pd.DataFrame, pasta: Path) -> None:
    top = ranking.head(sc.TOP_N).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(top["jogador"] + " (" + top["liga"] + ")", top["score"], color=COR_CAND)
    for y, (s, q, t) in enumerate(zip(top["semelhanca"], top["qualidade"], top["score"])):
        ax.text(t + 0.5, y, f"{t:.0f}  (sem. {s:.0f} | qual. {q:.0f})", va="center", fontsize=9)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Score final (0–100)")
    ax.set_title(f"Top {sc.TOP_N} substitutos para {sc.REFERENCIA}", loc="left", fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(pasta / "ranking_top10.png", dpi=150)
    plt.close(fig)


def grafico_radar(pct: pd.DataFrame, candidato: str, pasta: Path) -> None:
    params = [ROTULOS[m] for m in sc.PESOS]
    radar = Radar(params, [0] * len(params), [100] * len(params),
                  round_int=[True] * len(params), num_rings=4,
                  ring_width=1, center_circle_radius=1)
    fig, ax = radar.setup_axis(figsize=(8, 8))
    radar.draw_circles(ax=ax, facecolor="#f2f2f2", edgecolor="#cccccc")
    radar.draw_radar_compare(
        pct.loc[sc.REFERENCIA].values, pct.loc[candidato].values, ax=ax,
        kwargs_radar={"facecolor": COR_REF, "alpha": 0.55},
        kwargs_compare={"facecolor": COR_CAND, "alpha": 0.55},
    )
    radar.draw_range_labels(ax=ax, fontsize=8, color="#888888")
    radar.draw_param_labels(ax=ax, fontsize=10)
    fig.text(0.05, 0.96, sc.REFERENCIA, color=COR_REF, fontsize=16, fontweight="bold")
    fig.text(0.95, 0.96, candidato, color=COR_CAND, fontsize=16, fontweight="bold", ha="right")
    fig.text(0.5, 0.02, "Percentis vs. laterais/alas esquerdos (≥ %d min)" % sc.FILTROS["minutos_min"],
             ha="center", fontsize=9, color="#666666")
    nome = candidato.lower().replace(" ", "_")
    fig.savefig(pasta / f"radar_{nome}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    pasta = Path("output")
    pasta.mkdir(exist_ok=True)
    ranking = sc.main()
    df = pd.read_csv(sc.FICHEIRO, encoding="utf-8-sig")
    pct = percentis(df)

    grafico_ranking(ranking, pasta)
    for nome in ranking["jogador"].head(3):
        grafico_radar(pct, nome, pasta)
    print("\nGráficos guardados em output/")


if __name__ == "__main__":
    main()

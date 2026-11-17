"""
SUBTMAXI - Substitutos para Maxi Araújo (Sporting CP)
=====================================================
Dados: FotMob, recolhidos a 17/11/2026 (época 2026/27 de liga; Bahia = Série A 2026).
Corre:  python subtmaxi.py

Gera em output/:
  - SUBTMAXI_base_dados_FM.xlsx  -> base de dados estilo Football Manager (atributos 1-20)
  - SUBTMAXI_ranking.csv
  - 01_capa_top10.png            -> imagem principal para o LinkedIn (top 10 com fotos)
  - 02_mapa_substitutos.png      -> rede no relvado (Maxi ao centro, ligações = semelhança)
  - 03_radar_<n>_<jogador>.png   -> Maxi vs. top 3
  (visuais em visual.py; versão web em gerar_html.py)
Autor: Hugo Pinheiro
"""
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

BASE = Path(__file__).parent
DADOS = BASE / "dados" / "fotmob_2026-11-17.csv"
OUT = BASE / "output"
REF = "Maxi Araújo"
DATA_RECOLHA = "17/11/2026"
MIN_MINUTOS = 400

# Força relativa das ligas (para não comparar Suíça com Ligue 1 "a seco").
# Estimativa própria, ajustável.
COEF_LIGA = {"França": 1.00, "Liga Portugal": 0.97, "Países Baixos": 0.95,
             "Bélgica": 0.92, "Brasil": 0.92, "Áustria": 0.86, "Suíça": 0.84}

# Métricas por 90' que definem o PERFIL (estilo) do Maxi, com peso
PERFIL = {
    "conducao_dribles_p90": 1.4, "toques_area_p90": 1.4, "ocasioes_criadas_p90": 1.2,
    "xa_p90": 1.1, "xg_p90": 1.0, "remates_p90": 0.8, "cruzamentos_certos_p90": 0.8,
    "desarmes_p90": 1.0, "intercecoes_p90": 0.7, "recuperacoes_p90": 0.8,
    "recup_ultimo_terco_p90": 0.8, "duelos_pct": 0.7, "aereos_pct": 0.5,
}

# Atributos estilo FM -> métricas que os alimentam (sinal -1 = menos é melhor)
ATRIBUTOS = {
    "Cruzamento":        [("cruzamentos_certos_p90", 1), ("cruzamentos_pct", 1)],
    "Drible":            [("conducao_dribles_p90", 1), ("dribles_pct", 1)],
    "Passe":             [("passe_pct", 1), ("passes_longos_p90", 1)],
    "Visão":             [("ocasioes_criadas_p90", 1), ("xa_p90", 1)],
    "Finalização":       [("xg_p90", 1), ("golos_p90", 1)],
    "Movimentação":      [("toques_area_p90", 1), ("remates_p90", 1)],
    "Desarme":           [("desarmes_p90", 1)],
    "Antecipação":       [("intercecoes_p90", 1)],
    "Marcação":          [("duelos_pct", 1), ("driblado_p90", -1)],
    "Cabeceamento":      [("aereos_pct", 1)],
    "Índice Trabalho":   [("recuperacoes_p90", 1), ("recup_ultimo_terco_p90", 1)],
}
# Peso de cada atributo na QUALIDADE para o papel do Maxi (lateral/ala muito ofensivo)
PESO_ATRIB = {"Cruzamento": 1.0, "Drible": 1.3, "Passe": 0.8, "Visão": 1.3,
              "Finalização": 0.9, "Movimentação": 1.3, "Desarme": 1.0, "Antecipação": 0.8,
              "Marcação": 0.9, "Cabeceamento": 0.4, "Índice Trabalho": 1.0}

PESO_FINAL = {"semelhanca": 0.45, "qualidade": 0.35, "viabilidade": 0.20}
VERDE, LARANJA = "#1b8a5a", "#e07b39"


# --------------------------------------------------------------------- dados
def carregar() -> pd.DataFrame:
    df = pd.read_csv(DADOS, encoding="utf-8")
    df["cruzamentos_pct"] = df["cruzamentos_pct"].fillna(0)
    m90 = df["minutos"] / 90
    for col in ["golos", "assist", "xg", "xa", "remates", "ocasioes_criadas",
                "cruzamentos_certos", "toques_area", "desarmes", "intercecoes",
                "recuperacoes", "recup_ultimo_terco", "driblado", "passes_longos_certos"]:
        nome = "passes_longos_p90" if col == "passes_longos_certos" else f"{col}_p90"
        df[nome] = df[col] / m90
    df["conducao_dribles_p90"] = df["dribles_certos"] / m90
    df["coef_liga"] = df["liga"].map(COEF_LIGA).fillna(0.85)
    return df[df["minutos"] >= MIN_MINUTOS].reset_index(drop=True)


def zscore(s: pd.Series) -> pd.Series:
    sd = s.std(ddof=0)
    return (s - s.mean()) / (sd if sd else 1)


# ------------------------------------------------------------------ cálculos
def atributos_fm(df: pd.DataFrame) -> pd.DataFrame:
    """Atributos 1-20: z-score no grupo, ajustado à força da liga, centrado em 12."""
    for attr, comps in ATRIBUTOS.items():
        z = sum(sinal * zscore(df[m]) for m, sinal in comps) / len(comps)
        ajuste = (df["coef_liga"] - 0.92) * 10           # +-~1 ponto pela liga
        df[attr] = np.clip(np.round(12 + 3 * z + ajuste), 1, 20).astype(int)
    return df


def scores(df: pd.DataFrame) -> pd.DataFrame:
    ref = df[df["jogador"] == REF].iloc[0]

    # 1) SEMELHANÇA de estilo (distância ponderada em z-scores ao Maxi)
    w = np.array(list(PERFIL.values()))
    z = pd.DataFrame({m: zscore(df[m]) for m in PERFIL})
    dist = np.sqrt(((z - z.loc[ref.name]) ** 2 * w).sum(axis=1) / w.sum())
    pe = np.where(df["pe"] == ref["pe"], 1.0, 0.9)                  # Maxi é canhoto
    df["semelhanca"] = (100 * np.exp(-0.9 * dist) * pe).round(1)

    # 2) QUALIDADE para o papel (atributos ponderados + nota FotMob), ajustada à liga
    wa = pd.Series(PESO_ATRIB)
    media_attr = (df[wa.index] * wa).sum(axis=1) / wa.sum()          # 1..20
    nota = (df["nota_fotmob"] - 6.0) / 2.0 * 20                      # 6.0->0, 8.0->20
    df["qualidade"] = (((0.7 * media_attr + 0.3 * nota) / 20 * 100) * df["coef_liga"]).clip(0, 100).round(1)

    # 3) VIABILIDADE (transferência realista para o Sporting)
    def viab(r):
        v = 100.0
        v -= max(0, r.valor_m - 8) * 2.5                              # caro -> menos viável
        if not 21 <= r.idade <= 25:                                   # idade ideal 21-25
            v -= 15 if r.idade in (20, 26) else 30
        v -= 10 if r.minutos < 700 else 0                             # amostra pequena
        return max(0, v)
    df["viabilidade"] = df.apply(viab, axis=1).round(1)

    df["score"] = sum(df[k] * p for k, p in PESO_FINAL.items()).round(1)

    # Estilo FM: habilidade atual / potencial em estrelas (0.5-5)
    df["HA_estrelas"] = (np.clip(df["qualidade"] / 20, 0.5, 5) * 2).round() / 2
    bonus = df["idade"].map(lambda a: 1.5 if a <= 21 else 1.0 if a <= 23 else 0.5 if a <= 25 else 0)
    df["PA_estrelas"] = np.clip(df["HA_estrelas"] + bonus, 0.5, 5)
    return df


def estrelas(x: float) -> str:
    return "★" * int(x) + ("½" if x % 1 else "")


# ------------------------------------------------------------------- excel
def exportar_excel(df: pd.DataFrame, rank: pd.DataFrame) -> Path:
    attrs = list(ATRIBUTOS)
    cols_rank = (["#", "jogador", "clube", "liga", "nacionalidade", "idade", "pe", "posicoes",
                  "valor_m", "contrato_ate", "minutos", "HA", "PA"] + attrs +
                 ["semelhanca", "qualidade", "viabilidade", "score"])
    tab = rank.copy()
    tab.insert(0, "#", range(1, len(tab) + 1))
    tab["HA"], tab["PA"] = tab["HA_estrelas"].map(estrelas), tab["PA_estrelas"].map(estrelas)
    ref = df[df["jogador"] == REF].copy()
    ref.insert(0, "#", "REF")
    ref["HA"], ref["PA"] = ref["HA_estrelas"].map(estrelas), ref["PA_estrelas"].map(estrelas)

    p90 = [c for c in df.columns if c.endswith("_p90")] + ["dribles_pct", "cruzamentos_pct",
                                                           "duelos_pct", "aereos_pct", "passe_pct", "nota_fotmob"]
    metodo = pd.DataFrame({"Item": [
        "Fonte", "Data de recolha", "Âmbito", "Filtro", "Semelhança", "Qualidade",
        "Viabilidade", "Score final", "Atributos 1-20", "HA / PA", "Excluídos"],
        "Descrição": [
        "FotMob (perfis de jogador; links na folha 'Dados brutos').",
        DATA_RECOLHA,
        "Totais de liga 2026/27 (Bahia: Série A 2026), convertidos para valores por 90 minutos.",
        f"Mínimo {MIN_MINUTOS} minutos; laterais/alas esquerdos; clubes/ligas de onde o Sporting costuma comprar.",
        "Distância ponderada (z-scores) ao perfil por 90' do Maxi: conduções/dribles, toques na área, ocasiões, xA, xG, cruzamentos, desarmes, recuperações...",
        "Média ponderada dos atributos para o papel do Maxi (70%) + nota FotMob (30%), x coeficiente da liga.",
        "Penaliza valor de mercado > 8 M€, idade fora de 21-25 e amostra < 700 minutos.",
        "45% semelhança + 35% qualidade + 20% viabilidade.",
        "Estilo FM: z-score dentro do grupo, centrado em 12, ajustado à força da liga. São relativos a ESTE grupo, não aos valores oficiais do FM.",
        "Estimativa em estrelas: HA = qualidade atual; PA = HA + bónus de idade.",
        "Mats Rots (Hoffenheim), Kaiki (Como), Hadjam (Brighton), Methalie (Sunderland): já mudaram de clube. "
        "Jordan Bos (lesionado), Yaimar Medina / Javi López / Gabri Martínez (poucos minutos). Moncef Zekri: já é do Sporting.",
    ]})

    f = OUT / "SUBTMAXI_base_dados_FM.xlsx"
    metodo.loc[len(metodo)] = ["Autor", "© Hugo Pinheiro · SUBTMAXI"]
    with pd.ExcelWriter(f, engine="openpyxl") as xw:
        pd.concat([ref, tab])[cols_rank].to_excel(xw, sheet_name="Top 10 (FM)", index=False)
        df.sort_values("score", ascending=False)[["jogador", "clube"] + p90].round(2).to_excel(
            xw, sheet_name="Estatísticas p90", index=False)
        pd.read_csv(DADOS).to_excel(xw, sheet_name="Dados brutos", index=False)
        metodo.to_excel(xw, sheet_name="Metodologia", index=False)

    # formatação estilo FM
    wb = load_workbook(f)
    cab = PatternFill("solid", fgColor="1D1948")
    for ws in wb.worksheets:
        ws.oddFooter.right.text = "© Hugo Pinheiro · SUBTMAXI"
        ws.oddHeader.left.text = "SUBTMAXI · Hugo Pinheiro"
        for c in ws[1]:
            c.font, c.fill = Font(bold=True, color="FFFFFF"), cab
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for col in ws.columns:
            largura = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max(8, largura + 2), 60)
        ws.freeze_panes = "C2"
    ws = wb["Top 10 (FM)"]
    ws.row_dimensions[1].height = 30
    for c in ws[2]:
        c.font = Font(bold=True, color=VERDE[1:])
    idx = [i + 1 for i, h in enumerate(cols_rank) if h in attrs]
    for row in ws.iter_rows(min_row=2):
        for i in idx:
            cel = row[i - 1]
            v = cel.value
            cor = "C0392B" if v <= 7 else "E67E22" if v <= 10 else "F1C40F" if v <= 13 else "7DCE82" if v <= 16 else "1E8449"
            cel.fill = PatternFill("solid", fgColor=cor)
            cel.font = Font(bold=True, color="FFFFFF" if v <= 10 or v > 16 else "000000")
            cel.alignment = Alignment(horizontal="center")
    ws2 = wb["Metodologia"]
    ws2.column_dimensions["B"].width = 120
    for row in ws2.iter_rows(min_row=2):
        row[1].alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(f)
    return f


def main() -> None:
    OUT.mkdir(exist_ok=True)
    df = scores(atributos_fm(carregar()))
    rank = df[df["jogador"] != REF].sort_values("score", ascending=False).head(10)

    rank.to_csv(OUT / "SUBTMAXI_ranking.csv", index=False, encoding="utf-8-sig")
    f = exportar_excel(df, rank)
    import visual
    visual.gerar_tudo(df, rank, REF, list(ATRIBUTOS), DATA_RECOLHA, OUT)

    cols = ["jogador", "clube", "idade", "valor_m", "semelhanca", "qualidade", "viabilidade", "score"]
    print(rank[cols].to_string(index=False))
    print(f"\nBase de dados: {f}")


if __name__ == "__main__":
    main()

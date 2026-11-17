"""
PASSO 2 - Encontrar substitutos para um jogador de referência.

Lógica:
  1. Filtrar candidatos (posição, minutos, idade, valor).
  2. Calcular percentis de cada métrica dentro do grupo filtrado.
  3. SEMELHANÇA: distância ponderada entre o perfil do candidato e o da referência
     (z-scores) -> "joga parecido?"
  4. QUALIDADE: média ponderada dos percentis -> "é bom nestas coisas?"
  5. SCORE FINAL = mistura das duas.
"""
from pathlib import Path

import numpy as np
import pandas as pd

# ----------------------------- CONFIGURAÇÃO -----------------------------
FICHEIRO = "dados/jogadores.csv"
REFERENCIA = "Maxi Araújo"

FILTROS = dict(
    posicoes=["DE", "ALE", "EE"],
    minutos_min=900,
    idade_max=26,
    valor_max_m=20.0,   # orçamento (milhões €)
)

# Peso de cada métrica no perfil (mais alto = mais importante para o papel do Maxi)
PESOS = {
    "conducoes_progressivas_p90": 1.5,
    "passes_progressivos_p90":    1.2,
    "cruzamentos_certos_p90":     1.2,
    "dribles_sucesso_p90":        1.2,
    "xa_p90":                     1.0,
    "toques_area_p90":            1.0,
    "xg_p90":                     0.8,
    "desarmes_intercecoes_p90":   1.0,
    "duelos_def_ganhos_pct":      0.8,
    "recuperacoes_campo_adv_p90": 1.0,
    "golos_p90":                  0.4,  # resultados (golos/assist) pesam pouco: muita variância
    "assist_p90":                 0.4,
}

PESO_SEMELHANCA = 0.6   # 60% "joga parecido", 40% "qualidade"
TOP_N = 10
# ------------------------------------------------------------------------


def carregar(ficheiro: str) -> pd.DataFrame:
    df = pd.read_csv(ficheiro, encoding="utf-8-sig")
    if "dados" in df.columns and (df["dados"] == "EXEMPLO").any():
        print("⚠️  ATENÇÃO: estás a usar dados de EXEMPLO (fictícios). Substitui por dados reais.\n")
    em_falta = [m for m in PESOS if m not in df.columns]
    if em_falta:
        raise ValueError(f"Colunas em falta no CSV: {em_falta}")
    return df


def filtrar(df: pd.DataFrame, ref_nome: str) -> tuple[pd.Series, pd.DataFrame]:
    ref = df.loc[df["jogador"] == ref_nome]
    if ref.empty:
        raise ValueError(f"Jogador de referência '{ref_nome}' não está no CSV.")
    ref = ref.iloc[0]

    f = FILTROS
    cand = df[
        (df["jogador"] != ref_nome)
        & df["posicao"].isin(f["posicoes"])
        & (df["minutos"] >= f["minutos_min"])
        & (df["idade"] <= f["idade_max"])
        & (df["valor_mercado_m"] <= f["valor_max_m"])
    ].copy()
    print(f"Candidatos após filtros: {len(cand)} de {len(df) - 1}")
    return ref, cand


def calcular_scores(ref: pd.Series, cand: pd.DataFrame) -> pd.DataFrame:
    metricas = list(PESOS)
    w = np.array([PESOS[m] for m in metricas])

    # grupo de comparação = candidatos + referência
    grupo = pd.concat([cand, ref.to_frame().T], ignore_index=True)
    grupo[metricas] = grupo[metricas].astype(float)

    # z-scores (quantos desvios-padrão acima/abaixo da média do grupo)
    media, desvio = grupo[metricas].mean(), grupo[metricas].std(ddof=0).replace(0, 1)
    z_cand = (cand[metricas].astype(float) - media) / desvio
    z_ref = (ref[metricas].astype(float) - media) / desvio

    # SEMELHANÇA: distância euclidiana ponderada -> 0..100
    dist = np.sqrt((((z_cand - z_ref) ** 2) * w).sum(axis=1) / w.sum())
    cand["semelhanca"] = (100 * np.exp(-dist)).round(1)

    # QUALIDADE: média ponderada dos percentis (0..100)
    pct = grupo[metricas].rank(pct=True) * 100
    pct_cand = pct.iloc[: len(cand)].set_index(cand.index)
    cand["qualidade"] = ((pct_cand * w).sum(axis=1) / w.sum()).round(1)

    cand["score"] = (PESO_SEMELHANCA * cand["semelhanca"]
                     + (1 - PESO_SEMELHANCA) * cand["qualidade"]).round(1)
    return cand.sort_values("score", ascending=False)


def main() -> pd.DataFrame:
    df = carregar(FICHEIRO)
    ref, cand = filtrar(df, REFERENCIA)
    ranking = calcular_scores(ref, cand)

    Path("output").mkdir(exist_ok=True)
    ranking.to_csv("output/ranking_substitutos.csv", index=False, encoding="utf-8-sig")

    cols = ["jogador", "clube", "liga", "idade", "posicao", "minutos",
            "valor_mercado_m", "semelhanca", "qualidade", "score"]
    print(f"\nTOP {TOP_N} substitutos para {REFERENCIA}:\n")
    print(ranking[cols].head(TOP_N).to_string(index=False))
    print("\nRanking completo em output/ranking_substitutos.csv")
    return ranking


if __name__ == "__main__":
    main()

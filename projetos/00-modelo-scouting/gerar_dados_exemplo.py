"""
PASSO 1 - Dados de EXEMPLO.

Gera dados/jogadores.csv com jogadores FICTÍCIOS só para testar o pipeline.
Os números do Maxi Araújo aqui também são APROXIMADOS/ILUSTRATIVOS.
Quando tiveres dados reais (FBref, Wyscout, SofaScore, etc.), substitui
o ficheiro mantendo os mesmos nomes de colunas e deixa de correr este script.
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

# Métricas por 90 minutos (as que melhor descrevem um lateral/ala esquerdo ofensivo)
METRICAS = [
    "golos_p90", "xg_p90", "assist_p90", "xa_p90",
    "cruzamentos_certos_p90", "passes_progressivos_p90",
    "conducoes_progressivas_p90", "dribles_sucesso_p90", "toques_area_p90",
    "desarmes_intercecoes_p90", "duelos_def_ganhos_pct", "recuperacoes_campo_adv_p90",
]

# Perfil de referência (valores ilustrativos de um lateral/ala esq. muito ofensivo)
REF = dict(golos_p90=0.18, xg_p90=0.15, assist_p90=0.20, xa_p90=0.18,
           cruzamentos_certos_p90=1.4, passes_progressivos_p90=4.8,
           conducoes_progressivas_p90=3.6, dribles_sucesso_p90=1.6,
           toques_area_p90=3.2, desarmes_intercecoes_p90=2.6,
           duelos_def_ganhos_pct=60.0, recuperacoes_campo_adv_p90=2.4)

LIGAS = ["Bélgica", "Países Baixos", "Brasil", "Argentina", "Uruguai", "Áustria",
         "Suíça", "Dinamarca", "França", "Espanha", "Itália", "Portugal", "MLS"]
POSICOES = ["DE", "ALE", "EE"]  # Defesa Esq., Ala Esq., Extremo Esq.

linhas = [dict(jogador="Maxi Araújo", clube="Sporting CP", liga="Portugal",
               idade=26, pe="Esquerdo", posicao="ALE", minutos=2400,
               valor_mercado_m=25.0, dados="EXEMPLO", **REF)]

for i in range(40):
    # cada candidato é uma "variação" do perfil + ruído; uns mais defensivos, outros mais ofensivos
    estilo = rng.normal(0, 0.25)
    nivel = rng.uniform(0.6, 1.25)
    linha = {}
    for m, v in REF.items():
        ofensiva = m not in ("desarmes_intercecoes_p90", "duelos_def_ganhos_pct")
        fator = nivel * (1 + (estilo if ofensiva else -estilo)) * rng.normal(1, 0.15)
        if m == "duelos_def_ganhos_pct":
            linha[m] = round(float(np.clip(v * rng.normal(1, 0.08), 40, 80)), 1)
        else:
            linha[m] = round(max(0.0, v * fator), 2)
    linhas.append(dict(
        jogador=f"Jogador {i + 1:02d}",
        clube=f"Clube {chr(65 + i % 26)}",
        liga=rng.choice(LIGAS),
        idade=int(rng.integers(19, 31)),
        pe=rng.choice(["Esquerdo", "Esquerdo", "Esquerdo", "Direito"]),
        posicao=rng.choice(POSICOES, p=[0.45, 0.35, 0.20]),
        minutos=int(rng.integers(400, 3100)),
        valor_mercado_m=round(float(rng.uniform(1, 30)), 1),
        dados="EXEMPLO",
        **linha,
    ))

df = pd.DataFrame(linhas)
Path("dados").mkdir(exist_ok=True)
df.to_csv("dados/jogadores.csv", index=False, encoding="utf-8-sig")
print(f"Criado dados/jogadores.csv com {len(df)} jogadores (FICTÍCIOS).")

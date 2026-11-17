# SUBTMAXI · Quem substitui Maxi Araújo?

> Modelo de scouting para encontrar **substitutos realistas** para Maxi Araújo (Sporting CP), um lateral/ala esquerdo muito ofensivo, caso seja vendido.
> Dados FotMob recolhidos a **17/11/2026** (época 2026/27).

<p align="center">
  <img src="output/01_capa_top10.png" width="420" alt="Top 10 substitutos">
  <img src="output/03_radar_1_mateo_chavez.png" width="420" alt="Radar Maxi Araújo vs Mateo Chávez">
</p>

## O problema

O Maxi Araújo não é um lateral comum. Por 90 minutos faz **4,1 toques na área adversária**, **1,3 dribles certos** e **0,22 xA**: é meio lateral, meio extremo. Substituí-lo exige encontrar este **perfil**, não apenas "um lateral esquerdo", e a um **preço que o Sporting possa pagar**.

## Método

1. **Recolha**: perfis FotMob de 12 laterais/alas esquerdos (11 candidatos + Maxi), em ligas de onde o Sporting costuma comprar (Portugal, Países Baixos, Bélgica, França, Áustria, Suíça, Brasil). Totais de liga convertidos para **valores por 90 minutos**; mínimo de 400 minutos.
2. **Atributos estilo Football Manager (1–20)**: 11 atributos (Cruzamento, Drible, Passe, Visão, Finalização, Movimentação, Desarme, Antecipação, Marcação, Cabeceamento, Índice de Trabalho), calculados com z-scores dentro do grupo e ajustados à força da liga.
3. **Score final (0–100)**:

| Componente | Peso | O que mede |
|---|---|---|
| Semelhança | 45% | Distância ponderada ao perfil do Maxi em 13 métricas por 90' (10% de penalização para destros) |
| Qualidade | 35% | Atributos importantes para o papel (70%) + nota FotMob (30%), × coeficiente da liga |
| Viabilidade | 20% | Valor de mercado (> 8 M€ penaliza), idade (ideal 21–25), amostra (< 700 min penaliza) |

## Resultado: top 10

| # | Jogador | Clube | Idade | Valor | Semelh. | Qualid. | Viab. | **Score** |
|---|---|---|---|---|---|---|---|---|
| 1 | Mateo Chávez | AZ Alkmaar | 22 | 10 M€ | 44 | 63 | 95 | **61** |
| 2 | Guilherme Smith | Union SG | 23 | 4 M€ | 42 | 58 | 100 | **59** |
| 3 | Frans Krätzig | Salzburg | 23 | 2 M€ | 41 | 62 | 90 | **58** |
| 4 | Arsène Kouassi | Lorient | 22 | 16 M€ | 37 | 67 | 80 | **56** |
| 5 | Tiago Araújo | Gent | 25 | 4 M€ | 32 | 61 | 100 | **56** |
| 6 | Arthur Zagré | FC Utrecht | 25 | 2 M€ | 34 | 46 | 100 | **52** |
| 7 | Mauro Júnior | PSV | 27 | 19 M€ | 36 | 68 | 42 | **48** |
| 8 | Joaquin Seys | Club Brugge | 21 | 24 M€ | 28 | 61 | 60 | **46** |
| 9 | Luciano Juba | Bahia | 27 | 17 M€ | 35 | 58 | 48 | **46** |
| 10 | Pedro Bondo | Famalicão | 22 | 2 M€ | 19 | 48 | 100 | **45** |

**Conclusão:** nenhum candidato é um "Maxi 2.0". O perfil é raro, e isso explica o seu valor (39 M€). **Mateo Chávez** é o mais próximo: mais toques na área (4,5/90) e mais xA (0,31/90) do que o Maxi, e o melhor a desarmar do grupo.

**Excluídos:** Mats Rots, Kaiki, Hadjam e Methalie (mudaram de clube no verão), Jordan Bos (lesionado), Medina, Javi López e Gabri Martínez (poucos minutos), Moncef Zekri (já é do Sporting).

## Visuais

| Rede de semelhança no relvado |
|---|
| ![Mapa](output/02_mapa_substitutos.png) |

- [`output/SUBTMAXI.html`](output/SUBTMAXI.html): base de dados interativa (descarrega e abre no browser)
- [`output/SUBTMAXI_base_dados_FM.xlsx`](output/SUBTMAXI_base_dados_FM.xlsx): base de dados em Excel
- [`dados/fotmob_2026-11-17.csv`](dados/fotmob_2026-11-17.csv): dados brutos com o link FotMob de cada jogador

## Correr

```bash
pip install -r ../../requirements.txt
python descarregar_imagens.py
python subtmaxi.py
python gerar_html.py
```

Os pesos, os filtros e os coeficientes das ligas estão no topo de `subtmaxi.py`; as cores e a marca de água no topo de `visual.py`.

## Limitações

- Amostra de ~10 jogos por jogador (início de época); Krätzig tem só 426 minutos.
- Alguns totais do FotMob podem incluir outras competições.
- Coeficientes de liga e atributos "estilo FM" são estimativas próprias.
- Valores de mercado: FotMob (não Transfermarkt).

---
<sub>© Hugo Pinheiro · Dados, fotos e emblemas: FotMob e respetivos clubes.</sub>

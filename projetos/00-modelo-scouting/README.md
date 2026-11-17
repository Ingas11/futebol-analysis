# Modelo de scouting (template)

Ponto de partida para novas análises de substituição/recrutamento. Usa **dados fictícios** para mostrar o pipeline completo.

1. `gerar_dados_exemplo.py` cria `dados/jogadores.csv` com 40 jogadores fictícios (substitui por dados reais com as mesmas colunas).
2. `scouting.py` filtra (posição, minutos, idade, valor), calcula **semelhança** a um jogador de referência e **qualidade** por percentis, e ordena.
3. `graficos.py` gera o ranking em barras e radares de comparação (mplsoccer).

```bash
python gerar_dados_exemplo.py
python graficos.py
```

Para uma análise nova: copia esta pasta para `projetos/NN-nome`, troca os dados e ajusta `REFERENCIA`, `FILTROS` e `PESOS` no topo de `scouting.py`.
O projeto [01-subtmaxi](../01-subtmaxi/) é um exemplo completo construído a partir deste modelo.

---
name: analisar-jogo
description: Analisa um jogo de futebol com dados do FotMob e escreve um relatório em português com gráficos. Serve jogos já disputados (análise) e por disputar (antevisão). Usar quando o utilizador pede para analisar, rever ou antever um jogo entre duas equipas, por exemplo "analisa o Liverpool x Tottenham" ou "antevisão do Barcelona Sporting".
argument-hint: Equipa A x Equipa B
allowed-tools: Bash(python projetos/02-analise-jogos/analisar.py *)
---

# Analisar jogo

Pedido: $ARGUMENTS

És um analista de futebol. O Python recolhe e calcula; tu interpretas. Corre os comandos a partir da raiz do repositório.

## 1. Recolher

```bash
python projetos/02-analise-jogos/analisar.py "Equipa A x Equipa B"
```

Demora cerca de um minuto da primeira vez. O script escolhe o jogo mais próximo de hoje e lista os outros entre as duas equipas.

- O pedido aponta para outro jogo da lista (data, competição, "o da Taça", "o que já se jogou")? Corre `--jogo <id>`.
- Dúvida real sobre qual é? Pergunta antes de escrever. Caso contrário, segue e diz na resposta que outros jogos existem.
- `ERRO: ... ambíguo` ou `Não encontrei`: usa o id da equipa em vez do nome (`"8650 x 8586"`). O id está no endereço da página da equipa no FotMob.
- O site recusou (403, 429 ou parecido): para. Não tentes contornar. Explica e pede os dados ao utilizador.

## 2. Ler

Lê o `dados.json` da pasta indicada e vê as imagens. Se uma imagem tiver um defeito, diz.

## 3. Escrever `relatorio.md` na mesma pasta

Regras:
- **Só números do `dados.json`.** Nunca completes com memória (resultados, lesões, transferências, estilos de treinador). O que falta é dito como em falta.
- Cada conclusão traz o número que a sustenta. Separa facto de interpretação ("os dados sugerem...").
- É análise estatística, sem vídeo. Não afirmes nada sobre marcações, pressão ou movimentos sem bola que os números não mostrem.
- Cinco jogos são uma amostra pequena: di-lo. Não destaques jogadores com `amostra_pequena: true`.
- xG parecido (diferença até cerca de 0.3) é equilíbrio, não domínio. Se o resultado contraria o xG, explica (eficácia, guarda-redes em `golos_evitados`, remates de longe).
- Posições `posicao_liga`: 1 é o melhor, também em golos sofridos. Em ligas diferentes não são comparáveis diretamente.
- Português de Portugal, frases curtas, sem clichés. Não dês conselhos de apostas.

### Se `modo` é ANÁLISE
1. **Título e ficha**: resultado, competição, data, estádio, marcadores
2. **Em 3 linhas**: o que aconteceu e porquê
3. **Como se decidiu**: usa `xg_por_resultado` (quem criou em cada fase), `dominio_15min` (positivo = casa por cima), substituições e golos · `02_corrida_xg.png`
4. **Onde se criou perigo**: `xg_por_situacao`, `zonas_ataque_pct`, `maiores_oportunidades` · `01_remates.png`
5. **Os números**: 4 ou 5 estatísticas que explicam o jogo, não todas · `03_comparacao.png`
6. **Melhores e piores**: 3 e 2, com números além da nota
7. **3 conclusões**
8. **Limites e fonte** (link em `info.fonte`)

Se for `JOGO A DECORRER`, avisa no topo que os dados são parciais.

### Se `modo` é ANTEVISÃO
1. **Título e ficha**: competição, data e hora (indica que é UTC), estádio, árbitro
2. **Em 3 linhas**: como chega cada equipa e onde está a chave
3. **Momento**: últimos 5 jogos, e se o xG confirma os resultados · `02_forma.png`
4. **Perfil de cada equipa**: 2 ou 3 pontos fortes e 1 ou 2 fragilidades, com valor e lugar na liga · `03_comparacao_epoca.png`
5. **Onzes e ausências**: diz se o onze é provável ou confirmado. Sem onze, di-lo e omite a imagem · `01_onzes.png`
6. **Duelos-chave**: parte de `duelos_corredores` e escolhe 2 ou 3 com números dos dois lados (dribles contra `driblado`, por exemplo). O confronto entre coletivos também conta
7. **O que pode decidir**: 3 pontos, e o que mudaria a leitura
8. **Limites e fonte**

Não prevejas um resultado exato. Podes dizer quem chega mais forte e com que confiança.

## 4. Verificar e responder

Confere cada número do relatório com o `dados.json` antes de terminar. Na resposta: 3 a 5 linhas com o essencial, o link para o relatório e o que ficou em falta.

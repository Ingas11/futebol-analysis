# /analisar-jogo: desenho

**Objetivo:** escrever `/analisar-jogo Liverpool x Tottenham` no Claude Code e receber um relatório em português com gráficos. Serve jogos já disputados (análise) e por disputar (antevisão).

**Fora do âmbito:** vídeo, apostas, `/analisar-jogador` (fase seguinte).

## Abordagens
1. **Skill do Claude Code + scripts Python (escolhida):** o Python recolhe e calcula, o Claude interpreta. Sem custos de API à parte, e os números são reproduzíveis.
2. Só instruções, com o Claude a ler páginas: mais simples, mas com risco de números mal lidos.
3. Aplicação própria com a API do Claude: mais trabalho e custo, sem vantagem para um só utilizador.

## Regras
- Fonte: páginas públicas do FotMob (`/teams`, `/match`, `/leagues`). O `robots.txt` proíbe `/api/`, por isso não se usa. 1 s entre pedidos, com cache local. Se o site recusar, o script para e avisa; não se contorna o bloqueio.
- O relatório só usa números de `dados.json`. O que falta é dito como em falta.
- Forma recente = últimos 5 jogos oficiais (sem amigáveis). Jogadores com menos de 180 minutos nesses jogos não são destacados.
- Se as equipas se defrontam mais de uma vez, usa-se o jogo mais próximo de hoje e mostram-se os outros.

## Peças (`projetos/02-analise-jogos/`)
| Ficheiro | Faz |
|---|---|
| `fotmob.py` | Descarrega páginas, guarda cache, encontra equipas e jogos |
| `metricas.py` | Transforma as páginas em números (sem rede, testado) |
| `graficos.py` | Imagens no estilo do SUBTMAXI |
| `analisar.py` | Comando que junta tudo em `jogos/<data>-<equipas>/` |
| `.claude/skills/analisar-jogo/SKILL.md` | Instruções do analista |

## Plano
1. `metricas.py` com testes
2. `fotmob.py`
3. `graficos.py`
4. `analisar.py`
5. Skill
6. Correr os dois modos com jogos reais e rever imagens e relatório

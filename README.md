# ⚽ Análise Desportiva · Hugo Pinheiro

Projetos de **scouting e análise de dados no futebol**, feitos em Python.
Cada projeto parte de uma pergunta concreta de recrutamento e responde-lhe com dados, um modelo transparente e visuais prontos a partilhar.

![SUBTMAXI - top 10 substitutos para Maxi Araújo](projetos/01-subtmaxi/output/01_capa_top10.png)

## Projetos

| # | Projeto | Pergunta | Destaques |
|---|---|---|---|
| 02 | [**Análise de jogos**](projetos/02-analise-jogos/) | Como se decidiu, ou pode decidir, um jogo? | Agente no Claude Code (`/analisar-jogo`) · xG, momento e mapa de remates · antevisões com duelos-chave |
| 01 | [**SUBTMAXI**](projetos/01-subtmaxi/) | Quem pode substituir Maxi Araújo no Sporting CP? | Modelo de semelhança + qualidade + viabilidade · base de dados estilo Football Manager · rede no relvado · radares |
| 00 | [Modelo de scouting](projetos/00-modelo-scouting/) | Ponto de partida reutilizável para novas análises | Pipeline com dados de exemplo: filtros → percentis → semelhança → ranking → radar |

## Competências demonstradas

- **Recolha e limpeza de dados**: estatísticas de jogadores (FotMob), normalização por 90 minutos
- **Modelação**: z-scores, distância ponderada, percentis, ajuste pela força da liga
- **Visualização**: matplotlib + [mplsoccer](https://mplsoccer.readthedocs.io/) (relvados, radares), design para redes sociais
- **Entrega**: Excel formatado, página web interativa autónoma, imagens para LinkedIn

## Como correr

```bash
git clone https://github.com/Ingas11/analise-desportiva.git
cd analise-desportiva
pip install -r requirements.txt

cd projetos/01-subtmaxi
python descarregar_imagens.py   # fotos e emblemas (uma vez)
python subtmaxi.py              # análise, Excel e imagens
python gerar_html.py            # página web interativa
```

## Estrutura

```
analise-desportiva/
├── projetos/
│   ├── 00-modelo-scouting/   # modelo genérico com dados fictícios
│   ├── 02-analise-jogos/     # agente que analisa jogos (/analisar-jogo)
│   └── 01-subtmaxi/          # substitutos para Maxi Araújo
│       ├── dados/            # CSV recolhido do FotMob
│       ├── output/           # imagens, Excel, HTML, ranking
│       ├── subtmaxi.py       # modelo e base de dados
│       ├── visual.py         # visuais (tema escuro, fotos, marca de água)
│       └── gerar_html.py     # versão web
├── requirements.txt
└── LICENSE
```

## Contacto

**Hugo Pinheiro** · LinkedIn: *(adiciona aqui o link do teu perfil)*

---
<sub>Código sob licença MIT. Dados, fotos e emblemas: FotMob e respetivos clubes. Atributos "estilo FM" são estimativas próprias, não valores oficiais do Football Manager.</sub>

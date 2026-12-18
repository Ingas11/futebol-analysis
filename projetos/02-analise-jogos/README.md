# Análise de jogos

Agente que analisa um jogo de futebol: o Python recolhe os dados e faz as contas, o Claude interpreta e escreve o relatório.

## Usar

No Claude Code, aberto na raiz do repositório:

```text
/analisar-jogo Liverpool x Tottenham
```

- **Jogo já disputado:** como se decidiu, onde se criou perigo, melhores e piores.
- **Jogo por disputar:** momento das equipas, pontos fortes e fracos, onzes prováveis, duelos-chave.

O resultado fica em `jogos/<data>-<equipas>/`: `relatorio.md`, `dados.json` e as imagens. Exemplo: [Liverpool x Tottenham](jogos/2026-12-19-liverpool-tottenham-hotspur-antevisao/relatorio.md).

## Só os dados e os gráficos, sem o Claude

```bash
python analisar.py "Liverpool x Tottenham"            # o jogo mais próximo de hoje
python analisar.py "Liverpool x Tottenham" --listar   # ver os jogos entre as duas equipas
python analisar.py --jogo 6099335                     # um jogo concreto
python -m unittest discover -s tests                  # testes
```

## Ajustar

| Quero mudar | Onde |
|---|---|
| Secções e tom do relatório | `.claude/skills/analisar-jogo/SKILL.md` |
| Ligas em que se procura pelo nome, alcunhas | topo de `fotmob.py` |
| Cores e estatísticas dos gráficos | topo de `graficos.py` |
| Número de jogos da forma recente | `N_FORMA` em `analisar.py` |

## Limitações

- Só estatística, sem vídeo.
- Depende das páginas públicas do FotMob: se o site mudar ou recusar o acesso, o script avisa e para.
- Equipas fora das ligas listadas (e seleções) procuram-se pelo id do FotMob.

---
<sub>© Hugo Pinheiro · Dados: FotMob.</sub>

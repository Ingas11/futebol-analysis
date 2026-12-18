"""
Recolhe e calcula tudo o que é preciso para analisar um jogo.

    python analisar.py "Liverpool x Tottenham"            # o jogo mais próximo de hoje
    python analisar.py "Liverpool x Tottenham" --listar   # só mostra os jogos entre as duas equipas
    python analisar.py --jogo 6099335                     # um jogo concreto (id do FotMob)

Cria jogos/<data>-<casa>-<fora>/ com dados.json e as imagens. O relatório é escrito pelo
Claude a partir do dados.json (comando /analisar-jogo).
"""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import fotmob
import graficos
import metricas

BASE = Path(__file__).parent
N_FORMA = 5


def json_legivel(o, nivel=0) -> str:
    """JSON com uma linha por registo: fácil de ler e de comparar no git."""
    simples = not isinstance(o, (dict, list)) or not any(
        isinstance(v, (dict, list)) and v for v in (o.values() if isinstance(o, dict) else o))
    if simples:
        return json.dumps(o, ensure_ascii=False)
    esp = " " * (nivel + 1)
    if isinstance(o, dict):
        return "{\n" + ",\n".join(f"{esp}{json.dumps(k, ensure_ascii=False)}: {json_legivel(v, nivel + 1)}"
                                  for k, v in o.items()) + "\n" + " " * nivel + "}"
    return "[\n" + ",\n".join(esp + json_legivel(v, nivel + 1) for v in o) + "\n" + " " * nivel + "]"


def encontrar(texto: str, listar: bool) -> int | None:
    partes = re.split(r"\s+(?:x|vs?\.?|-|–|contra)\s+", texto.strip(), flags=re.I)
    if len(partes) != 2:
        raise fotmob.ErroDados(f"Não percebi as equipas em '{texto}'. Escreve: Equipa A x Equipa B")
    a, b = (fotmob.procurar_equipa(p) for p in partes)
    jogos = fotmob.jogos_entre(a, b)
    if not jogos:
        raise fotmob.ErroDados("Estas equipas não têm jogos entre si no calendário desta época.")
    escolhido = fotmob.mais_proximo(jogos)
    print("Jogos entre as duas equipas esta época:")
    for j in jogos:
        s = j["status"]
        print(f"  {'->' if j is escolhido else '  '} id {j['id']} · {s['utcTime'][:16]} UTC · {j['tournament']['name']} · "
              f"{j['home']['name']} {s.get('scoreStr') or 'x'} {j['away']['name']}")
    return None if listar else int(escolhido["id"])


def antevisao(pagina: dict) -> dict:
    i = metricas.info(pagina)
    d = {"info": i, "onze_casa": metricas.onze(pagina, "casa"), "onze_fora": metricas.onze(pagina, "fora")}
    d["duelos_corredores"] = metricas.duelos(d["onze_casa"], d["onze_fora"])
    d["confrontos_diretos"] = metricas.confrontos(pagina)
    for lado in ("casa", "fora"):
        eid = i[lado]["id"]
        eq = fotmob.equipa(eid)
        cl = d[f"classificacao_{lado}"] = metricas.classificacao(eq.get("table"), eid)
        ep = d[f"epoca_{lado}"] = metricas.epoca(eq)
        for total, media in (("xG (total)", "xG por jogo"), ("xG sofrido (total)", "xG sofrido por jogo")):
            if cl and cl["jogos"] and total in ep:
                ep[media] = {"valor": round(ep[total]["valor"] / cl["jogos"], 2),
                             "posicao_liga": ep[total]["posicao_liga"]}
        ultimos = metricas.ultimos_jogos(eq, N_FORMA, antes=i["data_utc"])
        print(f"  a ler os últimos {len(ultimos)} jogos: {i[lado]['nome']}")
        d[f"forma_{lado}"] = metricas.forma([fotmob.jogo(j["id"]) for j in ultimos], eid)
    return d


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    ap = argparse.ArgumentParser(description="Recolhe e calcula os dados de um jogo")
    ap.add_argument("equipas", nargs="?", help='"Equipa A x Equipa B" (nomes ou ids do FotMob)')
    ap.add_argument("--jogo", type=int, help="id do jogo no FotMob")
    ap.add_argument("--listar", action="store_true", help="só listar os jogos entre as equipas")
    a = ap.parse_args()
    if not a.equipas and not a.jogo:
        ap.error("indica as equipas ou --jogo")
    try:
        jogo_id = a.jogo or encontrar(a.equipas, a.listar)
        if jogo_id is None:
            return 0
        pagina = fotmob.jogo(jogo_id)
        i = metricas.info(pagina)
        d = metricas.jogo_completo(pagina) if i["comecou"] else antevisao(pagina)
    except fotmob.ErroDados as e:
        print(f"ERRO: {e}")
        return 1

    nome = fotmob.simples(f"{i['data_utc'][:10]}-{i['casa']['nome']}-{i['fora']['nome']}")
    out = BASE / "jogos" / re.sub(r"[^a-z0-9]+", "-", nome)
    if not i["comecou"]:                     # a antevisão não é apagada quando o jogo acabar
        out = out.with_name(out.name + "-antevisao")
    out.mkdir(parents=True, exist_ok=True)
    imagens = graficos.gerar(d, out)
    modo = "ANTEVISÃO" if not i["comecou"] else "ANÁLISE" if i["terminado"] else "JOGO A DECORRER (dados parciais)"
    d = {"modo": modo, "recolhido_em": datetime.now(timezone.utc).isoformat(timespec="minutes"), **d}
    for pesado in ("remates", "momento"):    # já estão nos gráficos e nos resumos
        d.pop(pesado, None)
    (out / "dados.json").write_text(json_legivel(d), encoding="utf-8")
    print(f"\n{modo}: {i['casa']['nome']} x {i['fora']['nome']} · {i['competicao']} · {i['data_utc'][:16]} UTC")
    print(f"Pasta: {out}\nImagens: {', '.join(imagens) or 'nenhuma (faltam dados)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

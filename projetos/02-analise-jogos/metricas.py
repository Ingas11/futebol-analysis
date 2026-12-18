"""
Transforma as páginas de jogo/equipa do FotMob em números prontos a interpretar.
Não usa a rede: recebe dicionários, devolve dicionários (testes em tests/).
"""
import re

# chave FotMob -> nome em português
STATS = {
    "BallPossesion": "Posse de bola (%)", "expected_goals": "xG", "total_shots": "Remates",
    "ShotsOnTarget": "Remates à baliza", "big_chance": "Grandes oportunidades",
    "big_chance_missed_title": "Grandes oportunidades falhadas",
    "touches_opp_box": "Toques na área adversária", "shots_inside_box": "Remates dentro da área",
    "expected_goals_open_play": "xG em bola corrida", "expected_goals_set_play": "xG de bola parada",
    "expected_goals_on_target": "xG à baliza (xGOT)", "passes": "Passes",
    "accurate_passes": "Passes certos", "opposition_half_passes": "Passes no meio-campo adversário",
    "long_balls_accurate": "Passes longos certos", "accurate_crosses": "Cruzamentos certos",
    "matchstats.headers.tackles": "Desarmes", "interceptions": "Interceções",
    "clearances": "Alívios", "keeper_saves": "Defesas do guarda-redes", "duel_won": "Duelos ganhos",
    "aerials_won": "Duelos aéreos ganhos", "dribbles_succeeded": "Dribles certos",
    "corners": "Cantos", "fouls": "Faltas", "yellow_cards": "Amarelos", "red_cards": "Vermelhos",
}
JOGADOR = {
    "rating_title": "nota", "minutes_played": "minutos", "goals": "golos", "assists": "assistencias",
    "expected_goals": "xg", "expected_assists": "xa", "total_shots": "remates",
    "chances_created": "ocasioes_criadas", "touches": "toques", "touches_opp_box": "toques_area",
    "dribbles_succeeded": "dribles", "passes_into_final_third": "passes_ultimo_terco",
    "defensive_actions": "acoes_defensivas", "matchstats.headers.tackles": "desarmes",
    "interceptions": "intercecoes", "recoveries": "recuperacoes", "duel_won": "duelos_ganhos",
    "duel_lost": "duelos_perdidos", "dribbled_past": "driblado", "dispossessed": "perdas",
    "errors_led_to_shot": "erros_remate", "errors_led_to_goal": "erros_golo", "saves": "defesas",
    "goals_prevented": "golos_evitados",
}
# Estatísticas da época; só as que têm posição na liga sem ambiguidade (1 = melhor)
EPOCA = {
    "rating_team": "Nota FotMob", "goals_team_match": "Golos por jogo",
    "goals_conceded_team_match": "Golos sofridos por jogo", "possession_percentage_team": "Posse (%)",
    "expected_goals_team": "xG (total)", "expected_goals_conceded_team": "xG sofrido (total)",
    "_xg_diff_team": "Diferença de xG (total)", "ontarget_scoring_att_team": "Remates à baliza por jogo",
    "big_chance_team": "Grandes oportunidades (total)",
    "touches_in_opp_box_team": "Toques na área adversária (total)",
    "corner_taken_team": "Cantos (total)", "_set_piece_goals_team": "Golos de bola parada",
    "_set_piece_goals_conceded_team": "Golos sofridos de bola parada",
    "accurate_cross_team": "Cruzamentos certos por jogo",
    "accurate_long_balls_team": "Passes longos certos por jogo",
    "poss_won_att_3rd_team": "Recuperações no último terço por jogo",
    "clean_sheet_team": "Jogos sem sofrer",
}
SITUACAO = {"RegularPlay": "Bola corrida", "FromCorner": "Canto", "SetPiece": "Bola parada",
            "FreeKick": "Livre direto", "FastBreak": "Contra-ataque", "Penalty": "Penálti",
            "ThrowInSetPiece": "Lançamento", "IndividualPlay": "Jogada individual"}
MIN_FORMA = 180      # minutos mínimos nos últimos jogos para destacar um jogador


def numero(v):
    """'305 (83%)' -> 305 · '1.85' -> 1.85 · None -> None"""
    if isinstance(v, (int, float)) or v is None:
        return v
    m = re.match(r"\s*(-?\d+(?:\.\d+)?)", str(v))
    return None if not m else float(m[1]) if "." in m[1] else int(m[1])


def _lados(pagina) -> tuple[int, int]:
    g = pagina["general"]
    return int(g["homeTeam"]["id"]), int(g["awayTeam"]["id"])


def info(pagina) -> dict:
    g, h = pagina["general"], pagina["header"]
    caixa = (pagina["content"].get("matchFacts") or {}).get("infoBox") or {}
    casa, fora = h["teams"]
    return {
        "id": int(g["matchId"]), "data_utc": h["status"]["utcTime"],
        "competicao": g["leagueName"], "jornada": g.get("leagueRoundName"),
        "terminado": bool(g["finished"]), "comecou": bool(g["started"]),
        "casa": {"id": casa["id"], "nome": casa["name"], "golos": casa.get("score")},
        "fora": {"id": fora["id"], "nome": fora["name"], "golos": fora.get("score")},
        "estadio": (caixa.get("Stadium") or {}).get("name"),
        "arbitro": (caixa.get("Referee") or {}).get("text"),
        "fonte": f"https://www.fotmob.com/match/{g['matchId']}",
    }


def estatisticas(pagina) -> dict:
    """{'jogo': {nome: [casa, fora]}, '1ª parte': ..., '2ª parte': ...}"""
    periodos = (pagina["content"].get("stats") or {}).get("Periods") or {}
    out = {}
    for chave, nome in (("All", "jogo"), ("FirstHalf", "1ª parte"), ("SecondHalf", "2ª parte")):
        linhas = {}
        for grupo in (periodos.get(chave) or {}).get("stats", []):
            for s in grupo["stats"]:
                if s["key"] in STATS and s.get("type") != "title" and s["stats"][0] is not None:
                    linhas.setdefault(STATS[s["key"]], s["stats"])
        if linhas:
            out[nome] = linhas
    return out


def remates(pagina) -> list[dict]:
    casa, _ = _lados(pagina)
    out = []
    for s in (pagina["content"].get("shotmap") or {}).get("shots", []):
        if s.get("period") == "PenaltyShootout":
            continue
        out.append({
            "minuto": s["min"], "desconto": s.get("minAdded") or 0, "jogador": s["playerName"],
            "apelido": s.get("lastName") or s["playerName"],
            "lado": "casa" if int(s["teamId"]) == casa else "fora",
            "xg": round(s.get("expectedGoals") or 0, 3), "x": s["x"], "y": s["y"],
            "golo": s["eventType"] == "Goal", "autogolo": bool(s.get("isOwnGoal")),
            "a_baliza": bool(s.get("isOnTarget")) and not s.get("isBlocked"),
            "situacao": SITUACAO.get(s.get("situation"), s.get("situation")),
        })
    return sorted(out, key=lambda r: (r["minuto"], r["desconto"]))


def eventos(pagina) -> dict:
    golos, cartoes, subs = [], [], []
    evs = ((pagina["content"].get("matchFacts") or {}).get("events") or {}).get("events", [])
    for e in evs:
        base = {"minuto": str(e.get("timeStr")), "lado": "casa" if e.get("isHome") else "fora"}
        if e["type"] == "Goal" and not e.get("isPenaltyShootoutEvent"):
            golos.append(base | {"jogador": (e.get("player") or {}).get("name"),
                                 "assistencia": e.get("assistInput"), "autogolo": bool(e.get("ownGoal")),
                                 "resultado": e.get("newScore")})
        elif e["type"] == "Card":
            cartoes.append(base | {"jogador": (e.get("player") or {}).get("name"), "cartao": e.get("card")})
        elif e["type"] == "Substitution" and e.get("swap"):
            entra, sai = e["swap"][0]["name"], e["swap"][1]["name"]
            subs.append(base | {"entra": entra, "sai": sai})
    return {"golos": golos, "cartoes": cartoes, "substituicoes": subs}


def xg_por_resultado(rem: list[dict]) -> list[dict]:
    """xG de cada equipa enquanto cada resultado esteve em vigor (quem reagiu, quem geriu)."""
    fases, golos = [], [0, 0]
    atual = {"resultado": "0-0", "desde": 0, "xg_casa": 0.0, "xg_fora": 0.0}
    for r in rem:
        i = 0 if r["lado"] == "casa" else 1
        if not r["autogolo"]:
            atual["xg_casa" if i == 0 else "xg_fora"] += r["xg"]
        if r["golo"]:
            fases.append(atual)
            golos[1 - i if r["autogolo"] else i] += 1
            atual = {"resultado": f"{golos[0]}-{golos[1]}", "desde": r["minuto"], "xg_casa": 0.0, "xg_fora": 0.0}
    fases.append(atual)
    for f in fases:
        f["xg_casa"], f["xg_fora"] = round(f["xg_casa"], 2), round(f["xg_fora"], 2)
    return fases


def xg_por_situacao(rem: list[dict]) -> dict:
    out = {"casa": {}, "fora": {}}
    for r in rem:
        if r["autogolo"]:
            continue
        s = out[r["lado"]].setdefault(r["situacao"], {"remates": 0, "golos": 0, "xg": 0.0})
        s["remates"] += 1
        s["golos"] += r["golo"]
        s["xg"] = round(s["xg"] + r["xg"], 2)
    return out


def jogadores(pagina) -> list[dict]:
    casa, _ = _lados(pagina)
    out = []
    for p in (pagina["content"].get("playerStats") or {}).values():
        linha = {"id": int(p["id"]), "nome": p["name"], "gr": bool(p.get("isGoalkeeper")),
                 "lado": "casa" if int(p["teamId"]) == casa else "fora", "equipa_id": int(p["teamId"])}
        for grupo in p.get("stats") or []:
            for s in grupo["stats"].values():
                if s.get("key") in JOGADOR:
                    linha[JOGADOR[s["key"]]] = s["stat"].get("value")
        if linha.get("minutos"):
            out.append(linha)
    return sorted(out, key=lambda j: j.get("nota") or 0, reverse=True)


def momento(pagina) -> list[dict]:
    m = pagina["content"].get("momentum")
    return (m.get("main") or {}).get("data", []) if isinstance(m, dict) else []


def dominio(mom: list[dict], bloco: int = 15) -> list[dict]:
    """Momento médio por blocos de 15 min: positivo = casa por cima, negativo = fora."""
    grupos: dict[int, list] = {}
    for p in mom:
        grupos.setdefault(int(min(p["minute"], 119.9)) // bloco, []).append(p["value"])
    return [{"minutos": f"{b * bloco}-{(b + 1) * bloco}", "media": round(sum(v) / len(v), 1)}
            for b, v in sorted(grupos.items())]


def onze(pagina, lado: str) -> dict:
    lu = pagina["content"].get("lineup") or {}
    t = lu.get("homeTeam" if lado == "casa" else "awayTeam") or {}
    tit = [{"id": a["id"], "nome": a["name"], "apelido": a.get("lastName") or a["name"], "numero": a.get("shirtNumber"), "idade": a.get("age"),
            "x": a["verticalLayout"]["x"], "y": a["verticalLayout"]["y"],
            "nota": (a.get("performance") or {}).get("rating")} for a in t.get("starters") or []]
    fora = [{"nome": u["name"], "motivo": (u.get("unavailability") or {}).get("type"),
             "regresso": (u.get("unavailability") or {}).get("expectedReturn")} for u in t.get("unavailable") or []]
    return {"provavel": lu.get("lineupType") == "predicted", "tatica": t.get("formation"), "titulares": tit,
            "indisponiveis": fora, "treinador": (t.get("coach") or {}).get("name")}


def duelos(casa: dict, fora: dict) -> list[dict]:
    """Cruza cada lateral com o homem mais ofensivo do mesmo corredor do adversário.
    Coordenadas na perspetiva de cada equipa: x pequeno = direita, grande = esquerda."""
    out = []
    for atq, dfs, lado_atq in ((casa, fora, "casa"), (fora, casa, "fora")):
        for corredor, no_corredor, no_oposto in (
                ("esquerdo", lambda j: j["x"] > 0.7, lambda j: j["x"] < 0.3),
                ("direito", lambda j: j["x"] < 0.3, lambda j: j["x"] > 0.7)):
            a = [j for j in atq["titulares"] if no_corredor(j) and j["y"] > 0.4]
            d = [j for j in dfs["titulares"] if no_oposto(j) and 0.15 < j["y"] < 0.6]
            if a and d:
                out.append({"corredor": corredor, "ataca": lado_atq,
                            "atacante": max(a, key=lambda j: j["y"])["nome"],
                            "defensor": min(d, key=lambda j: j["y"])["nome"]})
    return out


def jogo_completo(pagina) -> dict:
    rem, mom = remates(pagina), momento(pagina)
    zonas = pagina["content"].get("attackingZones") or {}
    return {
        "info": info(pagina), "estatisticas": estatisticas(pagina), **eventos(pagina),
        "xg_por_resultado": xg_por_resultado(rem) if rem else [],
        "xg_por_situacao": xg_por_situacao(rem),
        "maiores_oportunidades": sorted(rem, key=lambda r: r["xg"], reverse=True)[:6],
        "zonas_ataque_pct": {k: (zonas.get(a) or {}).get("total") for k, a in (("casa", "home"), ("fora", "away"))},
        "dominio_15min": dominio(mom), "onze_casa": onze(pagina, "casa"), "onze_fora": onze(pagina, "fora"),
        "jogadores": jogadores(pagina), "remates": rem, "momento": mom,
    }


# ---------------------------------------------------------------- antevisão
def classificacao(tabela, equipa_id: int) -> dict | None:
    """Linha da equipa na sua liga (aceita ligas com uma ou várias tabelas)."""
    for bloco in tabela or []:
        d = bloco.get("data") or {}
        for t in [d] + (d.get("tables") or []):
            for r in (t.get("table") or {}).get("all") or []:
                if int(r["id"]) == equipa_id:
                    return {"liga": d.get("leagueName"), "posicao": r["idx"], "pontos": r["pts"],
                            "jogos": r["played"], "v": r["wins"], "e": r["draws"], "d": r["losses"],
                            "golos": r["scoresStr"]}
    return None


def epoca(equipa: dict) -> dict:
    out = {}
    for s in (equipa.get("stats") or {}).get("teams") or []:
        p = s["participant"]
        nome = EPOCA.get(p["stat"]["name"])
        if nome:
            out[nome] = {"valor": p["value"], "posicao_liga": p["rank"]}
    return out


def ultimos_jogos(equipa: dict, n: int = 5, antes: str | None = None) -> list[dict]:
    """Últimos n jogos oficiais terminados (sem amigáveis), do mais recente para o mais antigo."""
    js = [j for j in equipa["fixtures"]["allFixtures"]["fixtures"]
          if j["status"].get("finished") and not j["status"].get("cancelled")
          and "friendl" not in j["tournament"]["name"].lower()
          and (antes is None or j["status"]["utcTime"] < antes)]
    return sorted(js, key=lambda j: j["status"]["utcTime"], reverse=True)[:n]


def forma(paginas: list[dict], equipa_id: int) -> dict:
    """Resumo dos últimos jogos de uma equipa a partir das páginas desses jogos."""
    jogos, soma, acum = [], {}, {}
    for pg in paginas:
        i = info(pg)
        eu, adv = (0, 1) if i["casa"]["id"] == equipa_id else (1, 0)
        lados = [i["casa"], i["fora"]]
        gm, gs = lados[eu]["golos"], lados[adv]["golos"]
        st = estatisticas(pg).get("jogo", {})
        xg = [numero(v) for v in st.get("xG", [None, None])]
        jogos.append({"data": i["data_utc"][:10], "competicao": i["competicao"], "casa": eu == 0,
                      "adversario": lados[adv]["nome"], "golos": gm, "sofridos": gs,
                      "resultado": "V" if gm > gs else "D" if gm < gs else "E",
                      "xg": xg[eu], "xg_sofrido": xg[adv], "fonte": i["fonte"]})
        for nome, v in st.items():
            par = (numero(v[eu]), numero(v[adv]))
            if None not in par:
                s = soma.setdefault(nome, [0, 0, 0])
                s[0] += par[0]
                s[1] += par[1]
                s[2] += 1
        for p in jogadores(pg):
            if p["equipa_id"] != equipa_id:
                continue
            a = acum.setdefault(p["id"], {"id": p["id"], "nome": p["nome"], "gr": p["gr"], "jogos": 0, "_notas": []})
            a["jogos"] += 1
            if p.get("nota"):
                a["_notas"].append(p["nota"])
            for k, v in p.items():
                if k in JOGADOR.values() and k != "nota" and v is not None:
                    a[k] = round(a.get(k, 0) + v, 2)
    for a in acum.values():
        ns = a.pop("_notas")
        a["nota_media"] = round(sum(ns) / len(ns), 2) if ns else None
        a["amostra_pequena"] = a.get("minutos", 0) < MIN_FORMA
    return {
        "jogos": jogos,
        "medias": {k: {"equipa": round(a / n, 2), "adversarios": round(b / n, 2), "jogos": n}
                   for k, (a, b, n) in soma.items()},
        "jogadores": sorted(acum.values(), key=lambda a: a["nota_media"] or 0, reverse=True),
    }


def confrontos(pagina, n: int = 5) -> dict:
    h = pagina["content"].get("h2h") or {}
    ult = [{"data": m["status"]["utcTime"][:10], "competicao": m["league"]["name"],
            "jogo": f"{m['home']['name']} {m['status'].get('scoreStr')} {m['away']['name']}"}
           for m in h.get("matches") or [] if m["status"].get("finished")]
    s = h.get("summary") or [None] * 3
    return {"vitorias_casa": s[0], "empates": s[1], "vitorias_fora": s[2],
            "ultimos": sorted(ult, key=lambda m: m["data"], reverse=True)[:n]}

"""python -m unittest discover -s tests   (dentro de projetos/02-analise-jogos)"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import fotmob
import metricas as m


def remate(minuto, equipa, xg, tipo="Miss", autogolo=False, periodo="FirstHalf"):
    return {"min": minuto, "minAdded": None, "playerName": "X", "teamId": equipa, "expectedGoals": xg,
            "x": 90, "y": 30, "eventType": tipo, "isOwnGoal": autogolo, "isOnTarget": tipo == "Goal",
            "isBlocked": False, "situation": "RegularPlay", "period": periodo}


def jogador(pid, equipa, minutos, golos, nota):
    st = {"a": {"key": "minutes_played", "stat": {"value": minutos}}, "b": {"key": "goals", "stat": {"value": golos}},
          "c": {"key": "rating_title", "stat": {"value": nota}}}
    return {"id": pid, "name": f"J{pid}", "teamId": equipa, "isGoalkeeper": False, "stats": [{"stats": st}]}


def pagina(casa=1, fora=2, golos=(2, 1), xg=("1.50", "0.70"), remates=(), jogadores=()):
    return {
        "general": {"matchId": "99", "leagueName": "Liga", "finished": True, "started": True,
                    "homeTeam": {"id": casa}, "awayTeam": {"id": fora}},
        "header": {"teams": [{"id": casa, "name": "A", "score": golos[0]}, {"id": fora, "name": "B", "score": golos[1]}],
                   "status": {"utcTime": "2026-12-01T20:00:00.000Z"}},
        "content": {"stats": {"Periods": {"All": {"stats": [{"stats": [
            {"key": "expected_goals", "stats": [None, None], "type": "title"},
            {"key": "expected_goals", "stats": list(xg), "type": "text"},
            {"key": "accurate_passes", "stats": ["305 (83%)", "413 (86%)"], "type": "text"}]}]}}},
            "shotmap": {"shots": list(remates)}, "playerStats": {str(j["id"]): j for j in jogadores}},
    }


class Metricas(unittest.TestCase):
    def test_numero(self):
        self.assertEqual([m.numero(v) for v in ("305 (83%)", "1.85", 7, None, "-")], [305, 1.85, 7, None, None])

    def test_estatisticas_ignora_titulos(self):
        self.assertEqual(m.estatisticas(pagina())["jogo"]["xG"], ["1.50", "0.70"])

    def test_xg_por_resultado_muda_com_os_golos(self):
        r = m.remates(pagina(remates=[remate(50, 2, .4), remate(10, 1, .3, "Goal"), remate(5, 2, .1)]))
        f = m.xg_por_resultado(r)
        self.assertEqual([(x["resultado"], x["xg_casa"], x["xg_fora"]) for x in f], [("0-0", .3, .1), ("1-0", 0, .4)])

    def test_autogolo_conta_para_o_adversario(self):
        r = m.remates(pagina(remates=[remate(10, 1, 0, "Goal", autogolo=True)]))
        self.assertEqual(m.xg_por_resultado(r)[-1]["resultado"], "0-1")

    def test_penaltis_do_desempate_ficam_de_fora(self):
        self.assertEqual(m.remates(pagina(remates=[remate(120, 1, .78, "Goal", periodo="PenaltyShootout")])), [])

    def test_forma_vista_da_equipa_mesmo_fora(self):
        f = m.forma([pagina(golos=(2, 1)), pagina(casa=2, fora=1, golos=(0, 0))], 2)
        self.assertEqual([j["resultado"] for j in f["jogos"]], ["D", "E"])
        self.assertEqual(f["medias"]["xG"], {"equipa": 1.1, "adversarios": 1.1, "jogos": 2})

    def test_forma_soma_jogadores_e_marca_amostra_pequena(self):
        f = m.forma([pagina(jogadores=[jogador(7, 1, 90, 1, 8), jogador(8, 1, 20, 0, 6), jogador(9, 2, 90, 0, 7)]),
                     pagina(jogadores=[jogador(7, 1, 90, 1, 7)])], 1)
        self.assertEqual([(j["id"], j["golos"], j["nota_media"], j["amostra_pequena"]) for j in f["jogadores"]],
                         [(7, 2, 7.5, False), (8, 0, 6, True)])

    def test_jogo_sem_dados_nao_rebenta(self):
        p = pagina()
        p["content"] = {"stats": None, "shotmap": None, "playerStats": None, "momentum": False}
        d = m.jogo_completo(p)
        self.assertEqual((d["estatisticas"], d["remates"], d["jogadores"]), ({}, [], []))

    def test_duelos_cruzam_corredores_opostos(self):
        def t(le, ld, ee, ed):
            return {"titulares": [{"nome": ld, "x": .125, "y": .29}, {"nome": le, "x": .875, "y": .29},
                                  {"nome": ed, "x": .16, "y": .68}, {"nome": ee, "x": .84, "y": .68}]}
        d = m.duelos(t("LE", "LD", "EE", "ED"), t("le", "ld", "ee", "ed"))
        self.assertIn({"corredor": "esquerdo", "ataca": "casa", "atacante": "EE", "defensor": "ld"}, d)
        self.assertEqual(len(d), 4)

    def test_ultimos_jogos_sem_amigaveis(self):
        def j(i, dia, torneio, fim=True):
            return {"id": i, "tournament": {"name": torneio}, "status": {"utcTime": f"2026-12-{dia}", "finished": fim}}
        e = {"fixtures": {"allFixtures": {"fixtures": [j(1, "01", "Liga"), j(2, "05", "Club Friendlies"),
                                                       j(3, "09", "Taça"), j(4, "20", "Liga", False)]}}}
        self.assertEqual([x["id"] for x in m.ultimos_jogos(e)], [3, 1])

    def test_confrontos_so_jogos_terminados(self):
        def j(dia, fim):       # no FotMob, o "finished" de fora vem sempre a False
            return {"finished": False, "status": {"utcTime": f"2026-{dia}T19:00:00.000Z", "finished": fim, "scoreStr": "3 - 1"},
                    "league": {"name": "Taça"}, "home": {"name": "A"}, "away": {"name": "B"}}
        c = m.confrontos({"content": {"h2h": {"summary": [2, 1, 0], "matches": [j("12-27", False), j("09-15", True)]}}})
        self.assertEqual(c["ultimos"], [{"data": "2026-09-15", "competicao": "Taça", "jogo": "A 3 - 1 B"}])


class Procura(unittest.TestCase):
    EQ = {"9768": "Sporting CP", "8650": "Liverpool", "8586": "Tottenham Hotspur", "8634": "Barcelona",
          "8456": "Manchester City", "10260": "Manchester United", "9823": "Bayern München"}

    def test_encontra(self):
        for texto, esperado in (("sporting", 9768), ("Tottenham", 8586), ("totenham", 8586),
                                ("Barça", 8634), ("Bayern Munique", 9823), ("man city", 8456)):
            self.assertEqual(fotmob.procurar_equipa(texto, self.EQ), esperado, texto)

    def test_ambigua_ou_inexistente_da_erro(self):
        for texto in ("Manchester", "Xyzabc"):
            with self.assertRaises(fotmob.ErroDados):
                fotmob.procurar_equipa(texto, self.EQ)

    def test_escolhe_o_jogo_mais_proximo(self):
        def j(i, d):
            return {"id": i, "home": {"id": 1}, "away": {"id": 2}, "status": {"utcTime": d + "T17:30:00.000Z"}}
        js = [j(1, "2026-09-15"), j(2, "2026-12-19"), j(3, "2027-02-27")]
        self.assertEqual(fotmob.mais_proximo(js, "2026-12-18T12:00:00+00:00")["id"], 2)


if __name__ == "__main__":
    unittest.main()

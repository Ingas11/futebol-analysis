"""
Recolha de dados das páginas públicas do FotMob (equipas, ligas e jogos).
Só páginas normais: o robots.txt do site proíbe /api/. Pausa entre pedidos e cache local.
"""
import difflib
import json
import re
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import requests

CACHE = Path(__file__).parent / "dados" / "cache"
SITE = "https://www.fotmob.com"
PAUSA = 1.0            # segundos entre pedidos
VALIDADE = 3600        # cache de páginas que ainda mudam (jogos terminados: para sempre)
# Portugal, Inglaterra, Espanha, Itália, Alemanha, França, Champions, Liga Europa, Conference,
# Países Baixos, Bélgica, Brasil, Championship, Turquia, Escócia
LIGAS = [61, 47, 87, 55, 54, 53, 42, 73, 10216, 57, 40, 268, 48, 71, 64]
ALCUNHAS = {"barca": "barcelona", "bayern munique": "bayern munchen", "man city": "manchester city",
            "man united": "manchester united", "man utd": "manchester united", "spurs": "tottenham hotspur",
            "inter milao": "inter", "inter de milao": "inter", "psg": "paris saint-germain",
            "sporting": "sporting cp", "porto": "fc porto", "napoles": "napoli", "marselha": "marseille"}


class ErroDados(Exception):
    """Problema que o utilizador precisa de saber (site recusou, equipa não encontrada...)."""


def simples(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s).strip()


def _pagina(caminho: str, chave: str, para_sempre=lambda p: False) -> dict:
    f = CACHE / f"{chave}.json"
    if f.exists():
        guardado = json.loads(f.read_text(encoding="utf-8"))
        if para_sempre(guardado) or time.time() - f.stat().st_mtime < VALIDADE:
            return guardado
    time.sleep(PAUSA)
    try:
        r = requests.get(SITE + caminho, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    except requests.RequestException as e:
        raise ErroDados(f"Sem resposta do FotMob: {e}") from e
    if r.status_code != 200:
        raise ErroDados(f"O FotMob respondeu {r.status_code} a {caminho}. Não insistir: pedir os dados ao utilizador.")
    r.encoding = "utf-8"
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', r.text, re.S)
    if not m:
        raise ErroDados(f"A página {caminho} já não traz os dados no formato esperado.")
    dados = json.loads(m[1])["props"]["pageProps"]
    dados.pop("appFallback", None)          # traduções do site, pesadas e sem interesse
    CACHE.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
    return dados


def jogo(jogo_id: int) -> dict:
    p = _pagina(f"/match/{jogo_id}", f"jogo_{jogo_id}", lambda p: p["general"]["finished"])
    if int(p["general"]["matchId"]) != int(jogo_id):
        raise ErroDados(f"Pedi o jogo {jogo_id} e recebi o {p['general']['matchId']}.")
    return p


def equipa(equipa_id: int) -> dict:
    p = _pagina(f"/teams/{equipa_id}/overview", f"equipa_{equipa_id}")
    try:
        return p["fallback"][f"team-{equipa_id}"]
    except KeyError as e:
        raise ErroDados(f"Página da equipa {equipa_id} sem dados.") from e


def equipas() -> dict[str, str]:
    """{id: nome} das equipas das LIGAS acima; renovado a cada 30 dias."""
    f = CACHE / "equipas.json"
    if f.exists() and time.time() - f.stat().st_mtime < 30 * 86400:
        return json.loads(f.read_text(encoding="utf-8"))
    out, falhou = {}, False
    for liga in LIGAS:
        try:
            tabela = _pagina(f"/leagues/{liga}/table", f"liga_{liga}").get("table") or []
        except ErroDados as e:
            print(f"aviso: liga {liga} ignorada ({e})")
            falhou = True
            continue
        for bloco in tabela:
            d = bloco.get("data") or {}
            for t in [d] + (d.get("tables") or []):
                for r in (t.get("table") or {}).get("all") or []:
                    out[str(r["id"])] = r["name"]
    if not out:
        raise ErroDados("Não consegui obter a lista de equipas.")
    if not falhou:                          # uma lista incompleta não fica guardada 30 dias
        f.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


def procurar_equipa(texto: str, lista: dict[str, str] | None = None) -> int:
    """Nome (ou id) -> id. Nunca adivinha entre várias: levanta erro com as hipóteses."""
    if texto.strip().isdigit():
        return int(texto)
    lista = lista if lista is not None else equipas()
    alvo = ALCUNHAS.get(simples(texto), simples(texto))
    nomes = {i: simples(n) for i, n in lista.items()}
    for teste in (lambda n: n == alvo,
                  lambda n: re.search(rf"\b{re.escape(alvo)}\b", n),
                  lambda n: max(difflib.SequenceMatcher(None, alvo, p).ratio() for p in [n, *n.split()]) >= 0.85):
        achados = [i for i, n in nomes.items() if teste(n)]
        if len(achados) == 1:
            return int(achados[0])
        if achados:
            raise ErroDados(f"'{texto}' é ambíguo: " + ", ".join(f"{lista[i]} (id {i})" for i in achados))
    raise ErroDados(f"Não encontrei '{texto}'. Procura a página da equipa no FotMob e usa o número "
                    "do endereço (/teams/<id>/) em vez do nome.")


def jogos_entre(a: int, b: int) -> list[dict]:
    return [j for j in equipa(a)["fixtures"]["allFixtures"]["fixtures"]
            if {int(j["home"]["id"]), int(j["away"]["id"])} == {a, b} and not j["status"].get("cancelled")]


def mais_proximo(jogos: list[dict], agora: str | None = None) -> dict:
    ref = datetime.fromisoformat(agora) if agora else datetime.now(timezone.utc)
    return min(jogos, key=lambda j: abs(datetime.fromisoformat(j["status"]["utcTime"].replace("Z", "+00:00")) - ref))

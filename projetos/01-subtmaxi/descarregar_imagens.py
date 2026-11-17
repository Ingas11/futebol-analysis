"""
Descarrega as fotos dos jogadores e os emblemas dos clubes (FotMob) usados nos visuais.
As imagens não estão no repositório (são propriedade do FotMob/clubes) - corre isto uma vez:

    python descarregar_imagens.py
"""
import re
import urllib.request
from pathlib import Path

import pandas as pd

import visual as vz

BASE = Path(__file__).parent
URL_FOTO = "https://images.fotmob.com/image_resources/playerimages/{}.png"
URL_EMBLEMA = "https://images.fotmob.com/image_resources/logo/teamlogo/{}.png"


def baixar(url: str, destino: Path) -> None:
    if destino.exists():
        return
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        destino.write_bytes(r.read())
    print("ok ", destino.name)


def main() -> None:
    vz.FOTOS.mkdir(parents=True, exist_ok=True)
    vz.EMBLEMAS.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(BASE / "dados" / "fotmob_2026-11-17.csv")
    for _, r in df.iterrows():
        m = re.search(r"/players/(\d+)", r.fonte)
        if m:
            baixar(URL_FOTO.format(m.group(1)), vz.FOTOS / f"{vz.slug(r.jogador)}.png")
    for clube_id in set(vz.CLUBE_ID.values()):
        baixar(URL_EMBLEMA.format(clube_id), vz.EMBLEMAS / f"{clube_id}.png")


if __name__ == "__main__":
    main()

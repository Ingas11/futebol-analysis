"""
Gera output/SUBTMAXI.html - versão web da base de dados (tema escuro, fotos, marca de água).
Corre primeiro:  python subtmaxi.py   (cria os gráficos)
Depois:          python gerar_html.py
Tudo (fotos, emblemas, gráficos) fica embutido no HTML -> o ficheiro funciona sozinho.
Autor: Hugo Pinheiro
"""
import base64
import html
import io
import json

import pandas as pd
from PIL import Image

import subtmaxi as sx
import visual as vz

e = html.escape


def b64_png(caminho, max_px=None) -> str:
    if not caminho.exists():
        return ""
    if max_px:
        img = Image.open(caminho).convert("RGBA")
        img.thumbnail((max_px, max_px), Image.LANCZOS)
        buf = io.BytesIO(); img.save(buf, "PNG", optimize=True)
        dados = buf.getvalue()
    else:
        dados = caminho.read_bytes()
    return "data:image/png;base64," + base64.b64encode(dados).decode()


def b64_jpg(caminho, largura=1600) -> str:
    """Gráficos grandes em JPEG para o HTML não ficar pesado."""
    img = Image.open(caminho).convert("RGB")
    img.thumbnail((largura, largura * 2), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, "JPEG", quality=88, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def foto(nome):
    return b64_png(vz.FOTOS / f"{vz.slug(nome)}.png", 160)


def emblema(clube):
    return b64_png(vz.EMBLEMAS / f"{vz.CLUBE_ID.get(clube, 0)}.png", 64)


def cor_attr(v: int) -> str:
    return "a1" if v <= 7 else "a2" if v <= 10 else "a3" if v <= 13 else "a4" if v <= 16 else "a5"


def main() -> None:
    df = sx.scores(sx.atributos_fm(sx.carregar()))
    rank = df[df["jogador"] != sx.REF].sort_values("score", ascending=False).head(10)
    attrs = list(sx.ATRIBUTOS)
    ref = df[df["jogador"] == sx.REF].iloc[0]

    def linha(r, pos):
        celulas = "".join(f'<td class="attr {cor_attr(r[a])}">{r[a]}</td>' for a in attrs)
        barra = lambda k: (f'<td class="num" data-v="{r[k]}"><div class="bar"><span style="width:{r[k]}%"></span></div>'
                           f'{r[k]:.0f}</td>')
        classe = "ref" if pos == "REF" else ""
        return (f'<tr class="{classe}" data-j="{e(r.jogador)}"><td class="pos">{pos}</td>'
                f'<td class="nome"><div class="pl"><img class="ph" src="{foto(r.jogador)}" alt="">'
                f'<div><b>{e(r.jogador)}</b><small><img class="cl" src="{emblema(r.clube)}" alt="">'
                f'{e(r.clube)} · {e(r.liga)}</small></div></div></td>'
                f'<td>{e(r.nacionalidade)}</td><td class="num" data-v="{r.idade}">{r.idade}</td>'
                f'<td>{e(str(r.pe))}</td><td>{e(r.posicoes)}</td>'
                f'<td class="num" data-v="{r.valor_m}">{r.valor_m:.1f} M€</td>'
                f'<td class="stars">{sx.estrelas(r.HA_estrelas)}</td><td class="stars">{sx.estrelas(r.PA_estrelas)}</td>'
                f'{celulas}{barra("semelhanca")}{barra("qualidade")}{barra("viabilidade")}'
                f'<td class="num score" data-v="{r.score}">{r.score:.1f}</td></tr>')

    linhas = linha(ref, "REF") + "".join(linha(r, i + 1) for i, (_, r) in enumerate(rank.iterrows()))
    cab_attr = "".join(f'<th class="attr"><span>{a}</span></th>' for a in attrs)

    # pódio (top 3)
    podio = ""
    for i, (_, r) in enumerate(rank.head(3).iterrows()):
        podio += (f'<div class="pod p{i + 1}"><div class="rk">#{i + 1}</div>'
                  f'<img class="big" src="{foto(r.jogador)}" alt="{e(r.jogador)}">'
                  f'<h3>{e(r.jogador)}</h3><p><img class="cl" src="{emblema(r.clube)}" alt="">'
                  f'{e(r.clube)} · {r.idade} anos · {r.valor_m:.0f} M€</p>'
                  f'<div class="sc">{r.score:.0f}<span>score</span></div></div>')

    stats = ["minutos", "jogos", "golos", "assist", "xg_p90", "xa_p90", "ocasioes_criadas_p90",
             "toques_area_p90", "conducao_dribles_p90", "dribles_pct", "cruzamentos_certos_p90",
             "desarmes_p90", "intercecoes_p90", "recuperacoes_p90", "duelos_pct", "aereos_pct",
             "passe_pct", "nota_fotmob"]
    rot = {"minutos": "Minutos", "jogos": "Jogos", "golos": "Golos", "assist": "Assistências",
           "xg_p90": "xG /90", "xa_p90": "xA /90", "ocasioes_criadas_p90": "Ocasiões criadas /90",
           "toques_area_p90": "Toques na área /90", "conducao_dribles_p90": "Dribles certos /90",
           "dribles_pct": "Dribles %", "cruzamentos_certos_p90": "Cruzamentos certos /90",
           "desarmes_p90": "Desarmes /90", "intercecoes_p90": "Interceções /90",
           "recuperacoes_p90": "Recuperações /90", "duelos_pct": "Duelos ganhos %",
           "aereos_pct": "Duelos aéreos %", "passe_pct": "Passe certo %", "nota_fotmob": "Nota FotMob"}
    fichas = {r.jogador: {"clube": r.clube, "contrato": str(r.contrato_ate), "epoca": r.epoca,
                          "fonte": r.fonte, "foto": foto(r.jogador),
                          "stats": {rot[s]: round(float(r[s]), 2) for s in stats},
                          "ref": {rot[s]: round(float(ref[s]), 2) for s in stats}}
              for _, r in pd.concat([ref.to_frame().T, rank]).iterrows()}

    out = sx.OUT
    capa = b64_jpg(out / "01_capa_top10.png", 1080)
    mapa = b64_jpg(out / "02_mapa_substitutos.png", 1800)
    radares = "".join(
        f'<figure><img src="{b64_jpg(out / f"03_radar_{i + 1}_{vz.slug(n)}.png", 900)}" '
        f'alt="Radar Maxi Araújo vs {e(n)}"></figure>'
        for i, n in enumerate(rank["jogador"].head(3)) if (out / f"03_radar_{i + 1}_{vz.slug(n)}.png").exists())

    marca = ("data:image/svg+xml;utf8," +
             "<svg xmlns='http://www.w3.org/2000/svg' width='360' height='220'>"
             "<text x='20' y='130' transform='rotate(-24 180 110)' font-family='Segoe UI,Arial' "
             "font-size='26' font-weight='700' fill='white' fill-opacity='0.045'>Hugo Pinheiro</text></svg>")

    pagina = f"""<!doctype html>
<html lang="pt">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="author" content="Hugo Pinheiro">
<title>SUBTMAXI</title>
<style>
:root {{
  --bg:#0b0920; --bg2:#100d2c; --card:#151236; --card2:#1d1948; --line:#2f2a6b;
  --ink:#f5f3ff; --muted:#a9a4d6; --mag:#e040fb; --vio:#8b5cf6; --rosa:#ff4fa3; --ouro:#ffc83d;
  --scp:#00b36b; --grad:linear-gradient(90deg,#8b5cf6,#e040fb,#ff4fa3,#ffc83d);
  --a1:#f43f5e; --a2:#fb923c; --a3:#facc15; --a4:#4ade80; --a5:#16a34a;
}}
* {{ box-sizing:border-box; }}
html {{ background:var(--bg); }}
body {{ margin:0; color:var(--ink); background:var(--bg) url("{marca}") repeat;
  font:15px/1.5 "Segoe UI",system-ui,-apple-system,Roboto,sans-serif; }}
:root {{ color-scheme:dark; }}
.wrap {{ max-width:1400px; margin:0 auto; padding-left:max(16px, env(safe-area-inset-left, 0px));
  padding-right:max(16px, env(safe-area-inset-right, 0px)); }}
.topbar {{ height:5px; background:var(--grad); }}
header {{ padding:34px 0 26px; background:radial-gradient(1200px 300px at 20% 0%, #2a1d6b55, transparent); }}
.kick {{ color:var(--mag); font-weight:700; letter-spacing:2px; font-size:13px; }}
h1 {{ margin:6px 0 4px; font-size:clamp(28px,5vw,52px); line-height:1.1; }}
h1 em {{ font-style:normal; background:var(--grad); -webkit-background-clip:text; background-clip:text; color:transparent; }}
header p {{ margin:0; color:var(--muted); }}
.autor {{ margin-top:14px; display:inline-flex; gap:8px; align-items:center; padding:6px 12px;
  border:1px solid var(--line); border-radius:999px; background:var(--card); font-size:13px; }}
.autor b {{ color:var(--mag); }}
h2 {{ font-size:13px; letter-spacing:2px; text-transform:uppercase; color:var(--muted); margin:40px 0 14px; }}
.podio {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:16px; }}
.pod {{ position:relative; background:linear-gradient(180deg,var(--card2),var(--card)); border:1px solid var(--line);
  border-radius:18px; padding:22px 18px 18px; text-align:center; overflow:hidden; }}
.pod::before {{ content:""; position:absolute; inset:0 0 auto 0; height:4px; background:var(--grad); }}
.pod.p1 {{ border-color:var(--ouro); box-shadow:0 0 40px #ffc83d22; }}
.rk {{ position:absolute; top:14px; left:16px; font-weight:800; font-size:22px; color:var(--ouro); }}
.p2 .rk {{ color:#ffb36b; }} .p3 .rk {{ color:var(--rosa); }}
.pod .big {{ width:110px; height:110px; border-radius:50%; border:4px solid var(--mag); background:var(--card2);
  object-fit:cover; }}
.p1 .big {{ border-color:var(--ouro); }}
.pod h3 {{ margin:10px 0 2px; font-size:20px; }}
.pod p {{ margin:0; color:var(--muted); font-size:13px; }}
.sc {{ margin-top:10px; font-size:38px; font-weight:800; background:var(--grad); -webkit-background-clip:text;
  background-clip:text; color:transparent; line-height:1; }}
.sc span {{ display:block; font-size:11px; letter-spacing:2px; text-transform:uppercase; color:var(--muted);
  -webkit-text-fill-color:var(--muted); font-weight:600; margin-top:4px; }}
.scroll {{ overflow-x:auto; border:1px solid var(--line); border-radius:16px; background:var(--card); }}
table {{ border-collapse:collapse; width:100%; min-width:1320px; font-size:13.5px; }}
th {{ background:var(--bg2); color:var(--muted); padding:10px 6px; font-weight:600; font-size:12px;
  text-transform:uppercase; letter-spacing:.5px; cursor:pointer; user-select:none; white-space:nowrap;
  border-bottom:2px solid var(--line); vertical-align:bottom; }}
th.attr span {{ writing-mode:vertical-rl; transform:rotate(180deg); display:inline-block; height:104px; }}
th:hover {{ color:var(--ink); }}
td {{ padding:8px 6px; border-bottom:1px solid var(--line); white-space:nowrap; }}
tbody tr {{ cursor:pointer; transition:background .15s; }}
tbody tr:hover {{ background:#2a2463; }}
tr.ref {{ background:#0f3a2c; }} tr.ref:hover {{ background:#134a38; }}
tr.ref td.pos {{ color:var(--scp); }}
td.pos {{ font-weight:800; text-align:center; font-size:16px; color:var(--ouro); }}
.pl {{ display:flex; align-items:center; gap:10px; }}
.ph {{ width:42px; height:42px; border-radius:50%; border:2px solid var(--mag); background:var(--card2); object-fit:cover; }}
tr.ref .ph {{ border-color:var(--scp); }}
td.nome b {{ font-size:14.5px; }}
td.nome small {{ display:flex; align-items:center; gap:5px; color:var(--muted); }}
.cl {{ width:16px; height:16px; object-fit:contain; vertical-align:middle; margin-right:4px; }}
td.num {{ text-align:right; font-variant-numeric:tabular-nums; }}
td.score {{ font-weight:800; font-size:17px; color:var(--mag); }}
td.stars {{ color:var(--ouro); letter-spacing:1px; }}
td.attr {{ text-align:center; font-weight:800; width:34px; background:transparent; }}
.a1 {{ color:var(--a1); }} .a2 {{ color:var(--a2); }} .a3 {{ color:var(--a3); }}
.a4 {{ color:var(--a4); }} .a5 {{ color:#0b0920; background:var(--a4) !important; border-radius:6px; }}
.bar {{ display:inline-block; width:50px; height:6px; background:var(--line); border-radius:3px;
  margin-right:6px; vertical-align:middle; overflow:hidden; }}
.bar span {{ display:block; height:100%; background:var(--grad); }}
.legend {{ display:flex; flex-wrap:wrap; gap:14px; margin:10px 0 0; font-size:13px; color:var(--muted); }}
.legend b {{ margin-right:4px; }}
.hint {{ color:var(--muted); font-size:13px; margin:8px 0 0; }}
#ficha {{ display:none; margin-top:16px; background:var(--card); border:1px solid var(--line); border-radius:16px; padding:18px; }}
#ficha .hd {{ display:flex; gap:14px; align-items:center; margin-bottom:12px; }}
#ficha .hd img {{ width:64px; height:64px; border-radius:50%; border:3px solid var(--mag); background:var(--card2); }}
#ficha h3 {{ margin:0; font-size:22px; }}
#ficha .meta {{ color:var(--muted); font-size:13px; }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(240px,1fr)); gap:6px 22px; }}
.stat {{ display:flex; justify-content:space-between; border-bottom:1px dashed var(--line); padding:4px 0; }}
.stat em {{ font-style:normal; font-size:12px; margin-left:8px; }}
.up {{ color:var(--a4); }} .down {{ color:var(--a1); }} .eq {{ color:var(--muted); }}
img.full {{ width:100%; height:auto; display:block; border-radius:16px; border:1px solid var(--line); }}
.duo {{ display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1.6fr); gap:16px; align-items:start; }}
@media (max-width:900px) {{ .duo {{ grid-template-columns:1fr; }} }}
.radares {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:16px; }}
figure {{ margin:0; }} figure img {{ width:100%; border-radius:16px; border:1px solid var(--line); display:block; }}
.card {{ background:var(--card); border:1px solid var(--line); border-radius:16px; padding:18px 22px; }}
.card li {{ margin:6px 0; color:#d9d5f5; }} .card b {{ color:var(--ink); }}
a {{ color:var(--mag); }}
footer {{ margin-top:40px; padding:22px 0 40px; border-top:1px solid var(--line); color:var(--muted); font-size:13px;
  display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; }}
footer b {{ color:var(--mag); }}
</style>
</head>
<body>
<div class="topbar"></div>
<header><div class="wrap">
  <div class="kick">SUBTMAXI · SCOUTING REPORT</div>
  <h1>Quem substitui <em>Maxi Araújo</em>?</h1>
  <p>Base de dados estilo Football Manager · 10 laterais/alas esquerdos realistas para o Sporting CP · dados FotMob a {sx.DATA_RECOLHA}</p>
  <div class="autor">Análise de <b>Hugo Pinheiro</b></div>
</div></header>

<main class="wrap">
  <h2>Pódio</h2>
  <div class="podio">{podio}</div>

  <h2>Top 10 · base de dados</h2>
  <div class="scroll"><table id="tab">
    <thead><tr><th>#</th><th>Jogador</th><th>Nac.</th><th>Idade</th><th>Pé</th><th>Posições</th>
    <th>Valor</th><th title="Habilidade atual (estimativa)">HA</th><th title="Potencial (estimativa)">PA</th>
    {cab_attr}<th>Semelh.</th><th>Qualid.</th><th>Viab.</th><th>Score</th></tr></thead>
    <tbody>{linhas}</tbody>
  </table></div>
  <p class="hint">Clica num jogador para abrir a ficha comparada com o Maxi. Clica num cabeçalho para ordenar.</p>
  <div class="legend">Atributos 1–20:
    <span><b class="a1">≤7</b>fraco</span><span><b class="a2">8–10</b>razoável</span>
    <span><b class="a3">11–13</b>bom</span><span><b class="a4">14–16</b>muito bom</span>
    <span><b class="a5" style="padding:0 5px">17+</b>excelente</span></div>
  <div id="ficha"></div>

  <h2>Visuais</h2>
  <div class="duo">
    <img class="full" src="{capa}" alt="Capa: top 10 substitutos com fotos e score">
    <img class="full" src="{mapa}" alt="Rede de semelhança no relvado com Maxi Araújo ao centro">
  </div>

  <h2>Maxi Araújo vs. top 3</h2>
  <div class="radares">{radares}</div>

  <h2>Metodologia</h2>
  <div class="card"><ul>
    <li><b>Semelhança (45%)</b>: quão parecido é o estilo com o do Maxi, em 13 métricas por 90' (dribles, toques na área, ocasiões, xA, xG, cruzamentos, desarmes, recuperações…). Penalização de 10% para quem é destro.</li>
    <li><b>Qualidade (35%)</b>: atributos mais importantes para o papel do Maxi (70%) + nota FotMob (30%), ajustada à força da liga.</li>
    <li><b>Viabilidade (20%)</b>: se é uma compra realista para o Sporting. Penaliza valor de mercado acima de 8 M€, idade fora dos 21–25 anos e menos de 700 minutos jogados.</li>
    <li><b>Atributos 1–20, HA e PA</b> são estimativas calculadas a partir das estatísticas, comparando estes jogadores entre si. Não são os valores oficiais do Football Manager.</li>
    <li><b>Excluídos</b>: Mats Rots, Kaiki, Hadjam e Methalie, que já mudaram de clube; Jordan Bos, que está lesionado; Medina, Javi López e Gabri Martínez, por terem poucos minutos; Moncef Zekri, que já é do Sporting.</li>
    <li><b>Limitações</b>: alguns totais do FotMob podem incluir jogos de outras competições. Os valores de mercado são os do FotMob, e o coeficiente de cada liga é uma estimativa.</li>
  </ul></div>
</main>
<footer class="wrap"><span>© <b>Hugo Pinheiro</b> · SUBTMAXI</span>
  <span>Dados, fotos e emblemas: FotMob ({sx.DATA_RECOLHA})</span></footer>

<script>
const FICHAS = {json.dumps(fichas, ensure_ascii=False)};
const REF = {json.dumps(sx.REF, ensure_ascii=False)};
const ficha = document.getElementById('ficha');
function esc(s) {{ const d = document.createElement('div'); d.textContent = s; return d.innerHTML; }}
document.querySelectorAll('#tab tbody tr').forEach(tr => tr.addEventListener('click', () => {{
  const nome = tr.dataset.j, f = FICHAS[nome];
  const linhas = Object.entries(f.stats).map(([k, v]) => {{
    let cmp = '';
    if (nome !== REF) {{
      const r = f.ref[k], cls = v > r ? 'up' : v < r ? 'down' : 'eq';
      cmp = `<em class="${{cls}}">Maxi ${{r}}</em>`;
    }}
    return `<div class="stat"><span>${{esc(k)}}</span><span><b>${{v}}</b>${{cmp}}</span></div>`;
  }}).join('');
  ficha.innerHTML = `<div class="hd"><img src="${{f.foto}}" alt=""><div><h3>${{esc(nome)}}</h3>
    <div class="meta">${{esc(f.clube)}} · época ${{esc(f.epoca)}} · contrato até ${{esc(f.contrato)}} ·
    <a href="${{esc(f.fonte)}}" target="_blank" rel="noopener">perfil FotMob</a></div></div></div>
    <div class="grid">${{linhas}}</div>`;
  ficha.style.display = 'block';
  ficha.scrollIntoView({{behavior: 'smooth', block: 'nearest'}});
}}));
document.querySelectorAll('#tab th').forEach((th, i) => th.addEventListener('click', () => {{
  const tb = document.querySelector('#tab tbody');
  const rows = [...tb.rows].filter(r => !r.classList.contains('ref'));
  const asc = th.dataset.asc !== '1'; th.dataset.asc = asc ? '1' : '0';
  const val = r => {{ const c = r.cells[i]; const v = c.dataset.v ?? c.textContent.trim();
    const n = parseFloat(v); return isNaN(n) ? v : n; }};
  rows.sort((a, b) => {{ const x = val(a), y = val(b);
    return (x > y ? 1 : x < y ? -1 : 0) * (asc ? 1 : -1); }});
  rows.forEach(r => tb.appendChild(r));
}}));
</script>
</body>
</html>"""
    destino = out / "SUBTMAXI.html"
    destino.unlink(missing_ok=True)
    destino.write_text(pagina, encoding="utf-8")
    print(f"HTML criado: {destino} ({destino.stat().st_size / 1e6:.1f} MB)")

    # versão para publicar como página no claude.ai (sem doctype/html/head/body)
    web = pagina
    for t in ['<!doctype html>\n', '<html lang="pt">\n', '<head>\n', '<meta charset="utf-8">\n',
              '<meta name="viewport" content="width=device-width, initial-scale=1">\n',
              '</head>\n', '<body>\n', '</body>\n', '</html>']:
        web = web.replace(t, "", 1)
    web = web.replace("<title>SUBTMAXI</title>",
                      '<title>SUBTMAXI</title>\n<meta name="claude:viewport-fit-sides" content="cover">', 1)
    web = '<title>SUBTMAXI</title>\n' + web.replace("<title>SUBTMAXI</title>\n", "", 1)
    (out / "SUBTMAXI_web.html").write_text(web, encoding="utf-8")


if __name__ == "__main__":
    main()

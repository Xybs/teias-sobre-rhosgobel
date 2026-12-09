"""Testa o salvamento: local, na conta (db simulado) e entre dois aparelhos."""
import json, os, pathlib, time
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
STORE = {}
errors = []
INIT = """
window.claude = { use: async (n) => {
  await new Promise(r => setTimeout(r, 300));
  if (n === 'user') return { id: async () => 'u1' };
  if (n !== 'db') return null;
  return { collection: (p) => ({ doc: (k) => ({
    get: async () => { const v = await window.cloudGet(p + '/' + k); return { exists: v !== null, data: () => v, metadata: {fromCache:false} }; },
    set: async (v) => { await window.cloudSet(p + '/' + k, v); }
  }) }) };
} };
"""


def device(browser):
    ctx = browser.new_context(viewport={"width": 390, "height": 844})
    ctx.expose_function("cloudGet", lambda k: STORE.get(k))
    ctx.expose_function("cloudSet", lambda k, v: STORE.__setitem__(k, v))
    ctx.add_init_script(INIT)
    page = ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: m.type == "error" and errors.append(m.text))
    return ctx, page


def cloud_state():
    v = STORE.get("data/users/u1/rhosgobel")
    return json.loads(v["S"]) if v else None


src = open(pathlib.Path(__file__).with_name("play.py"), encoding="utf-8").read().split("\nwith sync_playwright() as p:")[0]
ns = {"__file__": str(pathlib.Path(__file__).with_name("play.py"))}; exec(src, ns)
drain, explore, btn, title = ns["drain"], ns["explore"], ns["btn"], ns["title"]

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"])
    # Aparelho 1: começa, joga um pouco, salva e sai
    c1, d1 = device(b)
    d1.goto(URL); d1.wait_for_timeout(1200)
    assert "conta Claude" in d1.locator(".setup").inner_text()
    for n in ["Gimli", "Legolas", "Gandalf"]:
        d1.locator(f"[data-hp='{n}']").click()
    d1.locator("#go").click(); drain(d1)
    explore(d1, "T2"); drain(d1)
    d1.locator("#bm").click(); btn(d1, "Salvar e sair"); d1.wait_for_timeout(500)
    assert d1.locator("#cont").count(), "sem botão continuar depois de salvar e sair"
    print("aparelho 1:", d1.locator("#cont").inner_text(), "·", d1.locator("#cont + p").inner_text())
    st = cloud_state(); assert st and st["tiles"]["T2"]["x"], st
    print("conta: peça T2 explorada ok")

    # Aparelho 2: vazio, encontra a partida da conta e continua
    c2, d2 = device(b)
    d2.goto(URL)
    d2.wait_for_selector("#cont", timeout=5000)
    d2.locator("#cont").click(); d2.wait_for_timeout(300)
    assert not title(d2), title(d2)
    assert d2.locator("[data-ex='T3']").count() and not d2.locator("[data-ex='T2']").count()
    explore(d2, "T3"); drain(d2)
    d2.wait_for_timeout(1800)
    st = cloud_state(); assert st["tiles"]["T3"]["x"], "aparelho 2 não salvou na conta"
    print("aparelho 2 continuou e salvou na conta ok")

    # Aparelho 1 reabre: a da conta é mais nova
    d1.goto(URL); d1.wait_for_timeout(1500)
    d1.locator("#cont").click(); d1.wait_for_timeout(300)
    assert not d1.locator("[data-ex='T3']").count(), "aparelho 1 abriu a partida velha"
    print("aparelho 1 pegou a partida mais nova ok")

    # Apagar e recomeçar limpa a conta também
    d1.locator("#bm").click(); btn(d1, "Nova partida"); btn(d1, "Apagar e recomeçar")
    d1.wait_for_timeout(1800)
    assert not d1.locator("#cont").count()
    st = cloud_state(); assert not (st and st.get("h")), st
    d2.goto(URL); d2.wait_for_timeout(1500)
    assert not d2.locator("#cont").count(), "aparelho 2 ainda mostra partida apagada"
    print("apagar ok nos dois aparelhos")
    c1.close(); c2.close()

    # Sem conta: salva só no aparelho e continua depois de recarregar
    ctx = b.new_context(viewport={"width": 390, "height": 844}); pg = ctx.new_page()
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(URL)
    assert "neste aparelho" in pg.locator(".setup").inner_text()
    for n in ["Bilbo", "Arwen"]:
        pg.locator(f"[data-hp='{n}']").click()
    pg.locator("#go").click(); drain(pg)
    explore(pg, "T3"); drain(pg)
    pg.reload(); pg.wait_for_timeout(300)
    pg.locator("#cont").click()
    assert not pg.locator("[data-ex='T3']").count()
    print("sem conta: continuar depois de recarregar ok")
    b.close()
print("ERROS:", errors or "nenhum")

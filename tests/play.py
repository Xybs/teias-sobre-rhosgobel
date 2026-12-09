"""Joga 'Teias sobre Rhosgobel' no navegador: vitória, derrota por ameaça e derrota por herói caído."""
import json, os, pathlib, re, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
OUT = str(ROOT / "tests" / "shots")
KEY = "jime-rhosgobel-v2"
errors = []


def state(page):
    return json.loads(page.evaluate(f"localStorage.getItem('{KEY}')") or "null")


def sheet(page):
    s = page.locator(".scr:not([hidden]) .sheet")
    return s if s.count() else None


def title(page):
    s = sheet(page)
    return s.locator("h2").inner_text() if s else None


def btn(page, text):
    page.locator(".scr .sheet button", has_text=text).first.click()


def drain(page, fail=False, log=None, limit=80):
    """Passa por todas as telas na fila, escolhendo o caminho padrão."""
    for _ in range(limit):
        s = sheet(page)
        if not s:
            return
        t = s.locator("h2").inner_text()
        if log is not None:
            log.append(t)
        if s.locator("#tgo").count():
            small = s.locator(".test small").first.inner_text()
            m = re.search(r"(\d+) de (\d+) sucessos", small)
            need = int(m.group(2)) - int(m.group(1))
            for _ in range(0 if fail else need):
                s.locator(".step button[data-d='1']").click()
            s.locator("#tgo").click()
            continue
        if s.locator("button[data-r]").count():
            s.locator("button[data-r='0']" if fail else "button[data-r='1']").click()
            continue
        if s.locator("button[data-h]").count():
            s.locator("button[data-h]").first.click()
            continue
        chosen = False
        for label in ["Atacar", "Sim", "Continuar", "Explorar", "Confirmar", "Ver o mapa"]:
            b = s.locator("button", has_text=re.compile("^" + label + "$"))
            if b.count():
                b.first.click(); chosen = True; break
        if chosen:
            continue
        pri = s.locator("button.pri")
        if pri.count():
            pri.first.click(); continue
        s.locator("button").last.click()
    raise RuntimeError("fila não terminou")


def press(page, sel):
    el = page.locator(sel).first
    el.focus(); page.keyboard.press("Enter")


def tok(page, ev, action):
    press(page, f"[data-tk='{ev}']")
    assert title(page), "sem tela ao tocar ficha " + ev
    btn(page, action)


def explore(page, tid):
    press(page, f"[data-ex='{tid}']")
    assert title(page) == "Explorar?"
    btn(page, "Explorar")


def end_round(page, log=None):
    page.locator("#bs").click()
    assert title(page) == "Encerrar a Fase de Ação?"
    btn(page, "Confirmar")
    drain(page, log=log)


def new_game(page, n=3):
    page.goto(URL)
    page.evaluate("localStorage.clear()")
    page.goto(URL)
    assert page.locator("#go").is_disabled()
    for name in ["Aragorn", "Arwen", "Beorn", "Gimli", "Bilbo", "Dwalin"][:n]:
        page.locator(f"[data-hp='{name}']").click()
    assert not page.locator("#go").is_disabled()
    page.locator("#go").click()
    drain(page)


def win_run(page, shots):
    new_game(page)
    shots and page.screenshot(path=f"{OUT}/01-mapa.png")
    page.locator("[data-mb='hint']").click()
    page.locator("[data-hf='0']").click(force=True)
    assert page.locator("#mbar").is_visible()
    page.locator("[data-k='T1:4']").click(force=True)
    assert state(page)["hpos"][0] == "T1:4", state(page)["hpos"]
    page.locator("[data-hf='1']").click(force=True)
    page.locator("[data-k='T2:3']").click(force=True)
    assert title(page) == "Explorar?", title(page)
    btn(page, "Cancelar")
    assert state(page)["hpos"][1] == "T2:3"
    page.locator("#bu").click()
    assert state(page)["hpos"][1] == "T1:0", state(page)["hpos"]
    explore(page, "T2"); drain(page)
    explore(page, "T3"); drain(page)
    tok(page, "hrodwyn", "Conversar"); btn(page, "Mandá-la chamar os beornings"); drain(page)
    tok(page, "busca2", "Buscar")
    shots and page.screenshot(path=f"{OUT}/02-teste.png")
    drain(page)
    tok(page, "teias3", "Destruir"); seen = []; drain(page, log=seen)
    assert seen[:2] == ["Teias no riacho", "Elas descem"] or seen[0] == "Elas descem", seen
    assert state(page)["obj"] == 2, state(page)["obj"]
    rl = []; end_round(page, rl)
    shots and print("rodada 1:", rl)
    # ataque de herói contra a aranha
    page.locator("[data-eg]").first.click()
    btn(page, "Atacar")
    for _ in range(8):
        page.locator(".scr .step button[data-d='1']").click()
    page.locator("#kw-pierce").check()
    shots and page.screenshot(path=f"{OUT}/03-ataque.png")
    page.locator("#go").click(); drain(page)
    tok(page, "hildor", "Soltar"); drain(page)
    explore(page, "T5"); drain(page)
    tok(page, "tordo", "Soltar"); drain(page)
    assert state(page)["obj"] == 3
    end_round(page)
    tok(page, "casa", "Buscar"); drain(page)
    assert state(page)["obj"] == 4
    explore(page, "T7"); drain(page)
    end_round(page)
    explore(page, "T8"); drain(page)
    rl = []; end_round(page, rl)
    shots and print("rodada com Morlíth:", rl)
    shots and page.screenshot(path=f"{OUT}/04-morlith.png")
    tok(page, "eggs", "Destruir"); btn(page, "Quem interage está no espaço do Portador")
    seen = []; drain(page, log=seen)
    st = state(page)
    assert st["end"] and st["end"]["win"], (st["end"], seen)
    print("vitória ok · rodada", st["round"], "· ameaça", st["threat"], "· final:", seen[-1])


def lose_threat(page):
    new_game(page, 2)
    for r in range(40):
        end_round(page)
        st = state(page)
        if st["end"]:
            break
    assert st["end"] and not st["end"]["win"] and st["end"]["why"] == "threat", st["end"]
    print("derrota por ameaça ok · rodada", st["round"], "· ameaça", st["threat"])


def lose_hero(page):
    new_game(page, 4)
    page.locator("[data-hero='1']").click()
    btn(page, "Resistência final"); btn(page, "Dano")
    t = page.locator(".scr .test b").inner_text()
    assert t.endswith("; 1"), t
    drain(page, fail=True)
    st = state(page)
    assert st["heroes"][1]["out"] and st["heroes"][1]["ls"] == 1
    end_round(page)
    st = state(page)
    assert st["end"] and st["end"]["why"] == "hero", st["end"]
    print("derrota por herói ok")


pathlib.Path(OUT).mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"])
    for vw, vh, tag in [(390, 844, "celular"), (1024, 768, "tablet")]:
        ctx = b.new_context(viewport={"width": vw, "height": vh})
        page = ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: m.type == "error" and errors.append(m.text))
        print("==", tag)
        win_run(page, tag == "celular")
        if tag == "celular":
            lose_threat(page)
            lose_hero(page)
        ctx.close()
    b.close()
print("ERROS:", errors or "nenhum")

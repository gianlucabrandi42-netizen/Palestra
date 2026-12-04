"""Serie scritta in ritardo (04/12/2026): il recupero prima e dopo quella serie non si misura e non è "recupero lungo";
pulsante sul messaggio della pausa e sulla riga del recupero, con Annulla."""
import asyncio
from common import App, Check

SEED = r"""
(() => { const d = dayObj(), ex = d.ex.find(e => !e.nolog && e.sets.length >= 3), s = JSON.parse(JSON.stringify(current())), t = Date.now() - 900e3;
  s.ex[ex.key] = [{ kg: 40, reps: 10, at: t }, { kg: 40, reps: 8, at: t + 330e3, lr: 290 }, { kg: 40, reps: 8, at: t + 345e3 }];
  s.updatedAt = Date.now(); D.sessions[s.id] = s; save(); S.exOpen.add(ex.key); renderLog(); return ex.key; })()
"""

async def main():
    c = Check("Serie scritta in ritardo")
    async with App() as a:
        await a.js("S.view='log'; S.day=plan().days[0].id; S.date=todayISO(); render()"); await a.wait(200)
        k = await a.js(SEED); await a.wait(300)
        sel = f".ex[data-ex='{k}']"
        c.ok(await a.js(f"!!document.querySelector(\"{sel} .fb .lrok.late\")"), "pulsante «Scritta tardi» sul messaggio della pausa")
        c.ok(await a.js(f"!!document.querySelector(\"{sel} .rgap.red .rglate\")"), "pulsante sulla riga del recupero lungo")
        await a.js(f"document.querySelector(\"{sel} .rgap\").scrollIntoView({{block:'center'}})"); await a.wait(150)
        await a.pg.screenshot(path="/tmp/ritardo1.png")
        await a.js(f"document.querySelector(\"{sel} .fb .lrok.late\").click()"); await a.wait(250)
        c.ok(await a.js(f"current().ex['{k}'][1].late === true"), "serie segnata in ritardo")
        c.ok(await a.js(f"!lrOn(current().ex['{k}'][1])"), "non è più recupero lungo")
        gaps = await a.js(f"[...document.querySelectorAll(\"{sel} .rgap\")].map(g => g.hidden ? 'nascosta' : g.className + ':' + g.textContent)")
        c.ok(gaps[0].startswith("rgap late") and gaps[1] == "nascosta", f"righe del recupero: non misurato / nascosta ({gaps})")
        await a.pg.screenshot(path="/tmp/ritardo2.png")
        await a.js(f"document.querySelector(\"{sel} .rgap.late .rglate\").click()"); await a.wait(250)
        c.ok(await a.js(f"!current().ex['{k}'][1].late && lrOn(current().ex['{k}'][1])"), "Annulla rimette tutto")
        c.done(a.errs)
asyncio.run(main())

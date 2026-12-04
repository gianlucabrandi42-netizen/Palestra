"""Questa settimana con le frecce (04/12/2026): si torna alle settimane prima, si vede cosa è stato fatto, si apre una seduta
passata, si segna una pausa su quella settimana e si torna a oggi."""
import asyncio
from common import App, Check

SEED = r"""
(() => { const p = plan(), last = prevMon(weekStart(todayISO())); let t = Date.now() - 864e5 * 9;
  [0, 1].forEach(k => { const d = p.days[k], date = isoAdd(last, k * 2), s = { id: `PB_${p.id}_${d.id}_${date}`, gym: "PB", plan: p.id, day: d.id, date, ex: {}, updatedAt: t };
    d.ex.forEach(e => { if (e.nolog) { s.circ = { ...(s.circ || {}), [e.circ]: 3 }; return; } s.ex[e.key] = e.sets.map(x => ({ kg: 25, reps: parseInt(x.t) || 10, at: (t += 120000) })); }); D.sessions[s.id] = s; });
  save(); return last; })()
"""

async def main():
    c = Check("Settimane")
    async with App() as a:
        last = await a.js(SEED)
        await a.js("S.view='log'; S.gym='PA'; S.day=plan().days[0].id; S.date=todayISO(); render()"); await a.wait(300)
        c.ok(await a.js("document.querySelector('#week [data-wk=\"1\"]').disabled"), "freccia avanti spenta sulla settimana in corso")
        await a.js("document.querySelector('#week [data-wk=\"-1\"]').click()"); await a.wait(200)
        txt = await a.js("document.getElementById('week').textContent")
        c.ok("Settimana scorsa" in txt and "fatti 2 di 3" in txt, f"settimana scorsa: fatti 2 di 3 ({txt[:120]})")
        c.ok(await a.js("document.querySelectorAll('#week .wk.done').length") == 2, "due giorni fatti")
        await a.pg.screenshot(path="/tmp/settimane.png")
        await a.js("document.querySelector('#week [data-sd]').click()"); await a.wait(300)
        c.ok(await a.js(f"S.date === '{last}' && S.gym === 'PB'"), "tocco sul giorno fatto = apre quella seduta")
        c.ok(await a.js("S.wkOff === -1 && document.getElementById('week').textContent.includes('Settimana scorsa')"), "resta sulla settimana scelta")
        await a.js("document.getElementById('awBtn').click()"); await a.wait(500)
        c.ok(await a.js(f"document.getElementById('awFrom').value === '{last}'"), "pausa precompilata con quella settimana")
        await a.js("document.getElementById('awSave').click()"); await a.wait(300); await a.js("closeSheet()"); await a.wait(300)
        c.ok(await a.js("D.away.length === 1 && weekAway(prevMon(weekStart(todayISO())))"), "pausa segnata su quella settimana")
        c.ok(await a.js("document.getElementById('week').textContent.includes('settimana di vacanza')"), "la settimana mostra la vacanza")
        await a.js("document.querySelector('#week [data-wk=\"-1\"]').click()"); await a.wait(200)
        c.ok(await a.js("S.wkOff === -2 && document.getElementById('week').textContent.includes('nessun allenamento')"), "due settimane fa: nessun allenamento")
        await a.js("document.getElementById('wkNow').click()"); await a.wait(300)
        c.ok(await a.js("S.wkOff === 0 && S.date === todayISO() && document.getElementById('week').textContent.includes('Questa settimana')"), "torna a oggi")
        c.done(a.errs)
asyncio.run(main())

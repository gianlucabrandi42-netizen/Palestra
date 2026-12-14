"""Recupero di un giorno saltato (14/12/2026): la settimana scorsa G1 e G2 fatti, G3 no; questa settimana la seduta di G3
fatta oggi può contare per la settimana scorsa (s.rec), che diventa completa, mentre questa resta da completare."""
import asyncio
from common import App, Check

SEED = r"""
(() => { const p = plan(), last = prevMon(weekStart(todayISO())); let t = Date.now() - 864e5 * 9;
  [0, 1].forEach(k => { const d = p.days[k], date = isoAdd(last, k * 2), s = { id: `PB_${p.id}_${d.id}_${date}`, gym: "PB", plan: p.id, day: d.id, date, ex: {}, updatedAt: t };
    d.ex.forEach(e => { if (e.nolog) { s.circ = { ...(s.circ || {}), [e.circ]: 3 }; return; } s.ex[e.key] = e.sets.map(x => ({ kg: 25, reps: parseInt(x.t) || 10, at: (t += 120000) })); }); D.sessions[s.id] = s; });
  save(); return last; })()
"""
FILL = r"""
(() => { const s = JSON.parse(JSON.stringify(current())), d = dayObj(); let t = Date.now() - 3600e3;
  d.ex.forEach(e => { if (e.nolog) { s.circ = { ...(s.circ || {}), [e.circ]: 3 }; return; } s.ex[e.key] = e.sets.map(x => ({ kg: 30, reps: parseInt(x.t) || 10, at: (t += 120000) })); });
  s.updatedAt = Date.now(); D.sessions[s.id] = s; save(); render(); })()
"""

async def main():
    c = Check("Recupero")
    async with App() as a:
        last = await a.js(SEED)
        g3 = await a.js("plan().days[2].id")
        await a.js("S.view='log'; S.gym='PA'; S.day=plan().days[0].id; S.date=todayISO(); render()"); await a.wait(300)
        await a.js("document.querySelector('#week [data-wk=\"-1\"]').click()"); await a.wait(200)
        await a.js(f"document.querySelector('#week .wk[data-d=\"{g3}\"]').click()"); await a.wait(200)
        c.ok(await a.js("!!document.getElementById('wmRec') && !!document.getElementById('wmDate')"), "tocco sul giorno non fatto: Recuperalo oggi / L'avevo fatto")
        await a.pg.screenshot(path="/tmp/recupero1.png")
        await a.js("document.getElementById('wmRec').click()"); await a.wait(300)
        c.ok(await a.js(f"S.wkOff === 0 && S.day === '{g3}' && S.date === todayISO() && current().rec === '{last}'"), "apre oggi il giorno saltato, segnato come recupero")
        c.ok(await a.js("document.getElementById('pauseNag').textContent.includes('Recupero di')"), "avviso del recupero nella seduta")
        await a.js(FILL); await a.wait(300)
        c.ok(await a.js(f"weekStatus(prevMon(weekStart(todayISO()))).every(x => x.done)"), "la settimana scorsa diventa completa")
        c.ok(await a.js(f"weekFull(prevMon(weekStart(todayISO())))"), "conta per le settimane di fila")
        c.ok(await a.js(f"!weekStatus().find(x => x.d.id === '{g3}').done"), "questa settimana G3 resta da fare")
        c.ok(await a.js("weekReview(prevMon(weekStart(todayISO()))).missing.length === 0"), "punto della settimana scorsa: nessun giorno mancante")
        c.ok(await a.js("document.getElementById('week').textContent.includes('recupero della settimana')"), "questa settimana mostra il recupero")
        await a.pg.screenshot(path="/tmp/recupero2.png")
        await a.js("document.getElementById('recOff').click()"); await a.wait(300)
        c.ok(await a.js(f"!current().rec && weekStatus().find(x => x.d.id === '{g3}').done"), "Annulla: conta di nuovo per questa settimana")
        # caso senza passare dalle settimane: la domanda compare da sola
        await a.js("D.prefs.recNo = {}; save(); renderLog()"); await a.wait(200)
        c.ok(await a.js("!!document.getElementById('recOn')"), "domanda: questa seduta è il recupero?")
        await a.js("document.getElementById('recOn').click()"); await a.wait(300)
        c.ok(await a.js(f"current().rec === '{last}'"), "Sì, recupero")
        # L'avevo fatto: apre quel giorno con la data di quella settimana
        await a.js("setRec(null); S.wkOff=-1; renderWeek()"); await a.wait(200)
        await a.js("const s=current(); delete D.sessions[s.id]; save(); render()"); await a.wait(200)
        await a.js("S.wkOff=-1; renderWeek()"); await a.wait(200)
        await a.js(f"document.querySelector('#week .wk[data-d=\"{g3}\"]').click()"); await a.wait(200)
        await a.js("document.getElementById('wmDate').click()"); await a.wait(300)
        c.ok(await a.js(f"S.day === '{g3}' && S.date === isoAdd('{last}', 6)"), "L'avevo fatto: data di quella settimana")
        c.done(a.errs)
asyncio.run(main())

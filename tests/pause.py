"""Pause per vacanza o malattia (04/12/2026): le settimane in pausa non rompono le settimane di fila, il punto della settimana
non segnala giorni mancanti, la scheda non invecchia, il rientro dice il motivo; riquadro per segnarle e toglierle."""
import asyncio
from common import App, Check

# 3 settimane complete (3 giorni) con in mezzo una settimana di vacanza: settimane di fila = 2 (+ quella di pausa non conta)
SEED = r"""
(() => { const p = plan(), cur = weekStart(todayISO()); let t = Date.now() - 864e5 * 40;
  const full = mon => p.days.forEach((d, k) => { const date = isoAdd(mon, k), s = { id: `PA_${p.id}_${d.id}_${date}`, gym: "PA", plan: p.id, day: d.id, date, ex: {}, note: "", updatedAt: t };
    d.ex.forEach(e => { if (e.nolog) { s.circ = { ...(s.circ || {}), [e.circ]: 3 }; return; } s.ex[e.key] = e.sets.map(x => ({ kg: 20, reps: parseInt(x.t) || 10, at: (t += 120000) })); }); D.sessions[s.id] = s; });
  const w1 = prevMon(prevMon(prevMon(cur))), w2 = prevMon(prevMon(cur)), w3 = prevMon(cur);
  full(w1); full(w3); save(); return [w1, w2, w3]; })()
"""

async def main():
    c = Check("Pause")
    async with App() as a:
        w1, w2, w3 = await a.js(SEED)
        st0 = await a.js("streakInfo().best")
        c.ok(st0 == 1, f"senza pausa la settimana vuota rompe la serie (record {st0})")
        await a.js(f"addAway('{w2}', isoAdd('{w2}', 6), 'vac')")
        st = await a.js("streakInfo()")
        c.ok(st["best"] == 2 and st["n"] >= 1, f"con la vacanza la serie continua ({st})")
        R = await a.js(f"(() => {{ const R = weekReview('{w2}'); return {{ t: reviewTitle(R)[1], miss: R.missing.length, act: reviewActions(R).map(x => x[1]) }}; }})()")
        c.ok(R["t"] == "Settimana di vacanza" and R["miss"] == 0, f"punto della settimana di vacanza ({R})")
        # scheda: giorni di pausa non contati
        age = await a.js("(() => { const p = plan(); const was = p.from; p.from = isoAdd(todayISO(), -20); D.away = [{ id: 'x', from: isoAdd(todayISO(), -10), to: isoAdd(todayISO(), -6), why: 'sick' }]; const h = planAge(); p.from = was; return h; })()")
        c.ok("Scheda da 16 giorni" in age and "5 gg di pausa" in age, "età della scheda senza i giorni di pausa")
        # rientro dopo 12 giorni: motivo e pulsanti
        await a.js("D.away = []; for (const k in D.sessions) delete D.sessions[k]; (() => { const p = plan(), d = p.days[0], date = isoAdd(todayISO(), -12), s = { id: `PA_${p.id}_${d.id}_${date}`, gym: 'PA', plan: p.id, day: d.id, date, ex: {}, updatedAt: 1 }; const e = d.ex.find(x => !x.nolog); s.ex[e.key] = [{ kg: 30, reps: 10 }]; D.sessions[s.id] = s; save(); })()")
        await a.js("S.view='log'; S.gym='PA'; S.day=plan().days[0].id; S.date=todayISO(); render()"); await a.wait(300)
        c.ok(await a.js("!!document.getElementById('awSick')"), "rientro: pulsanti vacanza / malato")
        await a.js("document.getElementById('awSick').click()"); await a.wait(300)
        c.ok(await a.js("D.away.length === 1 && D.away[0].why === 'sick' && D.away[0].from === isoAdd(todayISO(), -11) && D.away[0].to === isoAdd(todayISO(), -1)"), "pausa segnata dall'ultimo allenamento a ieri")
        c.ok(await a.js("document.getElementById('pauseNag').textContent.includes('(malattia)')"), "rientro col motivo")
        # riquadro delle pause
        await a.js("document.getElementById('awBtn').click()"); await a.wait(500)
        c.ok(await a.js("document.querySelector('#isheet .aw-l li') !== null"), "riquadro con le pause segnate")
        await a.pg.screenshot(path="/tmp/pause.png")
        await a.js("document.getElementById('awNew') && document.getElementById('awNew').click()"); await a.wait(150)
        await a.js("document.querySelector('#isheet [data-q=\"w\"]').click()"); await a.wait(150)
        await a.js("document.getElementById('awSave').click()"); await a.wait(300)
        c.ok(await a.js("D.away.length === 2 && D.away[1].from === weekStart(todayISO())"), "nuova pausa «questa settimana»")
        c.ok(await a.js("document.getElementById('week').textContent.includes('fino al')"), "Questa settimana: in vacanza fino al…")
        await a.js("document.querySelector('#isheet [data-del]').click()"); await a.wait(200)
        c.ok(await a.js("D.away.length === 1"), "pausa tolta")
        c.ok(await a.js("ptReport().includes('Pause: malattia')"), "nel report per il PT")
        c.done(a.errs)
asyncio.run(main())

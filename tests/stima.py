"""≈ Kg stimati (17/12/2026): esercizio mai fatto in questa palestra → stima dall'altra palestra col fattore palestra,
dai kg della scheda o dal sostituto; per un sostituto senza storico, dall'esercizio originale."""
import asyncio
from common import App, Check

SEED = r"""
(() => { const p = plan(), d = p.days[0], mk = (g, date, kgs) => { const s = { id: `${g}_${p.id}_${d.id}_${date}`, gym: g, plan: p.id, day: d.id, date, ex: {}, updatedAt: 1 };
    d.ex.forEach((e, j) => { if (e.nolog || kgs[j] == null) return; s.ex[e.key] = e.sets.map(x => ({ kg: kgs[j], reps: parseInt(x.t) || 10 })); }); D.sessions[s.id] = s; };
  const t = todayISO(), a = isoAdd(t, -9), b = isoAdd(t, -5);
  // esercizio 0 e 1 in tutte e due le palestre (Green più leggera del 20%), esercizio 2 solo a Sparta
  mk("PB", a, [50, 20, 15]); mk("PA", b, [40, 16, null]);
  d.ex.forEach(e => delete e.ref); save(); return [d.ex[0].key, d.ex[1].key, d.ex[2].key, d.ex[3].key]; })()
"""

async def main():
    c = Check("Stima")
    async with App() as a:
        k = await a.js(SEED)
        await a.js("S.view='log'; S.gym='PA'; S.day=plan().days[0].id; S.date=todayISO(); render()"); await a.wait(300)
        e = await a.js(f"estKg(plan().days[0].ex[2], 'PA', todayISO())")
        c.ok(e and "Sparta" in e["why"] and "−20%" in e["why"], f"stima dall'altra palestra col fattore ({e and e['why']})")
        # 15 kg × reps target a Sparta → con fattore 0,8 e −5% sotto i 12 kg
        c.ok(e and all(0 < x <= 15 * 0.8 for x in e["kgs"]), f"kg stimati prudenti ({e and e['kgs']})")
        c.ok(await a.js(f"estKg(plan().days[0].ex[0], 'PA', todayISO()) && true"), "funzione chiamabile anche con storico")
        c.ok(await a.js(f"!estKg(plan().days[0].ex[3], 'PA', todayISO())"), "nessun riferimento = nessuna stima")
        await a.js(f"plan().days[0].ex[3].ref = {{ PB: 30 }}; GFC.clear()")
        e3 = await a.js(f"estKg(plan().days[0].ex[3], 'PA', todayISO())")
        c.ok(e3 and abs(e3["kgs"][0] - 24) < 1.01, f"kg della scheda dell'altra palestra col fattore ({e3 and e3['kgs']})")
        await a.js(f"S.exOpen.add('{k[2]}'); renderLog()"); await a.wait(300)
        txt = await a.js(f"document.querySelector('.ex[data-ex=\"{k[2]}\"]').textContent")
        c.ok("≈" in txt and "Kg stimati" in txt, "nella scheda: ≈ kg e la riga del consiglio")
        ph = await a.js(f"document.getElementById('kg-{k[2]}-0').placeholder")
        c.ok(ph and ph != "kg", f"segnaposto dei kg con la stima ({ph})")
        es = await a.js(f"estKg(plan().days[0].ex[0], 'PA', todayISO(), 'Chest press Panatta')")
        c.ok(es and "dal tuo" in es["why"], f"sostituto senza storico: stima dall'originale ({es and es['why']})")
        await a.pg.screenshot(path="/tmp/stima.png", full_page=False)
        c.done(a.errs)
asyncio.run(main())

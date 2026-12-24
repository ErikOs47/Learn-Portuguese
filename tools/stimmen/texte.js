/* Schritt 1: Alles sammeln, was die App vorliest. Ergebnis: texte.json mit [Schlüssel, Text, Stimme, Art]
   Aufruf im Repo-Ordner:  python3 -m http.server 8765 &   dann   node tools/stimmen/texte.js ZIELORDNER */
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(), c = await b.newContext({ serviceWorkers: 'block' }), p = await c.newPage();
  await p.goto(process.env.PICOPA_URL || 'http://localhost:8765/index.html'); await p.waitForTimeout(500);
  const r = await p.evaluate(() => {
    const M = {}, add = (t, v, art) => {
      t = spk(t).replace(/\s*\+ Infinitiv/, ''); if (!t || !/[a-zà-ÿ]/i.test(t) || /[äöüß„“]/.test(t)) return;
      const k = (v || '') + '|' + t; if (!M[k]) M[k] = { t, v, art };
    };
    LS.forEach(l => {
      (l.pod || []).forEach((x, i) => add(x[0], i % 2 ? 'm' : 'f', 'pod'));
      l.ex.forEach(e => { if (e.k === 'c') add(e.s || e.p, '', 'karte'); if ('ldo'.includes(e.k)) add(e.p, '', 'satz'); if (e.k === 'r') add(e.x, '', 'lesen') });
    });
    DL.forEach(d => d.tn.forEach(t => add(t.b, 'm', 'dialog'))); ST.forEach(s => add(s.x.replace(/\n/g, ' '), 'f', 'geschichte'));
    PHR.forEach(x => add(x[1], '', 'floskel')); PK.forEach(k => k.w.forEach(w => add(w[0], '', 'karte'))); PRX.forEach(x => add(x[0], '', 'karte')); BRT.forEach(x => x[0] === 'Aussprache' || add(x[1], '', 'karte'));
    Object.keys(CT).forEach(k => CT[k].q.forEach(q => add(q[0], 'm', 'chat')));
    Object.keys(VB).forEach(v => add(PL.map((x, i) => x.split(' / ')[0] + ' ' + VB[v][1][i]).join('. '), '', 'verb'));
    ['Parabéns!'].forEach(x => add(x, 'f', 'satz')); add('Olá! Eu sou a Rita. Vamos aprender português juntos?', 'f', 'satz'); add('Olá! Eu sou o Pedro. Vamos aprender português juntos?', 'm', 'satz');
    /* einzelne Wörter zum Antippen in Texten */
    const W = {}, ww = t => t.split(/\s+/).forEach(w => { w = w.replace(/[.,!?;:"“”()¿¡…–]/g, ''); if (w && !/\d/.test(w)) W[w] = 1; });
    LS.forEach(l => { (l.pod || []).forEach(x => ww(x[0])); l.ex.forEach(e => { if (e.k === 'r') ww(e.x) }) }); ST.forEach(s => ww(s.x.toLowerCase()));
    Object.keys(W).forEach(w => add(w, '', 'wort'));
    const weib = /\b(obrigada|cansada|ocupada|atrasada|constipada|perdida|satisfeita|roubada|preocupada|sozinha)\b|\b[Ss]ou (a|uma) (?!favor)/i, mann = /\b(obrigado|cansado|ocupado|atrasado|constipado|perdido|satisfeito|roubado|preocupado|sozinho)\b|\b[Ss]ou o /i, S = {};
    return Object.values(M).map(x => {
      let v = x.v; if (!v) { const f = weib.test(x.t), m = mann.test(x.t); v = f && !m ? 'f' : m && !f ? 'm' : parseInt(auHash(x.t).slice(0, 4), 36) % 2 ? 'm' : 'f' }
      return [auHash(v + '|' + x.t), x.t, v, x.art];
    }).filter(x => { const doppelt = S[x[0]]; S[x[0]] = 1; return !doppelt });
  });
  fs.writeFileSync(process.argv[2] + '/texte.json', JSON.stringify(r)); const n = {}; r.forEach(x => n[x[3]] = (n[x[3]] || 0) + 1); console.log(r.length, n); await b.close();
})();

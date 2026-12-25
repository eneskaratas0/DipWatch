// Yerel kavram dizini ve çok dilli olay vektörleriyle komşu araması.
"use strict";
const Anlam = (() => {
  const normalize = text => text.toLocaleLowerCase("tr").replace(/ı/g,"i")
    .normalize("NFD").replace(/\p{M}/gu,"").replace(/[^\p{L}\p{N}]+/gu," ").trim();
  const dictionary = new Map();
  for (const group of [
    "ateşkes truce ceasefire", "müzakere negotiation negotiations talks görüşme görüşmeler",
    "yaptırım yaptırımlar sanctions sanction ambargo embargo", "nükleer nuclear atom",
    "füze missile missiles", "ticaret trade", "gümrük tariff tariffs",
    "askeri military", "petrol oil", "enerji energy", "zirve summit", "diplomasi diplomacy",
    "seçim election elections", "savaş war", "barış peace", "sınır border", "göç migration",
    "saldırı attack attacks strike strikes", "insani humanitarian", "yardım aid assistance",
    "anlaşma treaty agreement deal", "güvenlik security", "savunma defence defense",
    "türkiye turkey turkish", "abd usa amerikan american", "rusya russia russian",
    "ukrayna ukraine ukrainian", "iran iranian", "israil israel israeli", "gazze gaza",
    "çin china chinese", "filistin palestine palestinian", "uaea iaea", "bm un"
  ]) {
    const [main,...aliases] = normalize(group).split(" ");
    for (const term of [main,...aliases]) dictionary.set(term,main);
  }
  function tokenize(text) {
    return normalize(text).replace(/\bcease fire\b/g,"ceasefire")
      .replace(/\bunited states\b/g,"usa").replace(/\bunited nations\b/g,"un")
      .split(" ").filter(Boolean).map(word => {
        if (dictionary.has(word)) return dictionary.get(word);
        const stem = word.replace(/(lari|leri|lar|ler|nin|nun|nda|nde|si|su|ini|unu|yi|yu)$/,"");
        return dictionary.get(stem) || word;
      });
  }
  const vectors = new WeakMap(), docs = new WeakMap();
  function vector(r) {
    if (vectors.has(r)) return vectors.get(r);
    const code = r.anlam?.kod;
    if (!code || !r.anlam.model || code.length > 16384) return null;
    try {
      const raw = atob(code);
      const v = Float32Array.from(raw,ch => (ch.charCodeAt(0) << 24) >> 24);
      const norm = Math.sqrt(v.reduce((sum,x)=>sum+x*x,0));
      if (!norm) return null;
      for (let i=0;i<v.length;i++) v[i] /= norm;
      vectors.set(r,v);
      return v;
    } catch { return null; }
  }
  function similarity(a,b) {
    if (!a.anlam || a.anlam.model !== b.anlam?.model) return 0;
    const x = vector(a), y = vector(b);
    if (!x || !y || x.length !== y.length) return 0;
    let sum = 0;
    for (let i=0;i<x.length;i++) sum += x[i]*y[i];
    return Math.min(1,sum);
  }
  function doc(r) {
    if (docs.has(r)) return docs.get(r);
    const title = [r.baslik,...(r.ulkeler||[]),...(r.aktorler||[]),...(r.konular||[])].join(" ");
    const text = [title,r.ozet,r.bolge,...(r.kaynaklar||[]).map(k=>k[1])].join(" ");
    const value = {title:new Set(tokenize(title)), text:new Set(tokenize(text)),
      notes:new Set(tokenize([r.not,r.klasor,...(r.etiket||[])].join(" "))), raw:normalize(title)};
    docs.set(r,value);
    return value;
  }
  function noteMatch(a,b) {
    const x = doc(a), y = doc(b);
    const common = new Set();
    for (const [p,q] of [[x,y],[y,x]]) for (const term of p.notes) {
      if (term.length >= 4 && (q.title.has(term) || q.notes.has(term)) &&
          !["icin","olan","daha","with","that","from","sonra","olarak"].includes(term)) common.add(term);
    }
    return [...common].slice(0,3);
  }
  const threshold = .76;
  function search(query, saved, catalog) {
    const terms = [...new Set(tokenize(query))];
    const out = new Map(), all = new Map(catalog);
    if (!terms.length) return out;
    for (const r of saved) all.set(r.id,r);
    const seeds = [];
    const phrase = normalize(query);
    for (const r of all.values()) {
      const d = doc(r);
      if (!terms.every(t => d.text.has(t) || d.notes.has(t))) continue;
      const inTitle = terms.filter(t=>d.title.has(t)).length;
      const note = terms.some(t=>d.notes.has(t) && !d.text.has(t));
      const exact = (" "+d.raw+" ").includes(" "+phrase+" ");
      const score = 2 + inTitle/terms.length + Number(exact);
      out.set(r.id,{r,score,why:note?"Kişisel not veya etiket":exact?"Doğrudan eşleşme":"Kavram eşleşmesi"});
      if (inTitle === terms.length && vector(r)) seeds.push({r,score});
    }
    const anchors = seeds.sort((a,b)=>b.score-a.score).slice(0,4);
    for (const r of all.values()) {
      if (out.has(r.id)) continue;
      for (const seed of anchors) {
        const score = similarity(seed.r,r);
        if (score >= threshold && score > (out.get(r.id)?.score || 0)) {
          out.set(r.id,{r,score,why:"Benzer haber · " + seed.r.baslik.slice(0,80)});
        }
      }
    }
    return out;
  }
  function feed(box,results,saved) {
    box.replaceChildren();
    box.hidden = !results;
    if (!results) return;
    const ids = new Set(saved.map(x=>x.id));
    const items = [...results.values()].filter(x=>!ids.has(x.r.id)).sort((a,b)=>b.score-a.score);
    const details = document.createElement("details"), summary = document.createElement("summary");
    summary.textContent = "Akışta " + items.length + " eşleşme · arşiv filtrelerinden bağımsız";
    details.append(summary);
    for (const {r,why} of items.slice(0,20)) {
      const a = document.createElement("a"), p = document.createElement("p");
      a.href = "olay/" + r.id + ".html";
      a.textContent = r.baslik;
      p.textContent = r.tarih.slice(0,10) + " · " + why;
      details.append(p,a);
    }
    if (items.length > 20) details.append(" · İlk 20 sonuç gösteriliyor.");
    details.open = !saved.some(r=>results.has(r.id)) && items.length > 0;
    box.append(details);
  }
  return {similarity,threshold,search,noteMatch,feed};
})();
if (typeof module !== "undefined") module.exports = Anlam;
else window.DipWatchAnlam = Anlam;

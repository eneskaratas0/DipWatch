"use strict";
const Brifing = (() => {
  const day = 86400000;
  const zone = new Intl.DateTimeFormat("sv-SE",{timeZone:"Europe/Istanbul",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",second:"2-digit",hourCycle:"h23"});
  const stamp = ms => zone.format(ms).replace(",","");
  const norm = text => text.toLocaleLowerCase("tr").replace(/ı/g,"i").normalize("NFD")
    .replace(/\p{M}/gu,"").replace(/[^\p{L}\p{N}]+/gu," ").trim();
  const display = iso => iso.split("-").reverse().join(".");
  function build(rows, data, date, days, semantic) {
    const now = Date.parse(date);
    if (!Number.isFinite(now)) return null;
    const end = stamp(now), today = end.slice(0,10), hour = end.slice(11);
    const dates = Array.from({length:days},(_,i)=>stamp(now-i*day).slice(0,10)).reverse();
    const yesterday = stamp(now-day).slice(0,10);
    const stats = new Map(dates.map(d=>[d,0]));
    const countries = data.ulkeler.filter(x=>norm(x));
    const topics = data.konular.filter(x=>norm(x));
    const saved = new Map(data.kayitlar.map(x=>[x.id,x]));
    const matches = [], changes = new Map(), totals = new Map();
    const filters = [...new Set([...countries,...topics])];
    for (const f of filters) changes.set(f,[0,0]);
    let prev = 0, count = 0, prevSeen = false;
    for (const r of rows) {
      const t = Date.parse(r.tarih);
      if (!Number.isFinite(t) || t > now) continue;
      const local = stamp(t), d = local.slice(0,10);
      if (!stats.has(d) && d !== yesterday) continue;
      const previous = d === yesterday && local.slice(11) <= hour;
      if (d === yesterday) prevSeen = true;
      if (previous) prev++;
      if (d === today) count++;
      const text = " " + norm([r.baslik,r.bolge,...(r.ulkeler||[]),...(r.aktorler||[]),...(r.konular||[])].join(" ")) + " ";
      const has = v => text.includes(" " + norm(v) + " ");
      const interests = filters.filter(has);
      for (const label of interests) {
        if (d === today) changes.get(label)[0]++;
        if (previous) changes.get(label)[1]++;
      }
      if (!stats.has(d)) continue;
      stats.set(d,stats.get(d)+1);
      for (const label of interests) totals.set(label,(totals.get(label) || 0)+1);
      const tr = r.tr || has("Türkiye") || has("Turkey") || has("Turkish");
      const priority = r.puan || 0;
      const score = priority*3 + Math.min(5,Math.log2(1+r.sayi)) + (r.kritik?12:0) +
        (tr?2:0) + Math.min(interests.length,2)*4 - (r.incele?5:0);
      matches.push({r,t,score,tr,interests});
    }
    matches.sort((a,b)=>b.score-a.score || b.t-a.t);
    const links = [];
    for (const m of matches) {
      const old = saved.get(m.r.id);
      if (old && Date.parse(old.tarih) < m.t) links.push({...m,reason:"Kaydettiğin olay güncellendi"});
    }
    if (semantic && saved.size) {
      const history = [...saved.values()].sort((a,b)=>Date.parse(b.tarih)-Date.parse(a.tarih));
      for (const m of matches) {
        if (links.length >= 5) break;
        if (saved.has(m.r.id)) continue;
        let best = null, max = 0;
        for (const x of history) {
          if (!x.baslik || !(Date.parse(x.tarih) < m.t)) continue;
          const sim = semantic.similarity(x,m.r);
          if (sim >= semantic.threshold && sim > max) { max = sim; best = x; }
        }
        if (best) links.push({...m,reason:"Benzer eski kayıt · "+best.baslik});
      }
    }
    return {dates,stats,totals,today,hour,prev,prevSeen,count,changes,matches,links:links.slice(0,5)};
  }
  function mount(catalog,download) {
    const $ = id=>document.getElementById(id);
    const box = $("rapor"), date = $("brifing").dataset.tarih;
    const all = new Map(JSON.parse($("ek-olay").textContent).map(r=>[r.id,r]));
    $("ek-olay").remove();
    for (const [id,r] of catalog) all.set(id,r);
    let current, days = 1, report, title;
    function draw(data) {
      current = data;
      const result = build(all.values(),data,date,days,window.DipWatchAnlam);
      box.replaceChildren();
      report = [];
      function write(type,text,parent=box) {
        const node = document.createElement(type);
        node.textContent = text;
        parent.append(node);
        report.push(text);
        return node;
      }
      $("rapor-indir").disabled = !result;
      if (!result) { write("p","Üretim tarihi bulunamadı."); return; }
      const {dates,today,hour,stats,prev,prevSeen,count,changes,matches,links} = result;
      const archive = stamp(Date.now()).slice(0,10) !== today;
      title = "DipWatch-" + today + (days===1?"-gunluk":"-haftalik");
      report.push("DipWatch · "+(days===1?"Günlük":"Haftalık")+" stratejik brifing");
      write("p",(archive?"Arşiv · ":"")+(days===7?display(dates[0])+" – ":"")+display(today)+" · "+hour.slice(0,5)+" İstanbul");
      const total = [...stats.values()].filter(Boolean).length;
      write("strong",matches.length+" olay · "+matches.filter(m=>m.tr).length+" Türkiye bağlantısı · "+matches.filter(m=>m.interests.length).length+" ilgi eşleşmesi");
      if (days===7) {
        write("p",total+"/7 günde kayıt var. Eksik günler sıfır kabul edilmez.");
        const chart = write("div","",box);
        chart.className = "gun-cubuk";
        const peak = Math.max(...stats.values(),1);
        for (const [d,n] of stats) {
          const col = write("div","",chart);
          const bar = document.createElement("meter");
          bar.max = peak; bar.value = n;
          bar.setAttribute("aria-label",display(d)+" olay sayısı");
          if (n) col.append(bar);
          write("span",display(d).slice(0,5)+" · "+(n || "—"),col);
        }
      }
      write("h3","Önceki günle karşılaştırma");
      const delta = (a,b)=>a+" / "+b+" ("+(a>b?"+":"")+(a-b)+")";
      write("p",prevSeen ? display(today)+" / "+display(stamp(Date.parse(date)-day).slice(0,10))+
        " · "+hour.slice(0,5)+" saatine kadar · "+delta(count,prev) : "Önceki gün için kayıt yok. Karşılaştırma yapılamadı.");
      if (prevSeen) for (const [label,[a,b]] of changes) write("p",label+" · "+delta(a,b));
      write("small","Sayılar olayların son haber saatine göre hesaplanır. Geçmişteki akışın birebir görüntüsü değildir.");
      function section(label,items,empty) {
        write("h3",label);
        if (!items.length) { write("p",empty); return; }
        for (const {r,interests,reason} of items.slice(0,5)) {
          const item = write("div","");
          item.className = "brif-satir";
          const src = r.kaynaklar?.[0]?.[2];
          const local = catalog.has(r.id);
          const url = local ? "olay/"+r.id+".html" : /^https?:\/\//i.test(src) ? src : "";
          const a = write(url?"a":"strong",r.baslik,item);
          if (url) {
            a.href = url;
            if (!local) { a.target="_blank"; a.rel="noopener noreferrer"; a.append(" ↗"); }
            report.push(local ? "Olay #"+r.id : url);
            if (local && /^https?:\/\//i.test(src)) report.push(src);
          }
          write("small",[display(stamp(Date.parse(r.tarih)).slice(0,10)),r.sayi+" kaynak",
            r.puan ? r.puan+"/5" : "",r.incele?"İnceleme gerekli":"",r.kritik?"Kritik aday":"",
            interests.join(", "),reason].filter(Boolean).join(" · "),item);
        }
      }
      section("Öne çıkan gelişmeler",matches,"Bu dönem için kayıt yok.");
      section("Türkiye açısından",matches.filter(m=>m.tr),"Türkiye bağlantısı bulunan olay yok.");
      if (changes.size) {
        write("h3",days === 7 ? "Haftalık takip özeti" : "Günlük takip özeti");
        for (const label of changes.keys()) {
          write("p",label+" · "+(result.totals.get(label) || 0)+" eşleşme");
        }
      }
      section("Takip ettiklerin",matches.filter(m=>m.interests.length),
        changes.size?"Bu dönem için eşleşme yok.":"Favori ülke ve konularını seçerek brifingi kişiselleştir.");
      section("Arşivinden bağlantılar",links,"Daha eski kayıtlarla eşleşen gelişme yok.");
      write("small","Sıralama öncelik, kaynak sayısı, Türkiye bağlantısı, takip tercihleri ve inceleme uyarılarını dikkate alır. Her bölümde ilk beş olay gösterilir.");
    }
    for (const [id,n] of [["gunluk",1],["haftalik",7]]) $(id).onclick = () => {
      days=n;
      $("gunluk").setAttribute("aria-pressed",String(n===1));
      $("haftalik").setAttribute("aria-pressed",String(n===7));
      draw(current);
    };
    $("rapor-indir").onclick = () => download(title+".txt",report.join("\n"),"text/plain;charset=utf-8");
    document.querySelector('a[href="#takip"]').onclick = () => { $("takip").open = true; };
    return data => { if (data !== current) draw(data); };
  }
  return {build,mount};
})();
if (typeof module !== "undefined") module.exports = Brifing;
else window.DipWatchBrifing = Brifing;

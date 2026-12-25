// Kişisel veriler yalnızca bu origin'in yerel deposuna yazılır.
(() => {
  "use strict";
  const key = "dipwatch:arsiv:2", legacy = "dipwatch:kayitlar:1";
  const el = id => document.getElementById(id);
  const fold = s => s.toLowerCase().replace(/\u0307/g, "").replace(/ı/g, "i").trim();
  const split = s => [...new Set(s.split(",").map(v => v.trim()).filter(Boolean))];
  const strings = a => Array.isArray(a) && a.every(v => typeof v === "string");
  const validId = id => typeof id === "string" && /^\d+$/.test(id);
  const blank = id => ({id, not:"", etiket:[], klasor:""});
  const empty = () => ({surum:2, kayitlar:[], ulkeler:[], konular:[]});
  function validate(data) {
    if (data?.surum !== 2 || !Array.isArray(data.kayitlar) ||
        !strings(data.ulkeler) || !strings(data.konular)) throw Error();
    data.baglar ??= [];
    if (!Array.isArray(data.baglar)) throw Error();
    const ids = new Set();
    for (const r of data.kayitlar) {
      if (!validId(r?.id) || ids.has(r.id) || !strings([r.not,r.klasor]) || !strings(r.etiket)) throw Error();
      if (r.anlam != null && (!strings([r.anlam.model,r.anlam.kod]) || r.anlam.kod.length > 16384)) throw Error();
      ids.add(r.id);
      if (!strings(r.aktorler ?? []) || !strings(r.ulkeler ?? [])) throw Error();
      if (r.baslik === undefined) {
        if (["kaynaklar","konular","ozet","tarih","bolge"].some(k => k in r)) throw Error();
        continue;
      }
      if (!strings([r.baslik,r.ozet,r.tarih,r.bolge]) || !strings(r.ulkeler) ||
          !strings(r.konular) || !Array.isArray(r.kaynaklar) ||
          !r.kaynaklar.every(a => strings(a) && a.length === 3)) throw Error();
    }
    const pairs = new Set();
    for (const edge of data.baglar) {
      const {a,b,neden} = edge;
      const pair = [a,b].sort().join("-");
      if (!ids.has(a) || !ids.has(b) || a === b || typeof neden !== "string" || pairs.has(pair)) throw Error();
      pairs.add(pair);
    }
    return data;
  }
  function read() {
    const raw = localStorage.getItem(key);
    if (raw !== null) return validate(JSON.parse(raw));
    const data = empty();
    const old = JSON.parse(localStorage.getItem(legacy) || "[]");
    if (!Array.isArray(old) || !old.every(id => validId(String(id)))) throw Error();
    data.kayitlar = [...new Set(old.map(String))].map(blank);
    return validate(data);
  }
  function message(s) {
    if (el("bildirim")) el("bildirim").textContent = s;
    else window.alert(s);
  }
  let data = empty();
  const buttons = [...document.querySelectorAll(".kaydet[data-veri]")];
  const snapshots = new Map();
  for (const b of buttons) {
    const r = JSON.parse(b.dataset.veri);
    snapshots.set(r.id, r);
    b.dataset.id = r.id;
  }
  if (el("katalog")) {
    for (const r of JSON.parse(el("katalog").textContent)) snapshots.set(r.id, r);
    el("katalog").remove();
  }
  function enrich(d) {
    for (const r of d.kayitlar) {
      const original = snapshots.get(r.id);
      if (original?.anlam && !r.anlam && original.baslik === r.baslik && original.tarih === r.tarih) {
        r.anlam = original.anlam;
      }
      if (original && !r.baslik) {
        const {ulkeler, aktorler} = r;
        Object.assign(r, original);
        if (ulkeler) r.ulkeler = ulkeler;
        if (aktorler) r.aktorler = aktorler;
      } else if (original && original.baslik === r.baslik && r.aktorler === undefined) {
        r.aktorler = original.aktorler ?? [];
        r.ulkeler = [...new Set([...(r.ulkeler || []),...original.ulkeler])];
      }
    }
  }
  const find = id => data.kayitlar.find(r => r.id === id);
  window.arsivde = id => !!find(id);
  function sync() {
    for (const b of buttons) {
      const saved = window.arsivde(b.dataset.id);
      b.hidden = false;
      b.textContent = saved ? "Kayıtlı" : "Kaydet";
      b.setAttribute("aria-pressed", String(saved));
    }
    document.dispatchEvent(new Event("arsiv-degisti"));
  }
  function update(fn) {
    try {
      const next = read();
      enrich(next);
      fn(next);
      localStorage.setItem(key, JSON.stringify(validate(next)));
      data = next;
    } catch {
      message("Kaydedilemedi. Tarayıcı depolama iznini, boş alanı ve kayıt biçimini kontrol et.");
      return false;
    }
    sync();
    return true;
  }
  try {
    data = read();
    if (data.kayitlar.some(r => {
      const x = snapshots.get(r.id);
      return x && (!r.baslik || !r.aktorler || (!r.anlam && x.anlam && x.baslik === r.baslik && x.tarih === r.tarih));
    })) {
      update(() => {});
    }
  } catch { message("Arşiv okunamadı. Tarayıcı depolama iznini ve kayıt biçimini kontrol et."); }
  sync();
  function remove(id) {
    return confirm("Bu olayı ve kişisel notlarıyla bağlantılarını arşivden çıkarmak istiyor musun?") &&
      update(d => { d.kayitlar = d.kayitlar.filter(r => r.id !== id); d.baglar = d.baglar.filter(e => e.a !== id && e.b !== id); });
  }
  for (const b of buttons) b.addEventListener("click", () => {
    const id = b.dataset.id;
    if (find(id)) {
      if (remove(id) && b.closest(".olay")?.hidden) document.querySelector(".secimler [aria-pressed=true]")?.focus();
    } else update(d => {
      if (!d.kayitlar.some(r => r.id === id)) d.kayitlar.unshift({...blank(id), ...snapshots.get(id)});
    });
  });
  if (!el("defter")) {
    function refresh() {
      try { data = read(); sync(); } catch { /* Son okunabilen durumu koru. */ }
    }
    window.addEventListener("storage", refresh);
    window.addEventListener("pageshow", refresh);
    return;
  }

  const form = el("tercih"), folder = el("klasor"), fav = el("favori");
  const drafts = new Map();
  let visible = [];
  function settings() {
    for (const k of ["ulkeler","konular"]) form.elements[k].value = data[k].join(", ");
  }
  function folders() {
    const current = folder.value;
    const names = [...new Set(data.kayitlar.map(r => r.klasor).filter(Boolean))].sort((a,b) => a.localeCompare(b,"tr"));
    folder.replaceChildren(new Option("Tüm klasörler",""), new Option("Klasörsüz","-"));
    el("klasorler").replaceChildren();
    for (const name of names) {
      folder.add(new Option(name, "+" + name));
      el("klasorler").append(new Option(name, name));
    }
    folder.value = current;
    if (folder.selectedIndex < 0) folder.value = "";
  }
  const semantic = window.DipWatchAnlam;
  let results = null;
  function card(r) {
    const node = el("sablon").content.firstElementChild.cloneNode(true);
    node.id = "kayit-" + r.id;
    node.querySelector("small").textContent = [r.klasor || "Klasörsüz", r.bolge, r.tarih?.slice(0,10)].filter(Boolean).join(" · ");
    if (results?.has(r.id)) node.querySelector("small").append(" · " + results.get(r.id).why);
    node.querySelector("h2").textContent = r.baslik || "Eski kayıt #" + r.id;
    node.querySelector("p").textContent = r.baslik ? r.ozet : "Olay güncel akışta bulunamadı. Kayıt numarası korundu.";
    node.querySelector("summary").textContent = "Kaynaklar (" + (r.kaynaklar?.length || 0) + ")";
    for (const [name,title,url] of r.kaynaklar || []) {
      const item = document.createElement("li");
      item.textContent = name + " · ";
      if (/^https?:\/\//i.test(url)) {
        const a = document.createElement("a");
        a.href = url; a.target = "_blank"; a.rel = "noopener noreferrer"; a.textContent = title;
        item.append(a);
      } else item.append(title);
      node.querySelector("ul").append(item);
    }
    const edit = node.querySelector("form");
    const fields = ["klasor","etiket","not","ulke","aktor"];
    const values = drafts.get(r.id) || [r.klasor, r.etiket.join(", "), r.not, (r.ulkeler || []).join(", "), (r.aktorler || []).join(", ")];
    fields.forEach((k,i) => { edit.elements[k].value = values[i]; });
    edit.oninput = () => drafts.set(r.id, fields.map(k => edit.elements[k].value));
    edit.onsubmit = ev => {
      ev.preventDefault();
      const [klasor, etiket, not, ulke, aktor] = fields.map(k => edit.elements[k].value);
      if (update(d => Object.assign(d.kayitlar.find(x => x.id === r.id),
          {klasor:klasor.trim(), etiket:split(etiket), not, ulkeler:split(ulke), aktorler:split(aktor)}))) {
        drafts.delete(r.id); folders(); render(); message("Değişiklikler kaydedildi.");
      }
    };
    edit.querySelector('[type="button"]').onclick = () => {
      if (remove(r.id)) { drafts.delete(r.id); folders(); render(); message("Kayıt çıkarıldı."); }
    };
    return node;
  }
  const graph = window.bilgiAgi?.(snapshots, update, render, id => {
    el("tara").value = folder.value = "";
    fav.setAttribute("aria-pressed","false");
    render();
    document.getElementById("kayit-" + id)?.scrollIntoView({block:"start"});
  });
  const briefing = window.DipWatchBrifing?.mount(snapshots, download);
  function render() {
    briefing?.(data);
    graph?.(data);
    const query = el("tara").value.trim();
    const enabled = semantic && el("anlamli").getAttribute("aria-pressed") === "true";
    el("anlam-ipucu").hidden = !enabled;
    results = enabled && query ? semantic.search(query,data.kayitlar,snapshots) : null;
    if (semantic) semantic.feed(el("akis-sonuc"),results,data.kayitlar);
    const words = fold(el("tara").value).split(/\s+/);
    const favorites = [...data.ulkeler,...data.konular].map(fold).filter(Boolean);
    visible = data.kayitlar.filter(r => {
      if (folder.value && folder.value !== (r.klasor ? "+" + r.klasor : "-")) return false;
      const content = fold([r.baslik,r.ozet,r.bolge,...(r.ulkeler || []),...(r.konular || []),...(r.aktorler || []),...r.etiket].join(" "));
      if (fav.getAttribute("aria-pressed") === "true" && !favorites.some(v => content.includes(v))) return false;
      const haystack = content + " " + fold([r.id,r.klasor,r.not,r.tarih,...(r.kaynaklar || []).flat()].join(" "));
      if (results) return results.has(r.id);
      return words.every(w => haystack.includes(w));
    });
    if (results) visible.sort((a,b) => results.get(b.id).score - results.get(a.id).score);
    el("adet").textContent = data.kayitlar.length ? visible.length + " / " + data.kayitlar.length + " kayıt" :
      "Arşivin boş. Günlük brifingde veya olay sayfasında Kaydet’e dokun.";
    el("defter").replaceChildren(...visible.map(card));
    el("notlar").disabled = !visible.length;
  }
  form.onsubmit = ev => {
    ev.preventDefault();
    if (update(d => {
      for (const k of ["ulkeler","konular"]) d[k] = split(form.elements[k].value);
    })) { render(); message("Tercihler kaydedildi."); }
  };
  el("anlamli").onclick = () => {
    const b = el("anlamli");
    b.setAttribute("aria-pressed",String(b.getAttribute("aria-pressed") !== "true"));
    render();
  };
  let timer;
  el("tara").oninput = () => {
    clearTimeout(timer);
    if (el("anlamli").getAttribute("aria-pressed") === "true") timer = setTimeout(render,180);
    else render();
  };
  folder.onchange = render;
  fav.onclick = () => {
    fav.setAttribute("aria-pressed", String(fav.getAttribute("aria-pressed") !== "true"));
    if (!data.ulkeler.length && !data.konular.length) form.closest("details").open = true;
    render();
  };
  function download(name, content, type) {
    if (drafts.size && !confirm("Kaydedilmemiş notlar var. Yalnızca kayıtlı sürümleri indireyim mi?")) return;
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([content], {type}));
    a.download = name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 30000);
  }
  el("yedek").onclick = () => download("DipWatch.json", JSON.stringify(data,null,2), "application/json");
  el("notlar").onclick = () => download("DipWatch-notlar.txt", visible.map(r =>
    [r.baslik || "#" + r.id,r.tarih,r.klasor,r.etiket.join(", "),r.not,
      ...(r.kaynaklar || []).map(a => a.join(" · "))].filter(Boolean).join("\n")).join("\n\n"), "text/plain;charset=utf-8");
  el("geri").onchange = async ev => {
    const file = ev.target.files[0];
    ev.target.value = "";
    if (!file) return;
    let backup;
    try { backup = validate(JSON.parse(await file.text())); }
    catch { message("Geçersiz DipWatch yedeği. Kayıtların değişmedi."); return; }
    let added = 0;
    if (update(d => {
      const ids = new Set(d.kayitlar.map(r => r.id));
      for (const r of backup.kayitlar) {
        if (!ids.has(r.id)) { d.kayitlar.push(r); added++; }
      }
      const pairs = new Set(d.baglar.map(e => [e.a,e.b].sort().join("-")));
      for (const edge of backup.baglar) {
        if (!pairs.has([edge.a,edge.b].sort().join("-"))) d.baglar.push(edge);
      }
      enrich(d);
      for (const k of ["ulkeler","konular"]) d[k] = [...new Set([...d[k],...backup[k]])];
    })) {
      settings(); folders(); render();
      message(added + " kayıt eklendi. " + (backup.kayitlar.length - added) + " mevcut kayıt korundu.");
    }
  };
  function reloadArchive() {
    try {
      data = read();
      settings(); folders(); render();
    } catch { message("Arşiv yenilenemedi."); }
  }
  window.addEventListener("storage", e => { if (e.key === key) reloadArchive(); });
  window.addEventListener("pageshow", e => { if (e.persisted) reloadArchive(); });
  window.addEventListener("beforeunload", e => {
    if (drafts.size) { e.preventDefault(); e.returnValue = true; }
  });
  settings(); folders(); render();
})();

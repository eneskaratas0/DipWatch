"use strict";
const DipWatchAg = (() => {
  const key = s => s.trim().toLocaleLowerCase("tr").replace(/ı/g,"i");
  const name = r => r.baslik || "Eski kayıt #" + r.id;
  function fields(r) {
    const set = new Map();
    for (const [type, list] of [["Ülke",r.ulkeler],["Aktör",r.aktorler],
      ["Konu",[...(r.konular || []),...(r.etiket || [])]]]) {
      for (const v of list || []) if (v.trim()) set.set(type + "/" + key(v), type + " · " + v);
    }
    return set;
  }
  const semantic = typeof module !== "undefined" ? require("./anlam.js") : window.DipWatchAnlam;
  function related(focus, rows) {
    const tags = fields(focus);
    const matches = [];
    for (const r of rows) {
      if (r.id === focus.id) continue;
      const shared = [...fields(r).keys()].filter(k => tags.has(k)).map(k => tags.get(k));
      const similarity = semantic?.similarity(focus,r) || 0;
      if (semantic && similarity >= semantic.threshold) shared.unshift("Anlam benzerliği");
      const notes = (semantic?.noteMatch(focus,r) || []).filter(t => !shared.some(label => key(label).endsWith(" · " + t)));
      if (notes.length) shared.push("Not veya etiket · " + notes.join(", "));
      if (shared.length) matches.push({r, shared, similarity});
    }
    return matches.sort((a,b) => Number(b.similarity >= semantic?.threshold) - Number(a.similarity >= semantic?.threshold) ||
      b.shared.length - a.shared.length || b.similarity - a.similarity ||
      (b.r.tarih || "").localeCompare(a.r.tarih || ""));
  }
  function connect(data, a, b, neden) {
    if (a === b || ![a,b].every(id => data.kayitlar.some(r => r.id === id))) return false;
    if (data.baglar.some(e => [e.a,e.b].includes(a) && [e.a,e.b].includes(b))) return false;
    data.baglar.push({a,b,neden:neden.trim()});
    return true;
  }
  function mount(catalog, update, render, openCard) {
    const $ = id => document.getElementById(id);
    const file = $("kisi"), focus = $("odak"), target = $("hedef"), form = $("bag-form");
    const area = $("ag-icerik"), status = $("ag-durum");
    function make(tag,text,cls) {
      const n = document.createElement(tag);
      n.textContent = text;
      if (cls) n.className = cls;
      return n;
    }
    function button(text, action) {
      const b = make("button",text);
      b.type = "button";
      b.onclick = action;
      return b;
    }
    function options(select, items, fallback) {
      const old = select.value;
      select.replaceChildren(...items.map(([id,label]) => new Option(label,id)));
      if (items.some(([id]) => id === old)) select.value = old;
      else select.value = fallback;
    }
    let current, lastId;
    function reset() {
      form.reset();
      status.textContent = "";
    }
    function jump(id) {
      file.value = "";
      reset();
      draw(current,id);
      focus.focus();
    }
    function draw(data, selected) {
      current = data;
      const records = new Map(data.kayitlar.map(r => [r.id,r]));
      const labels = new Map();
      for (const r of records.values()) for (const [id,label] of fields(r)) {
        if (!id.startsWith("Konu/")) labels.set(id,label);
      }
      options(file,[["","Tüm kayıtlar"],...[...labels].sort((a,b)=>a[1].localeCompare(b[1],"tr"))],"");
      const rows = data.kayitlar.filter(r => !file.value || fields(r).has(file.value))
        .sort((a,b)=>(b.tarih || "").localeCompare(a.tarih || ""));
      options(focus,rows.map(r=>[r.id,name(r)]),rows[0]?.id || "");
      if (selected) focus.value = selected;
      const r = records.get(focus.value);
      area.replaceChildren();
      form.hidden = true;
      if (!r) {
        area.append(make("p","İlk dosyanı oluşturmak için günlük brifingden bir haber kaydet."));
        return;
      }
      if (r.id !== lastId) reset();
      lastId = r.id;
      if (file.value) {
        const timeline = make("details","");
        timeline.open = true;
        timeline.append(make("summary","Dosya geçmişi · " + rows.length + " olay"));
        for (const item of rows) {
          timeline.append(button((item.tarih || "").slice(0,10) + " · " + name(item),()=>{
            focus.value = item.id; draw(data); focus.focus();
          }));
        }
        area.append(timeline);
      }
      const linked = new Map();
      for (const edge of data.baglar) {
        if (edge.a === r.id) linked.set(edge.b,edge);
        if (edge.b === r.id) linked.set(edge.a,edge);
      }
      const tree = make("div","","ag-agac");
      const root = make("div","","ag-kok");
      root.append(make("small","ODAK OLAY"),make("h3",name(r)),make("p",r.not || "Henüz kişisel not yok."),
        button("Kaydı düzenle",()=>openCard(r.id)));
      const branches = make("div","","ag-dallar");
      function comparison(item, manual = false) {
        const details = make("details","");
        details.append(make("summary","İki olayı karşılaştır"));
        const pair = make("div","","kiyas");
        for (const [x,label] of [[r,"Odak olay"],[item,manual ? "Bağlı olay" : "Önerilen olay"]]) {
          const col = make("section","");
          col.append(make("small",label + " · " + (x.tarih || "").slice(0,10)),make("h3",name(x)),
            make("p",x.ozet || "Özet bulunmuyor."),
            make("p",new Set((x.kaynaklar || []).map(k=>k[0])).size + " yayın kuruluşu"));
          if (x.not) col.append(make("p","Not · " + x.not));
          pair.append(col);
        }
        details.append(pair);
        return details;
      }
      const drawNode = (item,reason,manual) => {
        const node = make("div","",manual ? "dal" : "dal oneri");
        node.append(make("small",(manual ? "Kendi bağlantın" : "Öneri") + " · " + reason),
          button(name(item),()=>jump(item.id)));
        if (item.not) node.append(make("p",item.not));
        node.append(comparison(item,manual));
        if (manual) node.append(button("Bağı kaldır",()=>{
          if (!confirm("Sadece bu bağlantı ve ilişki notu silinsin mi?")) return;
          if (update(d => { d.baglar = d.baglar.filter(e =>
            !([e.a,e.b].includes(item.id) && [e.a,e.b].includes(r.id))); })) {
            render(); status.textContent = "Bağ kaldırıldı. İki kayıt da korundu.";
          }
        }));
        branches.append(node);
      };
      for (const [id,e] of linked) drawNode(records.get(id),e.neden || "İlişkili olay",true);
      const candidates = data.kayitlar.filter(x=>x.id !== r.id && !linked.has(x.id));
      for (const m of related(r,candidates).slice(0,4)) drawNode(m.r,m.shared.join(", "),false);
      if (!branches.childElementCount) branches.append(make("p", "Bağlantı yok. Başka bir kayıt seçerek bağ kurabilirsin.","dal"));
      tree.append(root,branches);
      area.append(tree);
      options(target,[["","Kayıt seç"],...candidates.map(x=>[x.id,name(x)])],"");
      form.hidden = !candidates.length;
      const latest = related(r,[...catalog.values()].filter(x=>!records.has(x.id))).slice(0,5);
      if (latest.length) {
        const list = make("details","");
        list.append(make("summary","Akıştan öneriler · " + latest.length));
        for (const {r:item,shared} of latest) {
          const a = make("a",name(item));
          a.href = "olay/" + item.id + ".html";
          list.append(make("p",item.tarih.slice(0,10) + " · " + shared.join(", ")),a,comparison(item));
        }
        area.append(list);
      }
    }
    file.onchange = () => { reset(); draw(current); };
    focus.onchange = () => draw(current);
    form.onsubmit = ev => {
      ev.preventDefault();
      let added;
      if (update(d => { added = connect(d,focus.value,target.value,form.elements.neden.value); })) {
        reset(); render();
        status.textContent = added ? "Bağlantı iki kayda da eklendi." : "Bağlantı eklenemedi. Kayıtları kontrol et.";
      }
    };
    return d => { if (d !== current) draw(d); };
  }
  return {mount,fields,related,connect};
})();
if (typeof module !== "undefined") module.exports = DipWatchAg;
else window.bilgiAgi = DipWatchAg.mount;

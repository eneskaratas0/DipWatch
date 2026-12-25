// node --test tests/arsiv.test.cjs
const test = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const script = fs.readFileSync(require.resolve("../web/statik/arsiv.js"), "utf8");
const key = "dipwatch:arsiv:2";

function page(storage, catalog) {
  const elements = {};
  const get = id => elements[id] ??= {
    value: "", elements:{ulkeler:{},konular:{}}, content:{firstElementChild:{cloneNode:()=>get("card")}},
    querySelector: sel => get(sel), remove(){}, add(){}, append(){}, replaceChildren(){},
    getAttribute(){return "false";}, textContent:id === "katalog" ? JSON.stringify(catalog) : ""
  };
  get("form").elements = {klasor:{},etiket:{},not:{},ulke:{},aktor:{}};
  const context = {
    window:{addEventListener(){}}, Event, Option:class {},
    document:{getElementById:get,querySelectorAll:()=>[],dispatchEvent(){},createElement:get},
    localStorage:{getItem:k=>storage.get(k) ?? null,setItem:(k,v)=>storage.set(k,v)}
  };
  vm.runInNewContext(script,context);
  return async data => {
    await get("geri").onchange({target:{files:[{text:async()=>JSON.stringify(data)}]}});
    return get("bildirim").textContent;
  };
}

test("Akıştan çıkan olay ve eski numaralar korunur", () => {
  const db = new Map([["dipwatch:kayitlar:1",'["1","2"]']]);
  page(db,[{id:"1",baslik:"Olay",ozet:"Özet",tarih:"2026",bolge:"Türkiye",ulkeler:[],konular:[],kaynaklar:[]}]);
  page(db,[]);
  const saved = JSON.parse(db.get(key)).kayitlar;
  assert.equal(saved[0].ozet,"Özet");
  assert.equal(saved[1].id,"2");
});

test("Yedek mevcut notu ezmez, geçersiz veri arşivi değiştirmez", async () => {
  const db = new Map();
  const restore = page(db,[]);
  const record = {id:"1",not:"ilk",etiket:[],klasor:""};
  const backup = {surum:2,ulkeler:[],konular:[],kayitlar:[record]};
  await restore(backup);
  await restore({...backup,kayitlar:[{...record,not:"diğer"},{...record,id:"3"}]});
  const before = db.get(key);
  assert.equal(JSON.parse(before).kayitlar.length,2);
  assert.equal(JSON.parse(before).kayitlar[0].not,"ilk");
  assert.match(await restore({...backup,kayitlar:[null]}),/Geçersiz/);
  assert.equal(db.get(key),before);
});

const ag = require("../web/statik/ag.js");
test("Bağlantı çift yönlüdür, tekrarlanamaz ve yedekten geri gelir", async () => {
  const db = new Map();
  const restore = page(db,[]);
  const d = {surum:2,ulkeler:[],konular:[],baglar:[],
    kayitlar:["1","2"].map(id => ({id,not:"not",etiket:[],klasor:""}))};
  assert.equal(ag.connect(d,"1","1",""), false);
  assert.equal(ag.connect(d,"1","2","önceki karar"), true);
  assert.equal(ag.connect(d,"2","1",""), false);
  await restore(d);
  await restore(d);
  assert.deepEqual(JSON.parse(db.get(key)).baglar,d.baglar);
  assert.match(await restore({...d,kayitlar:d.kayitlar.slice(0,1)}),/Geçersiz/);
  assert.equal(JSON.parse(db.get(key)).kayitlar.length,2);
});
test("Ortak ülke ve aktörler önerilir, olay kendisine bağlanmaz", () => {
  const r = {id:"1",ulkeler:["İran"],aktorler:["UAEA"],etiket:["enerji"]};
  const matches = ag.related(r,[r,{id:"2",ulkeler:["iran"]},{id:"3",aktorler:["uaea"],konular:["Enerji"]},{id:"4"}]);
  assert.deepEqual(matches.map(x=>x.r.id),["3","2"]);
  assert.deepEqual(matches[0].shared,["Aktör · UAEA","Konu · enerji"]);
});

const semantic = require("../web/statik/anlam.js");
test("Çapraz dil, vektör komşusu, kişisel not ve model ayrımı", () => {
  const row = (id,baslik,v,model="m") => ({id,baslik,anlam:{model,kod:Buffer.from(v).toString("base64")}});
  const a = row("1","Ceasefire negotiations",[127,0]);
  const b = row("2","Silahlar sustu",[120,-12]);
  const c = row("3","Piyasa",[127,0],"başka");
  const d = {id:"4",not:"Ateşkes müzakereleri"};
  const rows = new Map([a,b,c].map(r=>[r.id,r]));
  const found = semantic.search("ateşkes müzakere",[d],rows);
  assert.deepEqual([...found.keys()].sort(),["1","2","4"]);
  assert.match(found.get("2").why,/Benzer haber/);
  assert.equal(semantic.similarity(a,c),0);
  assert.equal(semantic.similarity(a,row("5","Kısa",[1])),0);
  assert.equal(semantic.similarity(a,row("6","Zıt",[-127,0])),-1);
  assert.equal(semantic.search("yaptırım",[],rows).size,0);
  assert.ok(semantic.noteMatch(a,d).length);
  assert.equal(ag.related(a,[b])[0].shared[0],"Anlam benzerliği");
});

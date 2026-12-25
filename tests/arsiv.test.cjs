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
  get("form").elements = {klasor:{},etiket:{},not:{}};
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

// Run with node --test dashboard/test-combined.mjs
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
const source = readFileSync(new URL('./smartcamper-fuel-combined.js', import.meta.url), 'utf8');
test('Vehicle lists, single profile, reserve warning and conditional forecast window', async ()=>{
class E {
 constructor(tag){this.tag=tag;this.nodes=[];this.isConnected=true;this.ev={}}
 append(...n){n.forEach(x=>x.parent=this);this.nodes.push(...n)}
 replaceChildren(...n){this.nodes=[];this.append(...n)}
 attachShadow(){return this.shadowRoot=new E('root')}
 get firstElementChild(){return this.nodes[0]}
 get childElementCount(){return this.nodes.length}
 all(){return [this,...this.nodes.flatMap(x=>x.all())]}
 querySelector(q){return this.all().find(n=>n.tag===q||n.tag+"."+n.className===q)}
 querySelectorAll(q){return this.all().filter(n=>n.tag===q)}
 contains(el){return this.all().includes(el)}
 replaceWith(n){this.parent.nodes[this.parent.nodes.indexOf(this)]=n}
 dispatchEvent(e){this.saved=e.detail.config}
 setAttribute(){}
 addEventListener(k,f){this.ev[k]=f}
 setConfig(c){this.config=c}
}
const registry={};
new Function("HTMLElement","document","customElements","window","CustomEvent",source.replaceAll("export ",""))(
 E,{createElement:n=>registry[n]?new registry[n]():new E(n)},
 {define:(n,c)=>registry[n]=c,get:()=>E,whenDefined:()=>Promise.resolve()}, {}, class {constructor(t,o){this.detail=o.detail}});
const Card=registry["smartcamper-fuel-card"];
const travelCard=new Card();
travelCard.ha={callWS:async()=>({rows:[{name:"Demo",place:"Example",country:"NL",price:1.75,currency:"EUR",distance:1.4,fuel:"diesel",observed:1700000000}],ttl:0.1})};
const box=travelCard.travelList("sensor.test","ok");
await Promise.resolve();
if(!box.all().some(n=>n.href==="https://nakordoni.eu/") || !box.all().some(n=>n.textContent?.includes("1,750 EUR/L"))) throw Error("travel");
let result=[];
for(let k of ['car','reisen']){
let cfg=k === 'car' ? {
  diesel:{nearby:{}}, e10:{nearby:{}}, fixed:{}, level_entity:'sensor.level'
} : {only:'diesel', dark:true, diesel:{nearby:{}}},card=new Card();card.setConfig(cfg);
const editor=Card.getConfigElement();
editor.setConfig(cfg);editor.hass={states:{}};await Promise.resolve();
const sensor=editor.shadowRoot.querySelectorAll("select")[1];
sensor.value="sensor.nearby";
sensor.onchange();
if(editor.saved.diesel.nearby.entity!=="sensor.nearby" || editor.saved.fixed!==cfg.fixed || editor.saved.e10!==cfg.e10) throw Error("editor");
editor.hass={states:{"sensor.nearby":{attributes:{station_entities:["sensor.one"],fuel_types:["diesel"]}}}};
if(sensor.value!=="sensor.nearby" || !sensor.nodes.some(n=>n.value===sensor.value && n.selected)) throw Error("selection");
const probe=new Card();
probe.setConfig({diesel:editor.saved.diesel,only:"diesel",fixed:{stations:["a"]}});
probe.hass={entities:{"binary_sensor.home":{device_id:"a",platform:"tankerkoenig"}},states:{
 "binary_sensor.home":{state:"off",attributes:{friendly_name:"Example Status"}},
 "sensor.nearby":{state:"1",attributes:{station_entities:["sensor.one"]}},
 "sensor.one":{attributes:{is_open:false}}
}};
const [mobile,fixed]=probe.shadowRoot.all().filter(n=>n.className==="stations");
for(const group of [mobile,fixed]) {group.open=true;group.ev.toggle()}
if(mobile.nodes.at(-1).config.show_badges!==false || !fixed.all().some(n=>n.textContent==="Example"))throw Error("closed");
probe.hass={...probe.ha,states:{...probe.ha.states,"sensor.one":{attributes:{is_open:true}}}};
await Promise.resolve();
if(probe.stationStatus("diesel")!=="open" || probe.childrenByKey.get("diesel").config.show_badges===false) throw Error("reopened");
let a={quality:'Aktuell',forecast:1.64,window_start:Date.now()/1000+1200,window_end:Date.now()/1000+9600,saving:2.03,liters:45,confidence:"Mittel"};
let states={};let set=(state,level)=>{states['sensor.smartcamper_fuel_e10_recommendation']={state,attributes:a};states[cfg.level_entity]={state:level,attributes:{unit_of_measurement:'%'}};card.hass={states,callWS:()=>{}}}
set("Grau","15");let all=()=>card.shadowRoot.all();let txt=()=>all().map(n=>n.textContent).join('|');
if(all().some(n=>n.tag==="canvas") || !all().find(n=>n.className==="legend").hidden) throw Error("empty history");
let groups=all().filter(n=>n.className==="stations");
if(groups.length!==(k==='car'?3:1)||txt().includes('Etwa ')||txt().includes('Günstiges Tankzeitfenster')||card.canvases.some(([,a])=>a.window_start))throw Error(k);
for(let group of groups){group.open=true;group.ev.toggle();if(!group.nodes[1].config)throw Error('mount')}
set('Gelb','15');if(txt().includes('Etwa '))throw Error('reserve');
set('Gelb','55');await Promise.resolve();if((k==='car')!==txt().includes('Etwa ')||all().filter(n=>n.tag.endsWith('-card')&&n.tag!=='ha-card').length!==groups.length)throw Error('reopen');
if(k==='car'){
 a.actual=[[Date.now()/1000-60,1.8],[Date.now()/1000-10,1.7]];
 set("Grau","60");
 if(!all().some(n=>n.tag==="canvas"))throw Error("history");
}
result.push([k,groups.length,card.canvases.length])}
return result});

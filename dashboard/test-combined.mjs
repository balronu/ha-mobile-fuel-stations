// Run with node --test dashboard/test-combined.mjs
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
const source = readFileSync(new URL('./smartcamper-fuel-combined.js', import.meta.url), 'utf8');
test('Vehicle lists, single profile, reserve warning and conditional forecast window', async ()=>{
class E {
 constructor(tag){this.tag=tag;this.nodes=[];this.isConnected=true;this.ev={}}
 append(...n){this.nodes.push(...n)}
 replaceChildren(...n){this.nodes=n}
 attachShadow(){return this.shadowRoot=new E('root')}
 get firstElementChild(){return this.nodes[0]}
 get childElementCount(){return this.nodes.length}
 all(){return [this,...this.nodes.flatMap(x=>x.all())]}
 querySelector(q){return this.all().find(n=>n.tag===q||n.tag+"."+n.className===q)}
 setAttribute(){}
 addEventListener(k,f){this.ev[k]=f}
 setConfig(c){this.config=c}
}
let Card;new Function("HTMLElement","document","customElements",source.replaceAll("export ",""))(E,{createElement:n=>new E(n)},{define:(n,c)=>Card=c,get:()=>E});
let result=[];
for(let k of ['car','reisen']){
let cfg=k === 'car' ? {
  diesel:{nearby:{}}, e10:{nearby:{}}, fixed:{}, level_entity:'sensor.level'
} : {only:'diesel', dark:true, diesel:{nearby:{}}},card=new Card();card.setConfig(cfg);
let a={quality:'Aktuell',forecast:1.64,window_start:Date.now()/1000+1200,window_end:Date.now()/1000+9600,saving:2.03,liters:45,confidence:"Mittel"};
let states={};let set=(state,level)=>{states['sensor.smartcamper_fuel_e10_recommendation']={state,attributes:a};states[cfg.level_entity]={state:level,attributes:{unit_of_measurement:'%'}};card.hass={states,callWS:()=>{}}}
set("Grau","15");let all=()=>card.shadowRoot.all();let txt=()=>all().map(n=>n.textContent).join('|');
let groups=all().filter(n=>n.className==="stations");
if(groups.length!==(k==='car'?3:1)||txt().includes('Etwa ')||txt().includes('Günstiges Tankzeitfenster')||card.canvases.some(([,a])=>a.window_start))throw Error(k);
for(let group of groups){group.open=true;group.ev.toggle();if(!group.nodes[1].config)throw Error('mount')}
set('Gelb','15');if(txt().includes('Etwa '))throw Error('reserve');
set('Gelb','55');await Promise.resolve();if((k==='car')!==txt().includes('Etwa ')||all().filter(n=>n.tag.endsWith('-card')&&n.tag!=='ha-card').length!==groups.length)throw Error('reopen');
result.push([k,groups.length,card.canvases.length])}
return result});

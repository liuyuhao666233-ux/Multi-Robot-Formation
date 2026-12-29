const assert=require('assert'),base='http://127.0.0.1:18761'
const wait=t=>new Promise(r=>setTimeout(r,t))
async function post(a){let r=await fetch(base+'/input',{method:'POST',headers:{Origin:base,'X-Pad':'1'},body:JSON.stringify(a)});return r.json()}
;(async()=>{
let {key,cars}=await post({op:'arm'});assert(key);
let t=cars[0][1],seq=0,initial=cars,all=[];
while(cars[0][1]-t<15&&seq<750){
 let s=cars[0][1]-t
 let a=await post({op:'drive',key,seq:++seq,go:s<13?.77:0,turn:s>2&&s<6?-.48:0})
 assert(a.active);cars=a.cars;all.push(cars)
 if(seq%40==1)console.log(s.toFixed(2),cars.map(c=>[c[2],c[3],c[5],c[6]].map(n=>+n.toFixed(2))))
 await wait(45)
}
for(let i=0;i<3;i++){assert(cars[i][2]-initial[i][2]>2);assert(cars[i][3]-initial[i][3]>.04)}
for(let j=0;j<40;j++){await post({op:'drive',key,seq:++seq,go:.65,turn:0});await wait(45)}
console.log('moving',(await post({op:'status'})).cars.map(c=>c[5]))
await wait(1600)
let a=await post({op:'drive',key,seq:++seq,go:1,turn:0});console.log('watchdog',a.active,a.cars.map(c=>c[5]))
assert(!a.active&&a.cars.length==3&&a.cars.every(c=>!c[8]&&Math.abs(c[5])<.015))
require('fs').writeFileSync('test.json',JSON.stringify(all))
console.log('PASS')
})().catch(async e=>{console.error(e);await post({op:'stop'}).catch(()=>{});process.exitCode=1})

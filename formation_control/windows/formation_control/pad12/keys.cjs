const fs=require('fs'),assert=require('assert'),vm=require('vm')
let nodes={mode:{value:'key'}},ev={},last,focus=true
let document={getElementById:id=>nodes[id]??={getContext:()=>new Proxy({},{get:()=>()=>{}})},hasFocus:()=>focus,addEventListener:(k,f)=>ev[k]=f}
let base='http://127.0.0.1:18762',ctx=vm.createContext({window:document,document,performance,AbortSignal,setInterval:()=>{},navigator:{getGamepads:()=>[]},fetch:(u,a)=>fetch(base+u,{...a,headers:{...a.headers,Origin:base}})})
const wait=t=>new Promise(r=>setTimeout(r,t))
;(async()=>{
 const html=await (await fetch(base)).text();assert(html.includes('键盘驾驶'))
 vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx)
 const down=code=>ev.keydown({code,preventDefault(){}}),up=code=>ev.keyup({code})
 await ctx.poll();down('Space');await ctx.poll();assert(vm.runInContext('key',ctx))
 down('KeyW');down('KeyA')
 for(let j=0;j<125;j++){await ctx.poll();await wait(48)}
 let status=async()=> (await (await ctx.fetch('/input',{method:'POST',headers:{'X-Pad':'1'},body:'{"op":"status"}'})).json()).cars
 let a=await status();console.log('moving',a.map(c=>[c[5],c[7]]));up('Space');await ctx.poll();await wait(1200);let b=await status();console.log('released',b.map(c=>c[5]))
 assert(a.length===5&&a.every(c=>c[5]>.01)&&a[0][7]>.1)
 assert(b.length===5&&b.every(c=>!c[8]&&Math.abs(c[5])<.01));console.log('PASS')
})().catch(e=>{console.error(e);process.exitCode=1})

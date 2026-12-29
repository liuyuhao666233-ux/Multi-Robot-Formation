const fs=require('fs'),assert=require('assert'),vm=require('vm')
let buttons=Array.from({length:16},()=>({value:0,pressed:false})),pad={id:'DualSense',connected:true,index:0,buttons,axes:[0],mapping:'standard'}
let nodes={mode:{value:'ps'}},ev={},last,focus=true
let document={getElementById:id=>nodes[id]??={getContext:()=>new Proxy({},{get:()=>()=>{}})},hasFocus:()=>focus,addEventListener:(k,f)=>ev[k]=f}
let ctx=vm.createContext({window:document,document,performance,AbortSignal,setInterval:()=>{},navigator:{getGamepads:()=>[pad]},fetch:async(u,a)=>{last=JSON.parse(a.body);return {json:async()=>({cars:Array.from({length:5},()=>Array(9).fill(0)),key:last.op=='arm'?'x':null,active:last.op=='drive'})}}})
vm.runInContext(fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0],ctx)
async function tick(){await ctx.poll();return last}
;(async()=>{
 await tick();buttons[4].pressed=true;assert.equal((await tick()).op,'arm')
 buttons[7].value=.6;pad.axes[0]=-.55;await tick();assert(last.go===.6&&Math.abs(last.turn+.5)<1e-6)
 buttons[6].value=.4;assert.equal((await tick()).go,0)
 buttons[1].pressed=true;await tick();assert(!vm.runInContext('key',ctx))
 buttons[1].pressed=false;assert.equal((await tick()).op,'status')
 buttons[4].pressed=false;buttons[6].value=buttons[7].value=pad.axes[0]=0;await tick();buttons[4].pressed=true;assert.equal((await tick()).op,'arm')
 ev.blur();assert.equal(last.op,'stop');ev.gamepaddisconnected();assert.equal(last.op,'stop')
 nodes.mode.value='key';await tick()
 const down=code=>ev.keydown({code,preventDefault(){}});down('Space');assert.equal((await tick()).op,'arm')
 down('KeyW');down('KeyA');await tick();assert(last.go===1&&last.turn===-1)
 down('ShiftLeft');assert.equal((await tick()).go,.54);down('KeyS');assert.equal((await tick()).go,0)
 ev.keyup({code:'Space'});assert.equal(last.op,'stop')
 console.log('PASS: keyboard slow stop + L1 R2 L2 steering circle rearm blur disconnect')
})()

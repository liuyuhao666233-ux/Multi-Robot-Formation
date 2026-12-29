const fs=require('fs'),assert=require('assert');
let html=fs.readFileSync('round9.html','utf8'),nodes={};
function el(){return {value:'',children:[],add(){},insertAdjacentHTML(){this.children.push({})},getContext(){return new Proxy({},{get(){return ()=>{}}})}}}
const document={getElementById:id=>nodes[id]??=el()},Option=function(){};
eval(html.split('<script>')[1].split('</script>')[0]+";assert(data.length===7);for(let i=0;i<data.length;i++){pick.value=i;select();for(let t of [0,6.15,15.15,19.15,+bar.max]){bar.value=Math.min(t,+bar.max);draw()}}console.log($('score').textContent)")

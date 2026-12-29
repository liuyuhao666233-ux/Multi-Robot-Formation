const assert=require('node:assert'),fs=require('node:fs');
let code=fs.readFileSync('routes.html','utf8').split('<script>')[1].split('</script>')[0];
let el=()=>({value:'corner',replaceChildren(){},append(){},querySelector(){return {getContext(){return new Proxy({},{get(){return ()=>{}}})}}}})
const nodes={},document={querySelector:k=>nodes[k]??=el(),createElement:el}
eval(code+`
for(let n of ['corner','circle','eight','random']){
sel.value=n;init();assert.equal(cards.length,3);for(let j of [0,10,20,+s.max]){s.value=j;draw()}
console.log(n,document.querySelector('#note').textContent)
}`)

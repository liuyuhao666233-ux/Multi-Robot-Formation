const fs=require('fs'),assert=require('assert'),nodes={bar:{value:13.5},delay:{value:.15},car:{value:2}},document={getElementById:id=>nodes[id]??={}};
eval(fs.readFileSync('validation.html','utf8').split('<script>')[1].split('</script>')[0]);
for(let car of [1,2])for(let delay of [.15,.30])for(let t of [5,7,9,12,13.8]){
nodes.car.value=car;nodes.delay.value=delay;nodes.bar.value=t;render();assert.equal(nodes.body.innerHTML.split('<tr>').length,5);assert(!nodes.graph.innerHTML.includes('NaN'))}
console.log('20 render checks passed')

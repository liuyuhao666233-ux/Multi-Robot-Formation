const fs=require('fs'),read=p=>fs.readFileSync('raw/'+p,'utf8').trim().split(/\r?\n/).map(l=>l.split(','));
function save(name,rows){fs.writeFileSync(name+'.csv',rows.map(r=>r.join(',')).join('\n'))}
const log=[['seed','prediction','car','peak_compression_cm','stop_compression_cm','stop_s']];
for(let [d,s,g,ok] of read('results.csv').slice(1)){
 if(ok!='1')continue;
 let cars=[1,2,3].map(i=>read(d+'/'+i+'.csv').map(r=>r.map(Number))),t0=cars[0][0][1]-cars[0][0][0];
 let w=read(d+'/truth.csv').slice(1).map(r=>r.map(Number)).filter(r=>r[0]-t0>=38&&r[0]-t0<=45);
 for(let i of [1,2]){
 let k=2+3*i, e=w.map(r=>100*(1.5-Math.hypot(r[k]-r[k-3],r[k+1]-r[k-2])));
 log.push([s,g,i+1,Math.max(...e).toFixed(3),e.at(-1).toFixed(3),cars[i].filter(r=>r[5]>.01).at(-1)[0].toFixed(2)])
 }}
save('recorded',log);console.log(log.slice(1).map(r=>r.join(' ')).join('\n'))
const k=1.05,model=[['delay_s','headway_s','step_s','cruise_gap_m','car2_final_cm','car3_final_cm','car3_min_gap_m','car3_peak_dynamic_error_cm']];
for(let dt of [.01,.005,.001,.0005])for(let T of [.15,.2,.25,.3])for(let h of [0,.15,.2,.25,.27,.3]){
 let v=[.65,.65,.65],x=[0,-1.5-h*.65,-3-2*h*.65],past=[],min=9,peak=0;
 for(let n=0;n<10/dt;n++){
 past.push(v);let prev=past[Math.max(0,n-Math.round(T/dt))];
 let next=v.map((u,i)=>{if(!i)return Math.max(0,.65-.45*Math.max(0,(n+1)*dt-2));
 let cmd=(prev[i-1]+k*(x[i-1]-x[i]-1.5))/(1+k*h);
 return Math.max(0,Math.min(.95,u+.6*dt,Math.max(u-.6*dt,cmd)))});
 x=x.map((p,i)=>p+(v[i]+next[i])*dt/2);v=next;min=Math.min(min,x[1]-x[2]);peak=Math.max(peak,Math.abs(x[1]-x[2]-1.5-h*v[2]))
 }
 let row=[T,h,dt,1.5+h*.65,100*(1.5-x[0]+x[1]),100*(1.5-x[1]+x[2]),min,100*peak].map(z=>+z.toFixed(5));model.push(row);if(dt==.005&&[0,.2,.3].includes(h))console.log(row.join(' '))
}
save('model',model)



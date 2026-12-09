// Read the twelve routed courses out of the built plotter.  Usage: node pdf_routes.js <port> <chart time index> <out.json>
const {chromium}=require('playwright');const fs=require('fs');(async()=>{
const [port,ti,out]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage();
await p.goto('http://localhost:'+port+'/index.html');await p.waitForFunction(()=>document.querySelector('#load').hidden&&typeof DEMC!=='undefined'&&DEMC&&SIM,null,{timeout:120000});
const r=await p.evaluate(ti=>{st.t=Math.min(NT-1,+ti);const w=windAt(MARKS.S,st.t);return{wind:{d:w.d,kn:w.kn},t:tLabel(st.t),courses:COURSES.map(c=>({id:c.id,name:c.name,nm:+total(c).toFixed(1),si:c.si,
  pts:nodes(c).map(n=>({lat:+n.p.lat.toFixed(5),lon:+n.p.lon.toFixed(5),k:n.k||null,wp:n.wp?1:0,pass:n.pass?1:0,side:n.side||null,name:n.k?MARKS[n.k].short:null,temp:n.k&&MARKS[n.k].temp?1:0}))}))};},ti);
fs.writeFileSync(out,JSON.stringify(r));console.log('routes:',r.courses.length,'chart time',r.t);await b.close();})();

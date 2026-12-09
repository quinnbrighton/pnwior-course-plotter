// Print an HTML file to a Letter PDF.  Usage: node pdf_print.js <in.html> <out.pdf> [png preview]
const {chromium}=require('playwright');(async()=>{const [i,o,png]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:816,height:1056},deviceScaleFactor:2});
await p.goto('file://'+i);await p.waitForTimeout(500);await p.pdf({path:o,format:'Letter',printBackground:true,margin:{top:'0',bottom:'0',left:'0',right:'0'}});if(png)await p.screenshot({path:png,fullPage:true});await b.close();})();

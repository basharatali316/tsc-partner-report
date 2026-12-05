const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{const b=await chromium.launch(); const p=await b.newPage();
await p.setContent(fs.readFileSync(process.argv[2],'utf8'),{waitUntil:'load'});
await p.pdf({path:process.argv[3],format:'A4',margin:{top:'16mm',bottom:'16mm',left:'14mm',right:'14mm'},printBackground:true,displayHeaderFooter:true,
headerTemplate:"<div style='font-size:7px;width:100%;text-align:right;padding-right:14mm;color:#777'>Gilgit-Baltistan gemstone prospectivity - desk study, 5 Dec 2026</div>",
footerTemplate:"<div style='font-size:7px;width:100%;text-align:center;color:#777'>Page <span class='pageNumber'></span> of <span class='totalPages'></span></div>"});
await b.close();})();

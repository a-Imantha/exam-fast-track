// Opens study pages in headless Chrome and tests them like a reader would.
//   node tests/pages.mjs page.html [more.html] [--shots DIR] [--maker PAGE_HTML COURSE_FOLDER]
// --maker pastes a course into the empty page, saves both pages like a reader would, and tests those too.
// Needs Node 22+ and Chrome. Set CHROME to use another browser program.
import {writeFileSync,mkdirSync,readFileSync,readdirSync} from "node:fs";
import {start} from "../tools/chrome.mjs";
import {join,resolve,basename} from "node:path";
import {pathToFileURL} from "node:url";

const args=process.argv.slice(2),g=args.indexOf("--maker"),mk=g<0?null:args.splice(g,3).slice(1),k=args.indexOf("--shots"),shots=k<0?null:args.splice(k,2)[1];
if(!args.length&&!mk){console.error("Give me at least one page");process.exit(2)}
if(shots)mkdirSync(shots,{recursive:true});
const {send,subs,dir,close}=await start();

// runs inside the page
const layout=`(()=>{const bad=[],W=document.documentElement.clientWidth;
if(document.documentElement.scrollWidth>W+1)bad.push("page scrolls sideways: "+document.documentElement.scrollWidth+" > "+W);
for(const e of document.querySelectorAll("#app *")){const c=getComputedStyle(e);if(c.display==="none"||c.visibility==="hidden"||e.closest("svg,nav,.tw,pre"))continue;const r=e.getBoundingClientRect();if(!r.width)continue;
 if(r.right>W+1.5||r.left<-1.5)bad.push("sticks out: "+e.className+" "+e.textContent.slice(0,40));
 if(e.scrollWidth>e.clientWidth+2&&e.clientWidth>0&&c.display!=="inline"&&e.tagName!=="INPUT"&&!e.closest(".hub"))bad.push("text cut: "+e.className+" "+e.textContent.slice(0,40))}
for(const l of document.querySelectorAll(".loop")){const b=[...l.querySelectorAll(":scope>.bx,:scope>.mid")].map(x=>x.getBoundingClientRect());for(let i=0;i<b.length;i++)for(let j=i+1;j<b.length;j++)if(b[i].left<b[j].right-2&&b[j].left<b[i].right-2&&b[i].top<b[j].bottom-2&&b[j].top<b[i].bottom-2)bad.push("loop boxes overlap")}
const nv=[...document.querySelectorAll("nav.scroll a")].map(x=>[x.getBoundingClientRect(),x]);nv.forEach(([r,x],i)=>{if(x.scrollWidth>x.clientWidth+1||(i&&r.left<nv[i-1][0].right-1))bad.push("menu words overlap")});
for(const a of document.querySelectorAll('a[href^="#"]'))if(!document.getElementById(a.getAttribute("href").slice(1)))bad.push("dead link "+a.getAttribute("href"));
const t=document.querySelector("#app").innerText;for(const x of ["**","==",":::","undefined","NaN","[["])if(t.includes(x))bad.push("stray "+x);
return [...new Set(bad)].slice(0,12)})()`;
const use=`(()=>{const bad=[],q=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],ok=(c,t)=>{if(!c)bad.push(t)};
ok(window.EFT&&!EFT.problems.length,"course problems: "+(window.EFT?EFT.problems.join("; "):"page did not start"));
if(q("#quiz")){q("#quiz").click();const a=q(".ans"),c=a.closest(".card");ok(getComputedStyle(a).filter.includes("blur"),"quiz mode does not hide answers");a.click();ok(!getComputedStyle(a).filter.includes("blur"),"a tap does not show the answer");q("#quiz").click();
 if(q(".likely")&&q(".must")){q("#onlymust").click();ok(all(".likely").every(x=>!x.offsetParent),"must know filter");q("#onlymust").click()}
 const k=q(".known input");k.click();ok(q("#count").textContent.startsWith("1 "),"tick does not count: "+q("#count").textContent);q("#onlynew").click();ok(!c.offsetParent,"known card still shown");q("#onlynew").click();k.click()}
if(q("#hide")){q("#hide").click();const c=q(".cue");ok(getComputedStyle(c).filter.includes("blur"),"cues not hidden");c.click();ok(!getComputedStyle(c).filter.includes("blur"),"cue does not open");q("#hide").click();
 const d=q(".done input");d.click();ok(q("#count").textContent.startsWith("1 "),"studied does not count");d.click();
 const Q=all(".q");if(Q.length){Q.forEach((x,i)=>{const b=[...x.querySelectorAll("button")];(i?b.find(y=>y.dataset.ok==="1"):b.find(y=>y.dataset.ok==="0")).click()});ok(q("#score").textContent.startsWith((Q.length-1)+" "),"score is wrong: "+q("#score").textContent);ok(!q("#weak").hidden,"weak parts not shown");ok(all(".q .yes").length===Q.length,"right answers not marked");q("#again").click();ok(!q(".q .yes"),"start again")}}
if(q("#src")){q("#src").click();ok(q(".src").offsetParent!==null||!!q(".src").getClientRects().length,"slide numbers not shown");q("#src").click()}
return bad})()`;

async function run(file,width,dark){
  const {targetId}=await send("Target.createTarget",{url:"about:blank"}),{sessionId:s}=await send("Target.attachToTarget",{targetId,flatten:true});
  const errs=[],net=[];subs.set(s,m=>{if(m.method==="Runtime.exceptionThrown")errs.push("script error: "+(m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text).split("\n")[0]);if(m.method==="Network.requestWillBeSent"&&/^https?:/.test(m.params.request.url))net.push("network call: "+m.params.request.url)});
  await Promise.all([send("Page.enable",{},s),send("Runtime.enable",{},s),send("Network.enable",{},s),send("Emulation.setDeviceMetricsOverride",{width,height:width<600?780:850,deviceScaleFactor:1,mobile:width<600},s),send("Emulation.setEmulatedMedia",{features:[{name:"prefers-color-scheme",value:dark?"dark":"light"}]},s)]);
  const js=async x=>{const r=await send("Runtime.evaluate",{expression:x,returnByValue:true,awaitPromise:true},s);return r.exceptionDetails&&Array.isArray(r.result.value)===false&&/bad/.test(x)?["test stopped: "+(r.exceptionDetails.exception?.description||"").split("\n").slice(0,2).join(" ")]:r.result.value};
  await send("Page.navigate",{url:pathToFileURL(resolve(file)).href},s);
  for(let i=0;i<80&&!(await js("document.readyState==='complete'&&!!document.querySelector('#app *')"));i++)await new Promise(r=>setTimeout(r,50));
  const bad=[...(await js(layout))??["layout check failed"],...(await js(use))??["use check failed"],...errs,...net];
  if(shots){const h=await js("document.documentElement.scrollHeight"),n=basename(file,".html")+"-"+width+(dark?"-dark":"");const {data}=await send("Page.captureScreenshot",{format:"png",captureBeyondViewport:true,clip:{x:0,y:0,width,height:Math.min(h,16000),scale:width<600?1:.75}},s);writeFileSync(join(shots,n+".png"),Buffer.from(data,"base64"))}
  await send("Target.closeTarget",{targetId});
  return {name:`${basename(file)} ${width}px${dark?" dark":""}`,bad};
}
async function makePages([page,folder]){
  const {targetId}=await send("Target.createTarget",{url:"about:blank"}),{sessionId:s}=await send("Target.attachToTarget",{targetId,flatten:true});
  const js=async x=>{const r=await send("Runtime.evaluate",{expression:x,returnByValue:true,awaitPromise:true},s);if(r.exceptionDetails)throw new Error(r.exceptionDetails.exception?.description);return r.result.value};
  await send("Page.enable",{},s);await send("Page.navigate",{url:pathToFileURL(resolve(page)).href},s);
  for(let i=0;i<80&&!(await js("document.readyState==='complete'&&!!document.querySelector('#txt')"));i++)await new Promise(r=>setTimeout(r,50));
  const text=readdirSync(folder).filter(n=>n.endsWith(".md")&&!n.startsWith("_")).sort().map(n=>readFileSync(join(folder,n),"utf8")).join("\n\n"),bad=[];
  const type=t=>js(`(()=>{const t=document.querySelector("#txt");t.value=${JSON.stringify(t)};t.dispatchEvent(new Event("input"));return document.querySelector("#probs").innerText})()`);
  if(!/Fix these first/.test(await type("---\ntitle: x\n---\n# One\n::: nonsense\n:::")))bad.push("the maker does not report a wrong block");
  const said=await type(text);if(said)bad.push("the maker complains about a good course: "+said);
  const out=[];for(const v of ["fast","guide"]){const h=await js(`new Promise(ok=>{const o=URL.createObjectURL;URL.createObjectURL=b=>{b.text().then(ok);URL.createObjectURL=o;return "#"};document.querySelector('[data-v=${v}]').click()})`);const f=join(dir,"maker-"+v+".html");writeFileSync(f,h);out.push(f)}
  await send("Target.closeTarget",{targetId});console.log((bad.length?"FAIL ":"ok   ")+"page maker");bad.forEach(b=>console.log("       "+b));failed+=bad.length;return out;
}
let failed=0;
try{
  if(mk)args.push(...await makePages(mk));
  const jobs=args.flatMap(f=>[[f,360,false],[f,1200,false],[f,768,true]]);
  for(const r of await Promise.all(jobs.map(j=>run(...j)))){console.log((r.bad.length?"FAIL ":"ok   ")+r.name);r.bad.forEach(b=>console.log("       "+b));failed+=r.bad.length}
}finally{await close()}
process.exit(failed?1:0);

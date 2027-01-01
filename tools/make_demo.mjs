// Makes media/demo.gif, media/diagrams.png and media/social.png from the sample course. Needs Chrome, ffmpeg, pdftoppm.
//   node tools/make_demo.mjs gif            the film
//   node tools/make_demo.mjs pictures       the two still pictures
//   node tools/make_demo.mjs stills DIR 1.5 3.2 6.6      single moments of the film, to check it
import {start} from "./chrome.mjs";
import {execFileSync} from "node:child_process";
import {mkdirSync,readdirSync,writeFileSync,statSync} from "node:fs";
import {join,dirname} from "node:path";
import {fileURLToPath,pathToFileURL} from "node:url";
const here=dirname(fileURLToPath(import.meta.url)),root=join(here,".."),FPS=12,LEN=14.5;
const [job="gif",out,...moments]=process.argv.slice(2);
const all=[],chrome=async()=>{const c=await start(["--allow-file-access-from-files"]);all.push(c);return c};
const {dir}=await chrome(),closeAll=()=>Promise.all(all.map(c=>c.close()));
setTimeout(()=>{console.error("Stopped: this took more than 60 seconds");closeAll().finally(()=>process.exit(1))},60000).unref();
const url=f=>pathToFileURL(f).href,inFrames="document.readyState==='complete'&&[...document.querySelectorAll('iframe')].every(f=>f.contentDocument?.querySelector('#app *'))";

async function tab(width,height,{send}=all[0]){
  const {targetId}=await send("Target.createTarget",{url:"about:blank"}),{sessionId:s}=await send("Target.attachToTarget",{targetId,flatten:true});
  const js=async x=>{const r=await send("Runtime.evaluate",{expression:x,returnByValue:true,awaitPromise:true},s);if(r.exceptionDetails)throw new Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value};
  const size=(w,h)=>send("Emulation.setDeviceMetricsOverride",{width:w,height:h,deviceScaleFactor:1,mobile:false},s);
  const go=async(u,ready)=>{await send("Page.navigate",{url:u},s);for(let i=0;i<200;i++){if(await js(ready).catch(()=>0))return;await new Promise(r=>setTimeout(r,50))}throw new Error("not ready: "+u)};
  const shot=async f=>{const {data}=await send("Page.captureScreenshot",{format:"png"},s);writeFileSync(f,Buffer.from(data,"base64"))};
  await send("Page.enable",{},s);await send("Emulation.setEmulatedMedia",{features:[{name:"prefers-color-scheme",value:"light"}]},s);await size(width,height);return {js,size,go,shot};
}

async function film(){
  const slides=join(dir,"slides"),frames=join(dir,"frames"),lec=join(root,"examples/sleep/lectures");mkdirSync(slides);mkdirSync(frames);
  for(const p of readdirSync(lec).filter(f=>f.endsWith(".pdf")).sort())execFileSync("pdftoppm",["-r","40","-png",join(lec,p),join(slides,p[0])]);
  const pics=JSON.stringify(readdirSync(slides).sort().map(f=>url(join(slides,f))));
  const open=async c=>{const t=await tab(1200,675,c);await t.go(url(join(here,"demo.html")),"!!window.ready&&"+inFrames);await t.js(`window.SLIDES=${pics};ready()`);return t};
  const draw=async(t,x,f)=>{await t.js(`at(${x});document.body.offsetHeight`);await t.shot(f)};
  if(job==="stills"){mkdirSync(out,{recursive:true});const t=await open();for(const m of moments)await draw(t,+m,join(out,`still-${m}.png`));return}
  // One Chrome per scene, all at the same time: tabs that are not in front draw slowly.
  // A scene stays in one window, because the page mixes the test answers.
  const moment=Array.from({length:Math.round(LEN*FPS)},(_,i)=>[i,i/FPS]),cut=[0,2.5,6.9,10.5,LEN+1];
  await Promise.all(cut.slice(1).map(async(b,k)=>{const t=await open(k?await chrome():all[0]);for(const [i,x] of moment.filter(([,x])=>x>=cut[k]&&x<b))await draw(t,x,join(frames,String(i).padStart(4,"0")+".png"))}));
  const gif=join(root,"media/demo.gif");
  execFileSync("ffmpeg",["-v","error","-y","-framerate",String(FPS),"-i",join(frames,"%04d.png"),"-vf","scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle",gif]);
  console.log("media/demo.gif",Math.round(statSync(gif).size/1024)+" KB");
}

async function pictures(){
  execFileSync("python3",["-B",join(root,"skills/exam-fast-track/scripts/build.py"),join(root,"tests/fixtures/all-diagrams.md"),"--out",join(dir,"zoo")]);
  const t=await tab(1500,900);await t.go(url(join(dir,"zoo/study-guide.html")),"!!window.EFT");
  await t.js(`(()=>{const names=["Flow","Loop","Curve","Versus","Stairs","Balance","Split","Hub","Scale"],col=["#1f6f8b","#2b7a3f","#4a56a6","#a65a00","#6b3fa0"];
    const pick=names.map(n=>[...document.querySelectorAll("h3")].find(h=>h.textContent.includes(" "+n))?.closest(".sec")?.querySelector("figure")).filter(Boolean);
    document.body.innerHTML='<div id="zoo" style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;padding:22px;background:#e9edf8;align-items:start"></div>';
    const z=document.querySelector("#zoo"),K=[0,1].map(()=>{const d=document.createElement("div");d.style.cssText="display:grid;gap:18px;min-width:0";z.append(d);return d});
    pick.forEach((f,i)=>{f.style.margin="0";const w=document.createElement("div");w.className="part";w.style.cssText="padding:0;background:none;min-width:0;--c:"+col[i%5];w.append(f);K.reduce((a,b)=>b.scrollHeight<a.scrollHeight?b:a).append(w)});if(pick.length!==names.length)throw new Error("only "+pick.length+" diagrams found")})()`);
  await t.size(1500,await t.js("Math.ceil(Math.max(...[...document.querySelectorAll('#zoo>div')].map(d=>d.lastElementChild.getBoundingClientRect().bottom)))+22"));await t.shot(join(root,"media/diagrams.png"));
  // the picture GitHub shows when someone shares the link
  await t.size(1280,640);await t.go(url(join(here,"social.html")),inFrames);await t.js("go()");await t.shot(join(root,"media/social.png"));
  console.log("media/diagrams.png, media/social.png");
}
try{await (job==="pictures"?pictures():film())}finally{await closeAll()}

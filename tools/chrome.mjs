// Starts headless Chrome and talks to it directly. No packages. Node 22+.
import {spawn} from "node:child_process";
import {mkdtempSync,rmSync,existsSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";

export async function start(flags=[]){
  const chrome=process.env.CHROME||["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome","/usr/bin/google-chrome","/usr/bin/chromium","/usr/bin/chromium-browser"].find(existsSync);
  if(!chrome){console.error("Chrome not found. Set CHROME to the program.");process.exit(2)}
  const dir=mkdtempSync(join(tmpdir(),"eft-"));
  const proc=spawn(chrome,["--headless=new","--disable-gpu","--no-first-run","--no-sandbox","--hide-scrollbars","--remote-debugging-port=0","--user-data-dir="+join(dir,"profile"),...flags,"about:blank"],{stdio:["ignore","ignore","pipe"]});
  const url=await new Promise((ok,no)=>{let b="";proc.stderr.on("data",d=>{b+=d;const m=b.match(/ws:\/\/\S+/);if(m)ok(m[0])});setTimeout(()=>no(new Error("Chrome did not start")),20000).unref()});
  const ws=new WebSocket(url);await new Promise(r=>ws.onopen=r);
  let id=0;const wait=new Map(),subs=new Map();
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const w=wait.get(m.id);wait.delete(m.id);m.error?w.no(new Error(m.error.message)):w.ok(m.result)}else subs.get(m.sessionId)?.(m)};
  const send=(method,params={},sessionId)=>new Promise((ok,no)=>{wait.set(++id,{ok,no});ws.send(JSON.stringify({id,method,params,sessionId}))});
  const close=async()=>{ws.close();const gone=new Promise(r=>proc.once("exit",r));proc.kill();await gone;try{rmSync(dir,{recursive:true,force:true,maxRetries:5,retryDelay:100})}catch{}};
  return {send,subs,dir,close};
}

"""Offline review page. Inputs are local project media and a frame selection recipe."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any
from urllib.parse import quote

from . import media


def write_review(recipe: dict[str, Any], files: list[Path], output: Path) -> dict[str, Any]:
    if output.suffix.lower() != ".html" or len(files) > 8:
        raise ValueError("Choose an unused .html path and up to eight takes.")
    for take in recipe["takes"]:
        mark = take.get("action_frame", 0)
        if type(mark) is not int or mark < 0 or ("frames" in take and mark >= take["frames"]):
            raise ValueError("Choose an integer action frame inside each take.")
    paths = [
        quote(Path(os.path.relpath(path, output.resolve().parent)).as_posix()) for path in files
    ]
    limits = []
    origins = []
    for take, path in zip(recipe["takes"], files):
        try:
            info = media.probe(path)
        except (media.MediaToolError, subprocess.TimeoutExpired) as exc:
            raise ValueError(f"Cannot inspect local media: {exc}") from exc
        bounds = {
            kind: media.stream_frames(info, kind, recipe["fps"]) for kind in ("video", "audio")
        }
        if take.get("type") == "audio":
            bounds["video"] = 0
        if not max(bounds.values()):
            raise ValueError("No complete stream frames available.")
        limits.append(bounds)
        # Both streams share the media player's clock, even when only sound
        # can be selected. Convert their relative PTS to seconds once.
        starts = {}
        if info.has_video:
            starts["video"] = info.video_start
        if info.has_audio:
            starts["audio"] = info.audio_start
        origin = min(starts.values())
        origins.append({kind: float(start - origin) for kind, start in starts.items()})
    # No executable interpolation of filenames, prompts or user-controlled IDs.
    encoded = json.dumps([recipe, paths, limits, origins], allow_nan=False).replace("<", "\\u003c")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        stream.write(PAGE.replace("__INPUT__", encoded))
    return {"review": str(output.resolve()), "takes": len(files), "fps": recipe["fps"]}


PAGE = r"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; media-src 'self' file:; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'">
<title>PixVerse · Take review</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:4vw;max-width:1700px;background:#111318;color:#eceff1;font:15px/1.5 system-ui}
header,nav,.row{display:flex;align-items:center;gap:10px;flex-wrap:wrap}header{justify-content:space-between}
h1,h2,p{margin:0}h1{font-size:clamp(24px,3vw,42px);font-weight:550;letter-spacing:-.04em}h2{font-size:18px;font-weight:550}
p,summary,label,small{color:#acb5bd}summary,button{cursor:pointer}details{margin:12px 0;overflow-wrap:anywhere}
button,input{color:inherit;background:#292d34;padding:9px 12px;border:1px solid #393f49;border-radius:6px;font:inherit}
button:hover,button:focus-visible{border-color:#a2efd0}button[aria-pressed=true],.go{color:#10251e;background:#a2efd0}
input[type=number]{width:6em;padding:7px}nav{margin:22px 0;padding:14px 0;border-block:1px solid #30353e}
#cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(315px,100%),1fr));gap:16px;margin-bottom:28px}
article{background:#1b1f25;padding:16px;border-radius:12px;min-width:0}video{background:#070809;display:block;width:100%;aspect-ratio:16/9;margin:12px 0}
.row{margin-top:10px}.idx{color:#a2efd0;font:14px ui-monospace,monospace}#msg{color:#ffcb8a}li{padding:10px 0;border-bottom:1px solid #292d34}
li button{padding:4px 10px;margin-left:12px}strong{overflow-wrap:anywhere}
</style>
<header><div><small>PIXVERSE　/　LOCAL REVIEW</small><h1>Compare takes</h1></div><button class="go" id="save" disabled>Export selections ↓</button></header>
<p id="info"></p>
<nav><button id="play">Play aligned</button><button id="stop">Pause</button>
<label><input type="checkbox" id="loop" checked> Loop selection</label>
<label>Before action <input id="before" type="number" min="0" value="0"></label>
<label>After <input id="after" type="number" min="1" value="48"></label>
<span id="msg" role="status"></span></nav>
<section id="cards"></section>
<h2>Selected clips</h2><p>Picture plays in list order. Set Sound at to a program frame or leave it blank to follow the previous sound on that track. Out points are exclusive.</p>
<p class="idx" id="duration" aria-live="polite"></p>
<ol id="list"></ol>
<script type="application/json" id="data">__INPUT__</script>
<script>
"use strict";
const $=id=>document.getElementById(id);
const [doc,files,limits,origins]=JSON.parse($("data").textContent), fps=doc.fps, cuts=doc.selections||[];
const el=(tag,parent,text)=>{let item=document.createElement(tag);parent.append(item);if(text!==undefined)item.textContent=text;return item};
function button(parent,text,action){const b=el("button",parent,text);b.onclick=action;return b}
function number(parent,text,n){const l=el("label",parent,text+" "),i=el("input",l);i.type="number";i.value=n;i.min=0;return i}
function row(card){const r=el("div",card);r.className="row";return r}
let timer=0, selected=0, serial=0;
function validRange(start,end,last){
 return Number.isSafeInteger(start)&&Number.isSafeInteger(end)&&start>=0&&start<end&&end<=last;
}
$("info").textContent=fps+" fps · Set an action frame on each take. Switch Listen while playing to compare dialogue.";
const cards=doc.takes.map((take,i)=>{
 const card=el("article",$("cards")), top=row(card);
 el("strong",top,take.name||take.node_id);
 const listen=button(top,"Listen",()=>select(i)), clock=el("span",top);clock.className="idx";
 const media=el("video",card);media.playsInline=true;media.controls=true;media.preload="metadata";media.src=files[i];
 const actionRow=row(card), mark=number(actionRow,"Action",take.action_frame||0);
 mark.required=true;
 const bounds=limits[i], declared=take.frames;
 const limit=type=>ready?Math.min(take.frames,bounds[type]||0):0;
 const actionType=bounds.video?"video":"audio";
 let displayType=actionType,ready=false;
 mark.setCustomValidity("Wait for media metadata before exporting.");
 const time=(frame,type)=>origins[i][type]+frame/fps;
 const frame=(type=displayType)=>Math.max(0,Math.round((media.currentTime-time(0,type))*fps));
 button(actionRow,"Set here",()=>{if(ready)mark.value=Math.min(frame(actionType),limit(actionType)-1)});
 const range=row(card), start=number(range,"In",0), end=number(range,"Out",take.frames||fps*2);
 const buttons=row(card);button(buttons,"Set in",()=>start.value=frame());button(buttons,"Set out",()=>end.value=frame());
 for(const type of ["video","audio"])if(bounds[type]){
   button(buttons,type==="video"?"Play picture":"Play sound",()=>play(i,{type,in:+start.value,out:+end.value}));
 }
 listen.disabled=!bounds.audio;
 el("small",card,"Picture "+Math.min(declared??Infinity,bounds.video)+" frames · Sound "+Math.min(declared??Infinity,bounds.audio)+" frames");
 const mix=row(card), volume=number(mix,"Gain",1), at=number(mix,"Sound at",0);volume.step=0.1;volume.max=2;
 const add=type=>{
    if(!ready||![start,end,volume,at].every(x=>x.value!==""&&x.checkValidity())||!validRange(+start.value,+end.value,limit(type))){
      $("msg").textContent="Check the frame range and gain.";return}
    let id;do{id="cut-"+(++serial)}while(cuts.some(c=>c.id===id));
    const clip={id,node_id:take.node_id,type,in:+start.value,out:+end.value,volume:+volume.value};
    if(type==="audio"){clip.at=+at.value;clip.track="sound-"+id}
    cuts.push(clip);render();$("msg").textContent="Added "+id;
 };
 const keep=row(card);
 if(bounds.video)button(keep,"+ Picture",()=>add("video"));
 if(bounds.audio)button(keep,"+ Sound",()=>add("audio"));
 const detail=el("details",card);el("summary",detail,"Prompt and source");el("p",detail,take.node_id+" · "+(take.prompt||"No prompt"));
 media.onloadedmetadata=()=>{
   ready=false;mark.setCustomValidity("Wait for media metadata before exporting.");
   const actual=Math.max(bounds.video,bounds.audio);
   if(!Number.isSafeInteger(actual)||actual<=0)return;
   take.frames=Math.min(declared??actual,actual);ready=true;
   mark.max=limit(actionType)-1;mark.setCustomValidity("");
   end.value=declared?Math.min(+end.value,take.frames):take.frames;
   $("save").disabled=cards.some(card=>card.mark.validity.customError);
   checkRanges();
 };
 media.ontimeupdate=()=>clock.textContent="F "+frame();
 media.onerror=()=>{ready=false;$("save").disabled=true;mark.setCustomValidity("Media unavailable.");$("msg").textContent="Check local playback for "+take.node_id};
 return {media,listen,mark,limit,time,actionType,display(type){displayType=type}};
});
function select(i){selected=i;cards.forEach((c,j)=>{c.media.muted=i!==j;c.listen.setAttribute("aria-pressed",i===j)})}
function stop(){cancelAnimationFrame(timer);cards.forEach(c=>c.media.pause())}
function play(single,clip){
 stop();$("msg").textContent="";
 if(single===undefined&&!validMarks())return;
 const group=single===undefined?cards:[cards[single]];
 if(single!==undefined)select(single);
 const windows=group.map(c=>clip?[clip.in,clip.out,clip.type??"video"]:
   [+c.mark.value-(+$("before").value),+c.mark.value+(+$("after").value),c.actionType]);
 if(windows.some(([a,b,type],i)=>!validRange(a,b,group[i].limit(type)))){
    $("msg").textContent="Choose a range inside every take.";return}
 const times=windows.map(([a,b,type],i)=>{
    const c=group[i];c.display(type);
    return [c.time(a,type),c.time(b,type)];
 });
 function restart(){
    group.forEach((c,i)=>{c.media.currentTime=times[i][0];
      c.media.play().catch(e=>{if(e.name!=="AbortError"){stop();$("msg").textContent="Use native controls to allow playback."}})});
 }
 function sync(){
    const master=group[0].media,elapsed=master.currentTime-times[0][0];
    if(!master.seeking&&(master.currentTime>=times[0][1]||master.ended)){
      if(!$("loop").checked){stop();return}restart()
    }else if(!master.seeking){
      group.slice(1).forEach((c,i)=>{const t=times[i+1][0]+elapsed;
        if(!c.media.seeking&&Math.abs(c.media.currentTime-t)>1.5/fps)c.media.currentTime=t})
    }
    timer=requestAnimationFrame(sync)
 }
 restart();timer=requestAnimationFrame(sync)
}
function total(){
 const frames=cuts.reduce((n,c)=>c.type==="audio"?n:n+c.out-c.in,0);
 $("duration").textContent=frames+" picture frames · "+(frames/fps).toFixed(3)+" s";
}
const rangeChecks=[];
function checkRanges(){for(const check of rangeChecks)check()}
function render(){
 rangeChecks.length=0;
 $("list").replaceChildren();
 cuts.forEach((c,i)=>{
   const item=el("li",$("list")), line=row(item), index=doc.takes.findIndex(t=>t.node_id===c.node_id);
   el("strong",line,c.id+" · "+(c.type??"video")+" · "+c.node_id);
   const start=number(line,"In",c.in),end=number(line,"Out",c.out),gain=number(line,"Gain",c.volume??1);
   gain.step="any";gain.max=2;
   const at=c.type==="audio"?number(line,"Sound at",c.at??""):null;
   const fields=[start,end,gain,...(at?[at]:[])];
   const check=()=>{
     const last=cards[index]?.limit(c.type??"video")??0;
     end.setCustomValidity(validRange(start.valueAsNumber,end.valueAsNumber,last)?"":"Choose a valid source range.");
   };
   rangeChecks.push(check);
   check();
   fields.forEach(field=>{
     field.required=field!==at;
     field.oninput=()=>{
       check();
       if(fields.some(f=>!f.validity.valid))return;
       c.in=+start.value;c.out=+end.value;c.volume=+gain.value;
       if(at){if(at.value==="")delete c.at;else c.at=+at.value}total();
     };
   });
   button(line,"Play source range",()=>{if(valid())play(index,c)}).disabled=index<0;
   button(line,"Remove",()=>{stop();cuts.splice(i,1);render()});
 });
 total()
}
function validMarks(){
 return cards.every(({mark})=>mark.reportValidity());
}
function valid(){
 checkRanges();
 return [...$("list").querySelectorAll("input")].every(input=>input.reportValidity())
}
$("play").onclick=()=>play();$("stop").onclick=stop;
$("save").onclick=()=>{
 if(!valid()||!validMarks())return;
 if(cuts.some(c=>!validRange(c.in,c.out,cards[doc.takes.findIndex(t=>t.node_id===c.node_id)]?.limit(c.type??"video")??0))){
   $("msg").textContent="Choose a range inside each media file.";return
 }
 const takes=doc.takes.map((take,i)=>({...take,action_frame:cards[i].mark.valueAsNumber}));
 const selections=cuts.map(c=>{const copy={...c};if(c.type!=="audio")delete copy.at;return copy});
 const url=URL.createObjectURL(new Blob([JSON.stringify({...doc,takes,selections},null,2)],{type:"application/json"}));
 const a=document.createElement("a");a.href=url;a.download="selections.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
select(0);render();
</script></html>"""

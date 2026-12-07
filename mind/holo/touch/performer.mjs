// The previous visible portrait is captured at interrupt time; it remains behind
// the incoming video through its first decoded frames, even on a cold media load.
export function makePerformer(manifest,source,report=()=>{}){
 const plate=document.createElement('canvas'),prior=document.createElement('canvas');
 plate.width=prior.width=300;plate.height=prior.height=534;
 const g=plate.getContext('2d'),prev=prior.getContext('2d'),poster=new Image();
 let video=null,visible=null,gen=0,fade=0,fadeLength=.17,clock=0,current=null,pending=null,done=null,cue=null,fired=false;
 const lookup=new Map(manifest.clips.map(c=>[c.id,c]));
 poster.onload=()=>{if(!visible){g.drawImage(poster,0,0,plate.width,plate.height);prev.drawImage(plate,0,0)}};
 poster.src=source(manifest.poster);
 function dispose(v){if(v){v.pause();v.removeAttribute('src');v.load()}}
 function stop(){
  gen++;dispose(video);video=null;visible=null;current=null;pending=null;done=null;cue=null;
  g.clearRect(0,0,plate.width,plate.height);if(poster.naturalWidth)g.drawImage(poster,0,0,plate.width,plate.height);
 }
 function play(id,{purpose='action',onDone=null,onCue=null,rate=1}={}){
  const meta=lookup.get(id);if(!meta)throw Error('Missing performance '+id);
  const token=++gen;prev.clearRect(0,0,prior.width,prior.height);prev.drawImage(plate,0,0);
  dispose(video);const v=document.createElement('video');video=v;visible=null;current=meta;pending=id;
  done=onDone;cue=onCue;fired=false;v.muted=true;v.playsInline=true;v.preload='auto';
  const accent=meta.accentFrame/24;
  const start=['idle','oneShot'].includes(purpose)?0:purpose==='serve'?Math.max(.12,accent-.68):purpose==='catch'?Math.max(.12,accent-.24):purpose==='follow'?Math.max(.16,accent-1.18):Math.max(.22,accent-.67);
  const end=['idle','oneShot'].includes(purpose)?meta.frames/24-.035:Math.min(meta.frames/24-.15,accent+(purpose==='follow'?1.28:purpose==='catch'?.9:1.13));
  let started=false;
  const fail=e=>{if(token===gen){const cb=done;stop();report(e instanceof Error?e:new Error('Cannot decode '+id));cb?.()}};
  async function begin(){if(started||token!==gen)return;started=true;
   try{v.playbackRate=rate;await v.play();if(token!==gen)return;
    fade=clock;fadeLength=purpose==='idle'?.29:.16;visible={v,end};pending=null;
   }catch(e){fail(e)}}
  v.onerror=fail;v.onloadeddata=()=>{if(token!==gen)return;
   if(start>.02){v.onseeked=begin;v.currentTime=Math.min(start,Math.max(0,v.duration-.18))}else begin()};
  v.src=source(meta.file);v.load();
 }
 function update(dt){
  clock+=dt;if(!visible)return;
  const {v,end}=visible;if(v.readyState>=2){
   const t=Math.min(1,(clock-fade)/fadeLength);g.globalAlpha=1;g.drawImage(prior,0,0);
   g.globalAlpha=t*t*(3-2*t);g.drawImage(v,0,0,plate.width,plate.height);g.globalAlpha=1;
   if(!fired&&current&&v.currentTime*24>=current.accentFrame){fired=true;cue?.(current)}
  }
  if(v.ended||v.currentTime>=end){const cb=done;done=null;cue=null;visible=null;dispose(video);video=null;current=null;cb?.()}
 }
 return {plate,play,update,stop,register(meta){if(!meta?.id||!meta.file||!Number.isFinite(meta.frames)||meta.frames<1)throw Error('Invalid performance');lookup.set(meta.id,meta)},get performing(){return !!current},get clip(){return current},get frame(){return visible?visible.v.currentTime*24:current?.accentFrame||0},get pending(){return pending}};
}

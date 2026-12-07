import {drawProjection} from './projector.mjs';

// Mount on a portrait canvas. The client owns scene selection and captions.
export function mountProjection(canvas,manifest,{asset=p=>p,onState=()=>{},onError=()=>{}}={}){
 const movie=document.createElement('video');movie.muted=true;movie.playsInline=true;movie.preload='auto';
 const poster=new Image();let scene=manifest.scenes[0],input={},running=false,epoch=0,raf=0;
 let ring=[],last=-1,scrub=false,disposed=false,active=null;
 const getFrame=()=>Math.max(0,Math.min(scene.frames-1,Math.floor(movie.currentTime*manifest.fps+1e-4)));
 const rest=()=>{if(poster.naturalWidth)drawProjection(canvas,poster,scene,0)};
 poster.onload=()=>{if(!running&&!disposed)rest()};poster.src=asset(manifest.poster);
 const setState=s=>onState(s,scene);
 function paint(){
  if(movie.readyState<2)return;
  const f=getFrame();
  if(scene.id==='echo'||scene.id==='backup'){
   if(last>f)ring=[];
   if(f!==last){
    const small=document.createElement('canvas');small.width=120;small.height=214;
    small.getContext('2d').drawImage(movie,0,0,120,214);
    ring.push({f,image:small});if(ring.length>21)ring.shift();
   }
   input.echoFrame=(ring.findLast(r=>r.f<=f-(input.delay||8))||ring[0])?.image;
  }
  last=f;drawProjection(canvas,movie,scene,f,input);
 }
 function loop(){if(!running)return;paint();raf=requestAnimationFrame(loop)}
 function stop(){
  epoch++;running=false;scrub=false;active=null;cancelAnimationFrame(raf);
  movie.pause();movie.removeAttribute('src');movie.load();ring=[];last=-1;input={};rest();setState('rest');
 }
 function select(id){const item=manifest.scenes.find(s=>s.id===id);if(!item)throw Error('Unknown scene '+id);stop();scene=item;rest();setState('ready')}
 async function play(){
  if(disposed)return;
  stop();const now=epoch;running=true;input={};movie.src=asset(scene.plate);
  try{await movie.play();if(now!==epoch)return;setState('playing');loop()}
  catch(error){if(now!==epoch)return;
   if(error.name==='AbortError'&&scene.id==='undo'&&running){setState('playing');loop();return}
   stop();onError(error)}
 }
 function pos(e){const b=canvas.getBoundingClientRect();return [Math.min(360,Math.max(0,(e.clientX-b.left)*360/b.width)),Math.min(640,Math.max(0,(e.clientY-b.top)*640/b.height))]}
 function scrubTo(x){if(!Number.isFinite(movie.duration)||movie.readyState<1)return;
  movie.currentTime=(7+Math.min(1,Math.max(0,x/360))*(scene.frames-18))/manifest.fps;}
 function interact(kind,p){
  if(disposed)return;
  if(kind==='down'&&(!running||(scene.id==='glass'&&getFrame()>scene.frames-46)))void play();
  if(!running)return;
  const f=getFrame();
  if(kind==='down'){
   input.down=true;input.point=p;input.taps=(input.taps||0)+1;
   if(scene.id==='echo')input.delay=4+Math.round(p[0]/360*12);
   if(scene.id==='pixel')input.tap={x:p[0],y:p[1],f:Math.max(18,f)};
   if(scene.id==='glass'){(input.knocks||=[]).push({x:p[0],y:p[1],f:Math.max(8,f)});input.knocks=input.knocks.slice(-24)}
   if(scene.id==='undo'){scrub=true;movie.pause();scrubTo(p[0]);}
  }else if(kind==='move'&&input.down){input.point=p;if(scrub)scrubTo(p[0]);}
  else if(kind==='up'){input.down=false;input.released=f;
   if(scrub){scrub=false;movie.play().catch(e=>{if(running)onError(e)});}
  }
  paint();
 }
 function down(e){if(active!==null)return;const p=pos(e);interact('down',p);active=e.pointerId;canvas.setPointerCapture(e.pointerId)}
 function move(e){if(active===e.pointerId)interact('move',pos(e))}
 function up(e){if(active!==e.pointerId)return;active=null;interact('up',pos(e))}
 const ended=()=>{if(running&&!scrub)stop()};
 const mediaError=()=>{if(running&&movie.error){const e=new Error(movie.error.message||'Could not decode the performance.');stop();onError(e)}};
 const ready=()=>{if(scrub&&input.point){movie.pause();scrubTo(input.point[0])}};
 const seeked=()=>{if(running)paint()};
 movie.addEventListener('loadeddata',ready);movie.addEventListener('seeked',seeked);movie.addEventListener('ended',ended);movie.addEventListener('error',mediaError);
 canvas.style.touchAction='none';canvas.addEventListener('pointerdown',down);canvas.addEventListener('pointermove',move);canvas.addEventListener('pointerup',up);canvas.addEventListener('pointercancel',up);
 return {select,play,stop,interact,get frame(){return getFrame()},get running(){return running},
  destroy(){disposed=true;stop();poster.onload=null;for(const [event,handler] of [['pointerdown',down],['pointermove',move],['pointerup',up],['pointercancel',up]])canvas.removeEventListener(event,handler);for(const [event,handler] of [['loadeddata',ready],['seeked',seeked],['ended',ended],['error',mediaError]])movie.removeEventListener(event,handler)}};
}

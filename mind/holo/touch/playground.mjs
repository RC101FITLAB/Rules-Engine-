import {createWorld,W,H,pads} from './world.mjs';
import {makePerformer} from './performer.mjs';
import {makeRenderer,handPosition} from './renderer.mjs';
import {makeDirector} from './reactions.mjs';
import {makeTricks} from './tricks.mjs';
import {makeIdleSelector,intents} from './idle-selector.mjs';
export function mountPlayground(canvas,manifest,{asset=p=>p,onEvent=()=>{},onStatus=()=>{},onError=()=>{},random=Math.random}={}){
 const actor=makePerformer(manifest,asset,onError),render=makeRenderer(canvas),director=makeDirector(random);
 const idles=makeIdleSelector(manifest.clips.filter(c=>c.origin==='Living Idles'),random);
 const tricks=makeTricks(manifest.projection,asset,random,onError);
 let trickTouch=false,doubleCount=0,mood='waiting',scripted=false,active=null,disposed=false,paused=false,modeName='touch',ticket=0,raf=0,last=performance.now(),acc=0,lockedUntil=0,queued=null,idleAt=0,code='',world;
 function idle(){if(paused||disposed||scripted)return;const beat=idles.next(mood);actor.play(beat.clip.id,{purpose:'idle',rate:beat.rate,onDone:()=>{idleAt=world.time+beat.pauseSeconds}})}
 function animate(d,e){
  const n=++ticket,special=e.event==='return_ball'?'serve':e.event.startsWith('catch_')?'catch':'action';
  lockedUntil=world.time+(['toss_fast','toss_medium','brace','pattern_win','basket','bank_shot','receive'].includes(e.event)?.56:.20);
  const rate=special==='serve'||special==='catch'?1:(.98+Math.max(0,e.power-.5)*.26+random()*.06);
  actor.play(d.first,{purpose:special,rate,onCue:()=>{if(n===ticket&&special==='serve'){
   const p=handPosition(world.a,actor.clip,actor.frame);world.cue('release',p.x,p.y)}},
   onDone:()=>{if(n!==ticket||paused)return;actor.play(d.second,{purpose:'follow',onDone:()=>{if(n===ticket)idleAt=world.time+.24+random()*.85}})}});
 }
 function signal(e){
  idles.breakPhrase();
  const d=director.choose(e.event,e);if(!d)return;
  render.burst(e,d.light);if(e.event==='double_tap'&&modeName==='touch'&&++doubleCount%3===0){tricks.choose();status();return}
  onEvent({...e,opening:d.first,followThrough:d.second});
  const visualOnly=(world?.b.phase==='serving'||world?.b.phase==='caught')&&
    !['return_ball','catch_high','catch_low'].includes(e.event);
  if(visualOnly)return;
  if(['floor','wall','ceiling','recovery'].includes(e.event)&&world.time<lockedUntil){queued={d,e};return}
  queued=null;animate(d,e);
 }
 world=createWorld({random,onEvent:signal});
 function status(){
  const {game,b}=world;
  const state=paused?'Paused':tricks.active?tricks.scene.title:game.mode==='echo'?(game.turn==='show'?'Watch WICk’s lights':game.turn==='repeat'?'Your turn':game.turn==='retry'?'Watch once more':'Pattern complete'):
    game.mode==='catch'?(b.phase==='caught'?'She caught it':b.phase==='serving'?'Here it comes':b.phase==='return'?'Catch her return':b.phase==='held'?'Flick toward WICk':b.phase==='ready'?'Your serve':'Ball in play'):
    game.mode==='hoops'?(b.phase==='scored'?'Basket!':b.phase==='held'?'Aim above the hoop':'Shoot on the way down'):'Free play';
  const next=[game.mode,game.score,game.best,game.round,game.pos,state].join('|');if(code!==next){code=next;onStatus({mode:game.mode,score:game.score,best:game.best,round:game.round,state,trick:tricks.active?tricks.scene:null})}
 }
 function tick(now){
  if(disposed||paused)return;
  const dt=Math.min(.055,Math.max(0,(now-last)/1000));last=now;acc+=dt;
  while(acc>=1/120){world.step(1/120);acc-=1/120}
  if(queued&&world.time>=lockedUntil){const {e,d}=queued;queued=null;animate(d,e)}
  if(!actor.performing&&world.time>=idleAt)idle();
  actor.update(dt);
  if(actor.clip&&['caught','serving'].includes(world.b.phase)){const p=handPosition(world.a,actor.clip,actor.frame);const k=1-Math.exp(-dt*20);world.cue('follow',world.b.x+(p.x-world.b.x)*k,world.b.y+(p.y-world.b.y)*k)}
  render.draw(world,tricks.blend(actor.plate,dt));status();raf=requestAnimationFrame(tick);
 }
 function select(value){
  if(disposed)return;abortInput();tricks.stop();scripted=false;if(!paused)world.resume();ticket++;actor.stop();queued=null;lockedUntil=0;render.reset();idleAt=world.time+.10;
  modeName=value;world.mode(value);code='';if(paused){ticket++;actor.stop()}status();
 }
 function abortInput(){if(active!==null){world.up(0,0,true);if(canvas.hasPointerCapture(active))canvas.releasePointerCapture(active);active=null}}
 function suspend(){
  if(paused||disposed)return;tricks.stop();scripted=false;paused=true;ticket++;abortInput();world.pause();actor.stop();queued=null;cancelAnimationFrame(raf);code='';status();
 }
 function resume(){
  if(!paused||disposed)return;paused=false;last=performance.now();acc=0;idleAt=0;world.resume();code='';raf=requestAnimationFrame(tick);
 }
 const position=e=>{const r=canvas.getBoundingClientRect();return {x:(e.clientX-r.left)*W/r.width,y:(e.clientY-r.top)*H/r.height}};
 function down(e){if(active!==null||paused||e.button!==0)return;const p=position(e);
  trickTouch=tricks.pointer('down',p.x,p.y,world.a);
  if(trickTouch||world.down(p.x,p.y)){active=e.pointerId;canvas.setPointerCapture(active);e.preventDefault()}}
 function move(e){if(e.pointerId!==active)return;const p=position(e);if(trickTouch)tricks.pointer('move',p.x,p.y,world.a);else world.move(p.x,p.y);e.preventDefault()}
 function up(e){if(e.pointerId!==active)return;const p=position(e);if(trickTouch){tricks.pointer('up',p.x,p.y,world.a);trickTouch=false}else world.up(p.x,p.y,e.type==='pointercancel'||e.type==='lostpointercapture');active=null;}
 function recall(){if(paused||scripted)return;
  if(modeName==='echo'){world.replay();code='';status()}
  else if(modeName==='catch'||modeName==='hoops'){abortInput();world.parked();signal({event:'offer',x:world.b.x,y:world.b.y,power:.5,time:world.time,mode:modeName})}
  else select('touch');
 }
 function key(e){if(paused)return;const ix=['1','2','3'].indexOf(e.key);
  if(modeName==='echo'&&ix>=0){const p=pads[ix];world.down(p.x,p.y);world.up(p.x,p.y);e.preventDefault()}
  else if(e.key==='Enter'&&modeName==='touch'){world.down(world.a.x,world.a.y-36);world.up(world.a.x,world.a.y-36);e.preventDefault()}
 }
 const listeners=[['pointerdown',down],['pointermove',move],['pointerup',up],['pointercancel',up],['lostpointercapture',up],['keydown',key]];
 for(const [k,fn] of listeners)canvas.addEventListener(k,fn);
 canvas.style.touchAction='none';canvas.width=800;canvas.height=1080;
 select('touch');raf=requestAnimationFrame(tick);
 function perform(meta,onComplete=()=>{}){
  if(paused||disposed)return false;
  actor.register(meta);abortInput();tricks.stop();scripted=true;world.pause();queued=null;const n=++ticket;
  actor.play(meta.id,{purpose:'oneShot',onDone(){if(n!==ticket)return;scripted=false;world.resume();idleAt=world.time+.12;onComplete()}});return true;
 }
 function playTrick(id){if(disposed||paused||scripted||modeName!=='touch')return false;abortInput();tricks.choose(id);code='';status();return true}
 return {select,recall,suspend,resume,perform,playTrick,setIdleMood(value){if(!Object.hasOwn(intents,value))throw Error('Unknown idle mood');mood=value},get mode(){return modeName},get suspended(){return paused},
  destroy(){if(disposed)return;suspend();disposed=true;for(const [k,fn] of listeners)canvas.removeEventListener(k,fn);tricks.destroy();actor.stop()}};
}

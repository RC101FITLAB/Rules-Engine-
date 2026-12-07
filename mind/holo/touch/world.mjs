import {throwEvent} from './bridge.mjs';
export const W=400,H=540,home={x:200,y:265};
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
const speed=(x,y)=>Math.hypot(x,y);
export const pads=[{x:79,y:460},{x:200,y:460},{x:321,y:460}];
export function createWorld({onEvent=()=>{},random=Math.random}={}){
 const a={...home,vx:0,vy:0,angle:0,spin:0};
 const b={x:202,y:445,vx:0,vy:0,phase:'off',age:0,timer:0,bank:false,trail:[]};
 const game={mode:'touch',score:0,best:0,turn:'',seq:[],pos:0,flash:-1,flashEnd:0,next:0,round:0,hoopX:286};
 let time=0,touch=null,prevTap=null,lastImpact=-10,lastAction=0,thrown=0,air=false,relax=0,due=null,paused=false,serial=0,waitServe=false;
 const bests={catch:0,hoops:0,echo:0};
 function emit(event,x=a.x,y=a.y,power=.5,extra={}){
  lastAction=time;onEvent({event,x,y,power,time,mode:game.mode,...extra});
 }
 const actorHit=(x,y)=>Math.abs(x-a.x)<77&&y>a.y-116&&y<a.y+124;
 function zone(x,y){if(y<a.y-71)return 'tap_hair';if(y<a.y-3)return 'tap_face';if(Math.abs(x-a.x)>36&&y<a.y+100)return 'tap_hand';return 'tap_body'}
 function parked(){Object.assign(b,{x:200,y:443,vx:0,vy:0,age:0,timer:0,phase:'ready',bank:false,trail:[]});waitServe=false}
 function showSequence(){
  game.turn='show';game.pos=0;game.flash=-1;game.next=time+.55;
 }
 function extend(){game.seq.push(Math.floor(random()*3));game.round=game.seq.length;showSequence()}
 function mode(value){
  if(!['touch','catch','hoops','echo'].includes(value))throw Error('Unknown mode');
  touch=null;air=false;due=null;prevTap=null;waitServe=false;serial++;
  Object.assign(a,{...home,vx:0,vy:0,angle:0,spin:0});
  Object.assign(game,{mode:value,score:0,best:bests[value]||0,turn:'',seq:[],round:0,pos:0,flash:-1,hoopX:286});
  parked();b.phase=value==='touch'||value==='echo'?'off':'ready';lastAction=time;
  if(value==='echo')extend();else if(value!=='touch')emit('offer',b.x,b.y);
 }
 function score(){game.score++;bests[game.mode]=Math.max(game.score,bests[game.mode]||0);game.best=bests[game.mode]}
 function tapPad(i){
  if(game.turn!=='repeat')return;
  game.flash=i;game.flashEnd=time+.28;
  if(game.seq[game.pos]!==i){emit('try_again',pads[i].x,pads[i].y);game.turn='retry';game.pos=0;game.next=time+1;return}
  game.pos++;if(game.pos===game.seq.length){score();emit('pattern_win',pads[i].x,pads[i].y,.9);game.turn='won';game.next=time+1.25}
  else emit('pad_right',pads[i].x,pads[i].y);
 }
 function hitPad(x,y){return pads.findIndex(p=>speed(p.x-x,p.y-y)<43)}
 function down(x,y){
  if(paused||touch)return false;
  if(game.mode==='echo'){const i=hitPad(x,y);if(i>=0){tapPad(i);return true}}
  const grab=b.phase!=='off'&&b.phase!=='caught'&&b.phase!=='serving'&&speed(x-b.x,y-b.y)<32;
  const kind=grab?'ball':actorHit(x,y)?'actor':'glass';
  touch={kind,x,y,sx:x,sy:y,ox:x-a.x,oy:y-a.y,t:time,moved:0,drag:false,hold:false,flips:0,sign:0,path:0,vx:0,vy:0,trace:[{x,y,t:time}]};
  if(kind==='actor'){a.vx=a.vy=0;air=false;due=null;}
  if(grab){if(b.phase==='return'){score();emit('receive',x,y,.8)}else emit('grab_ball',x,y);b.phase='held';b.vx=b.vy=0;b.age=0;b.trail=[];b.bank=false;}
  return true;
 }
 function move(x,y){
  if(!touch||paused)return;const p=touch,dx=x-p.x,dy=y-p.y;
  p.path+=speed(dx,dy);p.moved=Math.max(p.moved,speed(x-p.sx,y-p.sy));
  if(Math.abs(dx)>2){const dir=Math.sign(dx);if(p.sign&&dir!==p.sign)p.flips++;p.sign=dir}
  p.x=x;p.y=y;p.trace.push({x,y,t:time});p.trace=p.trace.filter(o=>time-o.t<.17).slice(-24);
  if(p.kind==='actor'&&p.moved>9){
   if(!p.drag){p.drag=true;emit('lift',x,y)}
   a.x=clamp(x-p.ox,76,W-76);a.y=clamp(y-p.oy,122,H-143);a.angle=clamp(a.angle+dx*.001,-.33,.33);
   if(p.flips>=3&&!p.wiggled){p.wiggled=true;emit('wiggle',a.x,a.y,.8)}
  }else if(p.kind==='ball'){b.x=clamp(x,12,W-12);b.y=clamp(y,12,H-13)}
 }
 function releaseVelocity(p){
  const old=p.trace.find(o=>time-o.t<=.14&&time-o.t>=.018)||p.trace.at(-2);
  if(!old||time-old.t>.18)return [0,0];const dt=Math.max(1/90,time-old.t);
  const vx=(p.x-old.x)/dt,vy=(p.y-old.y)/dt,n=speed(vx,vy),k=n>1450?1450/n:1;
  return [vx*k,vy*k];
 }
 function up(x,y,cancel=false){
  if(!touch)return;const p=touch;if(!cancel&&(p.x!==x||p.y!==y))move(x,y);
  touch=null;if(cancel){if(p.kind==='ball')parked();a.vx=a.vy=0;return}
  const [vx,vy]=releaseVelocity(p),v=speed(vx,vy);
  if(p.kind==='ball'){
   if(p.moved<7||v<45){b.phase='loose';b.vx=0;b.vy=0}
   else{b.phase='out';b.vx=vx;b.vy=vy;emit('watch_ball',x,y,Math.min(1,v/900))}
   b.age=0;b.timer=0;return;
  }
  if(p.kind==='actor'&&p.drag){
   if(v<85&&p.path<90&&time-p.t>.42){emit('stroke',x,y);relax=time+.9;return}
   a.vx=vx*.66;a.vy=vy*.66;a.spin=clamp(vx/750,-1.35,1.35);air=v>85;thrown=v;relax=time+1.8;
   emit(throwEvent(v),a.x,a.y,Math.min(1,v/1000),{vx,vy});return;
  }
  if(p.hold)return;
  const double=prevTap&&time-prevTap.t<.34&&speed(x-prevTap.x,y-prevTap.y)<34;
  emit(double?'double_tap':p.kind==='actor'?zone(x,y):'glass',x,y);
  prevTap=double?null:{x,y,t:time};
 }
 function throwBack(){
  if(b.phase!=='caught')return;
  b.phase='serving';b.timer=0;waitServe=true;emit('return_ball',a.x,a.y+.2*100,.8);
 }
 function releaseBall(){
  if(!waitServe||b.phase!=='serving')return;
  waitServe=false;b.phase='return';b.age=0;b.timer=0;
  const target=clamp(200+(random()-.5)*170,55,345),duration=1.02;
  b.vx=(target-b.x)/duration;b.vy=(435-b.y-.5*620*duration*duration)/duration;
 }
 // Host animation markers can release the ball exactly on the visible hand opening.
 function cue(type,x,y){
  if((b.phase==='caught'||b.phase==='serving')&&Number.isFinite(x)&&Number.isFinite(y)){b.x=x;b.y=y}
  if(type==='release')releaseBall();
 }
 function stepBall(dt){
  if(['off','ready','held'].includes(b.phase))return;
  b.age+=dt;b.timer+=dt;
  if(b.phase==='caught'){if(b.timer>.99)throwBack();return}
  if(b.phase==='serving'){if(b.timer>1.75)releaseBall();return}
  const oldY=b.y,oldX=b.x;b.vy+=620*dt;b.x+=b.vx*dt;b.y+=b.vy*dt;
  if(b.x<11||b.x>W-11){b.x=clamp(b.x,11,W-11);b.vx*=-.76;b.bank=true}
  if(b.y<12){b.y=12;b.vy=Math.abs(b.vy)*.63}
  if(game.mode==='catch'&&b.phase==='out'&&b.age>.045&&Math.abs(b.x-a.x)<60&&Math.abs(b.y-a.y)<80){
   const high=b.y<a.y-8;b.phase='caught';b.timer=0;b.vx=b.vy=0;b.trail=[];
   emit(high?'catch_high':'catch_low',b.x,b.y,.8);return;
  }
  if(game.mode==='hoops'&&b.phase==='out'&&oldY<135&&b.y>=135&&b.vy>0){
   const at=oldX+(b.x-oldX)*(135-oldY)/(b.y-oldY),dx=Math.abs(at-game.hoopX);
   if(dx<26){score();emit(b.bank?'bank_shot':'basket',at,135,1);game.hoopX=game.hoopX>200?103:292;b.phase='scored';b.timer=0}
   else if(dx<44){emit('near_rim',at,135);b.vx+=Math.sign(at-game.hoopX)*72;b.vy*=-.45;b.bank=true}
  }
  if(b.y>=H-42&&b.vy>0){b.y=H-42;b.vy*=-.52;b.vx*=.71;
   if(b.phase==='out'||b.phase==='return'){emit('missed',b.x,b.y,.45);b.phase='loose';b.timer=0}
  }
  if((b.phase==='loose'||b.phase==='scored')&&b.timer>1.8||b.age>7)parked();
 }
 function step(dt){
  if(paused)return;time+=dt;
  if(touch?.kind==='actor'&&!touch.drag&&!touch.hold&&time-touch.t>.56){touch.hold=true;emit('hold',touch.x,touch.y)}
  if(!touch||touch.kind!=='actor'){
   if(air){a.vy+=225*dt;a.x+=a.vx*dt;a.y+=a.vy*dt;
    let impact='';if(a.x<76||a.x>W-76){a.x=clamp(a.x,76,W-76);a.vx*=-.49;impact='wall'}
    if(a.y<122){a.y=122;a.vy=Math.abs(a.vy)*.48;impact='ceiling'}
    if(a.y>H-143){a.y=H-143;a.vy=-Math.abs(a.vy)*.36;a.vx*=.74;impact='floor';if(Math.abs(a.vy)<55)air=false}
    a.vx*=Math.exp(-dt*1.2);a.angle=clamp(a.angle+a.spin*dt,-.42,.42);a.spin*=Math.exp(-dt*2.9);
    if(impact&&time-lastImpact>.40){lastImpact=time;emit(impact,a.x,a.y,clamp(thrown/1000,.25,1))}
    if(!air&&thrown>420)due=time+.40;
   }else if(time>relax){const k=1-Math.exp(-dt*2.3);a.x+=(home.x-a.x)*k;a.y+=(home.y-a.y)*k}
   a.angle*=Math.exp(-dt*2.5);
  }
  if(due&&time>=due){due=null;emit('recovery')}
  stepBall(dt);
  if(game.mode==='echo'){
   if(time>game.flashEnd)game.flash=-1;
   if(game.turn==='show'&&time>=game.next){
    if(game.pos>=game.seq.length){game.turn='repeat';game.pos=0;game.flash=-1}
    else{const i=game.seq[game.pos++];game.flash=i;game.flashEnd=time+.45;game.next=time+.75;emit('show_pattern',pads[i].x,pads[i].y)}
   }else if(game.turn==='retry'&&time>=game.next)showSequence();
   else if(game.turn==='won'&&time>=game.next)extend();
  }
 }
 return {a,b,game,mode,down,move,up,cue,step,parked,replay(){if(game.mode==='echo')showSequence()},get time(){return time},get held(){return touch?.kind},get pointer(){return touch},get idleAge(){return time-lastAction},get serial(){return serial},
  pause(){up(0,0,true);paused=true},resume(){paused=false},get paused(){return paused}};
}

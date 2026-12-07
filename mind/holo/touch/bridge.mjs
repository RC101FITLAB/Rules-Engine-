import {makeDirector,reactions} from './reactions.mjs';
export function throwEvent(v){return v<85?'set_down':v<310?'toss_soft':v<750?'toss_medium':'toss_fast'}
export function makeHologramBridge({play,available=()=>true,random=Math.random}){
 const director=makeDirector(random);let blocked=false;
 function react(event,detail={}){
  if(blocked||!available()||!reactions[event])return false;
  play({...director.choose(event,detail),...detail});return true;
 }
 return {react,setBlocked(value){blocked=!!value},
  // The existing emitter grip stores displacement per 16 ms. Convert once.
  fromGrip(velocity,stageWidth){const k=62.5*400/Math.max(stageWidth,1);
   const vx=velocity.x*k,vy=velocity.y*k;return react(throwEvent(Math.hypot(vx,vy)),{vx,vy})},
  portraitTap(x,y){return react(y<.24?'tap_hair':y<.5?'tap_face':Math.abs(x-.5)>.23?'tap_hand':'tap_body')},
  idle:()=>director.idle()};
}

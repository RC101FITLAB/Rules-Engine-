// Acting choices are grouped by what the visitor actually did. The second beat is
// independently selected from compatible responses and is dropped on fresh input.
const row=(opening,finish,light)=>({opening:opening.split(' '),finish:finish.split(' '),light});
export const reactions={
 tap_face:row('boop nose_itch caught_looking question_brow','hide_smile long_blink shy_wave','spark'),
 tap_hair:row('hair_tuck peek shoulder_reset question_brow','lost_in_thought almost_laugh quiet_breath','thread'),
 tap_hand:row('listen_touch shy_wave hand_to_heart tiny_pinch','single_nod hide_smile quiet_breath','hand'),
 tap_body:row('question_brow shoulder_reset single_nod tiny_shrug','quiet_breath hide_smile ear_lean','ripple'),
 glass:row('follow_left follow_right ear_lean look_up','single_nod lost_in_thought shy_wave','ripple'),
 double_tap:row('boop peekaboo peek caught_looking','almost_laugh hide_smile shy_wave','double'),
 hold:row('listen_touch hand_to_heart long_blink ear_lean','quiet_breath single_nod lost_in_thought','heart'),
 stroke:row('hair_tuck hide_smile listen_touch hand_to_heart','long_blink quiet_breath lost_in_thought','thread'),
 lift:row('float look_up question_brow bank','ear_lean quiet_breath tiny_shrug','lift'),
 wiggle:row('dizzy peek tiny_shrug almost_laugh','shoulder_reset long_blink hide_smile','orbit'),
 set_down:row('land quiet_breath single_nod shoulder_reset','lost_in_thought look_down hand_to_heart','dust'),
 toss_soft:row('float bank follow_left follow_right','quiet_breath single_nod look_down','lift'),
 toss_medium:row('bank brace look_up float','land shoulder_reset tiny_shrug','trail'),
 toss_fast:row('brace dizzy bank peek','land almost_laugh shoulder_reset','comet'),
 wall:row('brace bank tiny_shrug caught_looking','shoulder_reset hide_smile ear_lean','double'),
 ceiling:row('look_up brace peek float','long_blink question_brow shoulder_reset','spark'),
 floor:row('land brace shoulder_reset tiny_shrug','quiet_breath almost_laugh single_nod','dust'),
 recovery:row('dizzy shoulder_reset smooth_collar hair_tuck','quiet_breath hide_smile single_nod','orbit'),
 offer:row('serve lob point look_down','shy_wave ear_lean question_brow','hand'),
 grab_ball:row('look_down follow_right follow_left question_brow','ear_lean single_nod quiet_breath','spark'),
 watch_ball:row('look_up follow_left follow_right point','single_nod ear_lean lost_in_thought','trail'),
 catch_low:row('catch_low catch_chest','hide_smile single_nod hand_to_heart','catch'),
 catch_high:row('catch_high catch_chest','question_brow almost_laugh single_nod','catch'),
 return_ball:row('serve lob','shy_wave hide_smile single_nod','comet'),
 receive:row('cheer single_nod shy_wave hand_to_heart','quiet_breath hide_smile ear_lean','heart'),
 missed:row('miss tiny_shrug peek caught_looking','hide_smile shoulder_reset single_nod','dash'),
 basket:row('cheer almost_laugh hand_to_heart shy_wave','single_nod hide_smile quiet_breath','stars'),
 bank_shot:row('cheer tiny_shrug caught_looking almost_laugh','shy_wave hand_to_heart single_nod','stars'),
 near_rim:row('miss question_brow tiny_shrug ear_lean','single_nod lost_in_thought hide_smile','dash'),
 show_pattern:row('point follow_left follow_right count_fingers','ear_lean single_nod quiet_breath','pulse'),
 pad_right:row('single_nod hide_smile shy_wave question_brow','ear_lean lost_in_thought quiet_breath','spark'),
 pattern_win:row('cheer hand_to_heart almost_laugh shy_wave','single_nod peek hide_smile','stars'),
 try_again:row('tiny_shrug tiny_pinch ear_lean point','single_nod hide_smile quiet_breath','ripple')
};
export const idleTakes=['quiet_breath','long_blink','shoulder_reset','lost_in_thought','hair_tuck','look_down','thinking_lookup','hide_smile','ear_lean'];
export function makeDirector(random=Math.random){
 let recent=[],pairHistory=[],lastIdle='';
 function pick(list){const fresh=list.filter(id=>!recent.includes(id));const pool=fresh.length?fresh:list.filter(id=>id!==recent.at(-1));const choices=pool.length?pool:list;return choices[Math.floor(random()*choices.length)]}
 return {
  choose(event,detail={}){const r=reactions[event];if(!r)return null;
   let optionsForGesture=r.opening;
   if(event==='show_pattern'&&Number.isFinite(detail.x)){
    optionsForGesture=detail.x<140?['point','follow_left']:detail.x>260?['follow_right']:['count_fingers'];
   }
   const first=pick(optionsForGesture);let options=r.finish.filter(id=>id!==first&&!pairHistory.includes(event+'/'+first+'/'+id));
   if(!options.length)options=r.finish.filter(id=>id!==first);
   const second=pick(options);recent=[...recent,first].slice(-5);
   pairHistory=[...pairHistory,event+'/'+first+'/'+second].slice(-24);
   return {event,first,second,light:r.light};
  },
  idle(){const id=pick(idleTakes.filter(x=>x!==lastIdle));recent=[...recent,id].slice(-5);lastIdle=id;return id;}
 };
}
export const combinationCount=()=>Object.values(reactions).reduce((n,r)=>n+r.opening.reduce((m,a)=>m+r.finish.filter(b=>b!==a).length,0),0);

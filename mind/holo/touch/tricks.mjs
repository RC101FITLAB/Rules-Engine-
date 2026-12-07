import {mountProjection} from './stage.mjs';
// Compose the existing responsive projection gags at WICk’s current stage
// position. Input is mapped back into the original 360 × 640 portrait space.
export function makeTricks(manifest,asset,random,report){
 const canvas=document.createElement('canvas'),out=document.createElement('canvas');
 canvas.width=out.width=360;canvas.height=out.height=640;const g=out.getContext('2d');
 let selected=null,active=false,weight=0,down=false,last=[],ready=false;
 const player=mountProjection(canvas,manifest,{asset,onError:report,onState(state){
  if(state==='playing'){ready=true;active=true}
  else if(state==='rest'&&ready){active=false;ready=false;down=false}
 }});
 function stop(){active=false;ready=false;down=false;player.stop()}
 function choose(id){
  stop();let options=manifest.scenes.filter(s=>!last.includes(s.id));
  if(!options.length)options=manifest.scenes;
  selected=id?manifest.scenes.find(s=>s.id===id):options[Math.floor(random()*options.length)];
  if(!selected)throw Error('Unknown projection trick');
  last=[...last,selected.id].slice(-4);player.select(selected.id);active=true;void player.play();return selected;
 }
 function local(x,y,a){const dx=x-a.x,dy=y-a.y,c=Math.cos(a.angle),s=Math.sin(a.angle);
  return [((dx*c+dy*s)/185+.5)*360,((-dx*s+dy*c)/329+.5)*640]}
 function pointer(kind,x,y,a){
  if(!active||!selected)return false;
  const [px,py]=local(x,y,a);
  if(kind==='down'){if(px<0||px>360||py<0||py>640)return false;down=true}
  if(!down)return false;
  player.interact(kind,[Math.max(0,Math.min(360,px)),Math.max(0,Math.min(640,py))]);
  if(kind==='up')down=false;return true;
 }
 function blend(base,dt){
  weight=Math.max(0,Math.min(1,weight+dt*(active&&ready?5.5:-5)));
  if(weight<=0)return base;
  g.globalAlpha=1;g.drawImage(base,0,0,360,640);g.globalAlpha=weight;g.drawImage(canvas,0,0);g.globalAlpha=1;
  return out;
 }
 return {choose,stop,pointer,blend,get active(){return active},get scene(){return selected},destroy(){stop();player.destroy()}};
}

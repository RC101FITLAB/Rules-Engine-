import {W,H,pads} from './world.mjs';
const TAU=2*Math.PI,mint='#91f4d8',amber='#ffca81',iris='#c6aaff',rose='#ffaebc';
const colors=[mint,amber,iris],rgb=['145,244,216','255,202,129','198,170,255'];
function circle(g,x,y,r,color,stroke=0){g.beginPath();g.arc(x,y,Math.max(.01,r),0,TAU);if(stroke){g.strokeStyle=color;g.lineWidth=stroke;g.stroke()}else{g.fillStyle=color;g.fill()}}
function ellipse(g,x,y,rx,ry,color,width){g.beginPath();g.ellipse(x,y,Math.max(.1,rx),Math.max(.1,ry),0,0,TAU);g.strokeStyle=color;g.lineWidth=width;g.stroke()}
function path(g,points,color,width=1,closed=false){g.beginPath();g.moveTo(...points[0]);for(const p of points.slice(1))g.lineTo(...p);if(closed)g.closePath();g.strokeStyle=color;g.lineWidth=width;g.stroke()}
function star(g,x,y,k,color){g.fillStyle=color;g.beginPath();g.moveTo(x,y-k);g.quadraticCurveTo(x+1,y-1,x+k,y);g.quadraticCurveTo(x+1,y+1,x,y+k);g.quadraticCurveTo(x-1,y+1,x-k,y);g.quadraticCurveTo(x-1,y-1,x,y-k);g.fill()}
function heart(g,x,y,k,color){g.save();g.translate(x,y);g.scale(k,k);g.fillStyle=color;g.beginPath();g.moveTo(0,5);g.bezierCurveTo(-13,-4,-5,-11,0,-5);g.bezierCurveTo(5,-11,13,-4,0,5);g.fill();g.restore()}
export function handPosition(actor,clip,frame){
 let at=clip?.palm||[.50,.76];
 const path=clip?.palmTrack;
 if(path?.length&&Number.isFinite(frame)){
  at=path.at(-1).slice(1);
  for(let i=1;i<path.length;i++)if(frame<=path[i][0]){
   const [fa,x,y]=path[i-1],[fb,xx,yy]=path[i],t=Math.max(0,(frame-fa)/(fb-fa));
   at=[x+(xx-x)*t,y+(yy-y)*t];break;
  }
 }
 const [fx,fy]=at,dx=(fx-.5)*185,dy=(fy-.5)*329,c=Math.cos(actor.angle),s=Math.sin(actor.angle);
 return {x:actor.x+dx*c-dy*s,y:actor.y+dx*s+dy*c};
}
export function makeRenderer(canvas){
 const g=canvas.getContext('2d',{alpha:false}),mask=document.createElement('canvas'),base=document.createElement('canvas');
 mask.width=300;mask.height=534;base.width=W*2;base.height=H*2;
 const mg=mask.getContext('2d'),bg=base.getContext('2d');bg.scale(2,2);
 const fade=mg.createLinearGradient(0,0,0,534);fade.addColorStop(0,'transparent');fade.addColorStop(.08,'#fff');fade.addColorStop(.79,'#fff');fade.addColorStop(1,'transparent');mg.fillStyle=fade;mg.fillRect(0,0,300,534);
 mg.globalCompositeOperation='destination-in';const edge=mg.createLinearGradient(0,0,300,0);for(const [n,c] of [[0,'transparent'],[.12,'white'],[.88,'white'],[1,'transparent']])edge.addColorStop(n,c);mg.fillStyle=edge;mg.fillRect(0,0,300,534);
 const skin=document.createElement('canvas');skin.width=300;skin.height=534;const sk=skin.getContext('2d');
 const grad=bg.createRadialGradient(195,228,7,205,277,365);grad.addColorStop(0,'#1c253e');grad.addColorStop(.58,'#101929');grad.addColorStop(1,'#080e1a');bg.fillStyle=grad;bg.fillRect(0,0,W,H);
 bg.lineWidth=.8;for(let i=0;i<5;i++){bg.beginPath();bg.arc(200,218,119+i*44,0,TAU);bg.strokeStyle=i===1?'#23304a':'#1c263b';bg.stroke()}
 for(let i=0;i<69;i++){const x=(i*137.43+13)%W,y=(i*i*11.77+17)%H;circle(bg,x,y,i%6===0?1.1:.65,i%6===0?'#69748b':'#414c62')}
 for(let x=0;x<W;x+=24){path(bg,[[x,495],[x-14,527]],'#18243a',.6)}
 path(bg,[[0,495],[W,495]],'#2e3d56',.65);
 let fx=[],motion=[],orb=[],lastSample=0;
 function burst(e,light){
  fx.push({...e,light});if(fx.length>28)fx.shift();
 }
 function reset(){fx=[];motion=[];orb=[];lastSample=0}
 function paintFx(f,now){
  const age=now-f.time,life=1-age/.95;if(life<=0)return;
  g.save();g.globalAlpha=life;const x=f.x,y=f.y,p=f.power||.5;
  const c=['stars','comet','dust','double'].includes(f.light)?amber:['heart','thread','orbit'].includes(f.light)?iris:mint;
  const d=age*(34+p*27);
  if(['ripple','double','catch','pulse','hand'].includes(f.light)){ellipse(g,x,y,3+d,3+d*.9,c,1.2);if(f.light!=='ripple')ellipse(g,x,y,2+d*.68,2+d*.61,c,.8)}
  if(f.light==='heart'){for(let i=0;i<3;i++)heart(g,x+(i-1)*d*.42,y-d-6*Math.cos(i),(.32+i*.08)*life+.19,rose)}
  if(f.light==='stars'||f.light==='spark'){for(let i=0;i<(f.light==='stars'?12:6);i++){const k=i*2.4+.52;star(g,x+Math.cos(k)*d,y+Math.sin(k)*d+(f.light==='stars'?age*age*22:0),life*(i%3+2),i%2?c:iris)}}
  if(f.light==='thread'||f.light==='orbit'){for(let i=0;i<3;i++){g.beginPath();g.ellipse(x,y,d+5+i*3,4+d*.31,i*.48+age,age+i,age+i+3.9);g.strokeStyle=i%2?mint:c;g.lineWidth=1;g.stroke()}}
  if(['lift','dash','dust','trail','comet'].includes(f.light)){for(let i=0;i<9;i++){const k=i*2.4,dx=Math.cos(k),dy=Math.sin(k);const yy=f.light==='dust'?-Math.abs(dy)*d*.5:dy*d;path(g,[[x+dx*d*.75,y+yy*.75],[x+dx*d,y+yy]],c,1.5)}}
  g.restore();
 }
 function symbol(x,y,i,k,color){
  if(i===0)circle(g,x,y,k,color,2);else if(i===1)path(g,[[x,y-k],[x+k,y+k*.75],[x-k,y+k*.75]],color,2,true);
  else path(g,[[x,y-k],[x+k,y],[x,y+k],[x-k,y]],color,2,true);
 }
 function draw(world,portrait){
  const {a,b,game,time}=world;g.setTransform(canvas.width/W,0,0,canvas.height/H,0,0);
  g.drawImage(base,0,0,W,H);g.lineCap='round';const ex=200,ey=466;
  // The emitter stays put when the character is dragged out of alignment.
  const beam=g.createLinearGradient(0,ey,0,a.y-65);beam.addColorStop(0,'rgba(142,181,254,.16)');beam.addColorStop(.8,'rgba(111,147,251,.014)');beam.addColorStop(1,'transparent');
  g.fillStyle=beam;g.beginPath();g.moveTo(ex,ey);g.lineTo(a.x-82,a.y-37);g.lineTo(a.x+82,a.y-37);g.closePath();g.fill();
  const light=(Math.sin(time*1.55)+1)*.5;for(const k of [-1,1])path(g,[[ex,ey],[a.x+k*(51+light*10),a.y+65-light*42]],'rgba(140,192,248,.18)',.8);
  ellipse(g,ex,ey+5,43,7,'#374359',1);ellipse(g,ex,ey+2,28,5,mint,.85);ellipse(g,ex,ey,12,2.9,'#a9dcff',1.6);
  if(time-lastSample>.025){lastSample=time;motion.push({x:a.x,y:a.y,t:time});if(b.phase!=='off')orb.push({x:b.x,y:b.y,t:time,phase:b.phase})}
  motion=motion.filter(z=>time-z.t<.27);orb=orb.filter(z=>time-z.t<.23);
  if(Math.hypot(a.vx,a.vy)>170&&motion.length>2){path(g,motion.map(z=>[z.x,z.y+105]),'rgba(198,170,255,.42)',2.2)}
  sk.globalCompositeOperation='copy';sk.drawImage(portrait,0,0,300,534);sk.globalCompositeOperation='destination-in';sk.drawImage(mask,0,0);
  g.save();g.translate(a.x,a.y);g.rotate(a.angle);g.globalCompositeOperation='screen';g.drawImage(skin,-92.5,-164.5,185,329);g.restore();
  if(game.mode==='hoops'){const x=game.hoopX;
   path(g,[[x-42,111],[x+42,111],[x+42,130]],'#8493b0',2);
   ellipse(g,x,135,32,6,amber,2.2);for(let j=-2;j<=2;j++)path(g,[[x+j*13,138],[x+j*9+4,157],[x+j*6,166]],'#a79a94',.9);
   path(g,[[x-20,157],[x+21,157]],'#a79a94',.8)}
  if(game.mode==='echo'){
   pads.forEach((p,i)=>{const lit=game.flash===i;circle(g,p.x,p.y,29,lit?'rgba('+rgb[i]+',.34)':'#121c2c');circle(g,p.x,p.y,29,colors[i],lit?2.6:1);
    if(lit)circle(g,p.x,p.y,34,colors[i],1);symbol(p.x,p.y,i,10,colors[i]);});
  }
  if(b.phase!=='off'){
   if(['out','return','loose','scored'].includes(b.phase))for(const q of orb){if(q.phase!==b.phase)continue;g.save();g.globalAlpha=Math.max(0,1-(time-q.t)/.23)*.37;circle(g,q.x,q.y,3.5,mint);g.restore()}
   const x=b.x,y=b.y,glow=g.createRadialGradient(x,y,.5,x,y,25);glow.addColorStop(0,'rgba(149,255,224,.65)');glow.addColorStop(.48,'rgba(99,243,211,.20)');glow.addColorStop(1,'transparent');g.fillStyle=glow;g.fillRect(x-25,y-25,50,50);
   const ball=g.createRadialGradient(x-4,y-5,1,x,y,11);ball.addColorStop(0,'#efffdf');ball.addColorStop(.38,'#94f9d0');ball.addColorStop(1,'#2e9e9a');circle(g,x,y,10.5,ball);ellipse(g,x,y,13.2,5.5,'#d6ffe3',.8);
   if(b.phase==='ready'){g.save();g.globalAlpha=.35;ellipse(g,x,y,18+3*Math.sin(time*3),18+3*Math.sin(time*3),mint,.85);g.restore()}
  }
  const finger=world.pointer;if(finger){const r=13+Math.min(1,(time-finger.t)*1.8)*7;g.save();g.globalAlpha=.63;circle(g,finger.x,finger.y,r,mint,.8);g.restore()}
  fx=fx.filter(f=>time-f.time<.95);for(const e of fx){
   if(e.event==='show_pattern'&&time-e.time<.41){const t=(time-e.time)/.41,idx=e.x<140?0:e.x>260?2:1;
    const x=(a.x-14)*(1-t)+e.x*t,y=(a.y+43)*(1-t)+e.y*t-37*Math.sin(Math.PI*t);star(g,x,y,4,colors[idx])}
   paintFx(e,time);
  }
 }
 return {draw,burst,reset};
}

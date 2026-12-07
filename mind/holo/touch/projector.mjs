// All art coordinates use the same 360 × 640 portrait space, including pointer input.
const W=360,H=640,TAU=2*Math.PI;
const mint='#7dffe3', butter='#ffd68d', lilac='#c1a2ff', pink='#ff9fbd';
const clip=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clip(x);return x*x*(3-2*x)};
const ramp=(x,a,b)=>ease((x-a)/(b-a));
const gate=(x,a,b,c,d)=>ramp(x,a,b)*(1-ramp(x,c,d));
const mix=(a,b,t)=>a+(b-a)*t;
function line(g,pts,color,width=1){
 g.beginPath();g.moveTo(...pts[0]);for(const p of pts.slice(1))g.lineTo(...p);
 g.strokeStyle=color;g.lineWidth=width;g.stroke();
}
function dot(g,x,y,r,color){
 g.fillStyle=color;g.beginPath();g.arc(x,y,r,0,TAU);g.fill();
}
function ring(g,x,y,r,color,width=1,from=0,to=TAU){
 g.beginPath();g.arc(x,y,Math.max(.1,r),from,to);g.strokeStyle=color;g.lineWidth=width;g.stroke();
}
function spark(g,x,y,k,color){
 g.fillStyle=color;g.beginPath();g.moveTo(x,y-k);g.lineTo(x+k*.23,y-k*.24);g.lineTo(x+k,y);g.lineTo(x+k*.23,y+k*.24);g.lineTo(x,y+k);g.lineTo(x-k*.23,y+k*.24);g.lineTo(x-k,y);g.lineTo(x-k*.23,y-k*.24);g.closePath();g.fill();
}
function heart(g,x,y,s,color){
 g.save();g.translate(x,y);g.scale(s,s);g.beginPath();g.moveTo(0,4);g.bezierCurveTo(-12,-3,-6,-9,0,-4);g.bezierCurveTo(6,-9,12,-3,0,4);g.fillStyle=color;g.fill();g.restore();
}
function pane(g,x,y,w,h,color){
 g.fillStyle='#0e1323';g.strokeStyle=color;g.lineWidth=1.5;g.beginPath();g.roundRect(x,y,w,h,6);g.fill();g.stroke();
}
function mono(g,str,x,y,size,color){
 g.font='600 '+size+'px monospace';g.textAlign='center';g.fillStyle=color;g.fillText(str,x,y);
}
function pop(g,x,y,age,color){
 if(age<0||age>21)return;
 g.save();g.globalAlpha*=1-age/22;
 for(let i=0;i<9;i++){const a=i*TAU/9+.23;const r=5+age*(1.3+(i%3)*.38);
 spark(g,x+Math.cos(a)*r,y+Math.sin(a)*r,Math.max(.8,4-age*.14),color)}
 g.restore();
}
function point(scene,f,a){
 const keys=scene[a];if(!keys?.length)return [180,340];
 for(let i=1;i<keys.length;i++){if(f<=keys[i][0]){const [fa,x,y]=keys[i-1],[fb,xx,yy]=keys[i],t=ramp(f,fa,fb);return [mix(x,xx,t),mix(y,yy,t)]}}
 return keys.at(-1).slice(1);
}
function thread(g,s,f,input){
 const [ax,ay]=point(s,f,'track'),u=gate(f,31,51,86,101);
 const held=input.down&&input.point, p=held?input.point:[ax,ay];
 const y=398, pull=held?1:u;let x=mix(183,p[0],pull);
 let ty=mix(y,p[1],pull);
 if(!held&&input.point&&input.released!=null&&f>=input.released){
  const age=f-input.released, spring=Math.cos(age*.38)*Math.exp(-age*.15);
  x+=(input.point[0]-x)*spring;ty+=(input.point[1]-ty)*spring;
 }
 else if(!held&&f>88)ty+=Math.sin((f-88)*.47)*Math.exp(-(f-88)*.085)*15;
 g.shadowBlur=7;g.shadowColor=mint;
 g.strokeStyle=mint;g.lineWidth=1.6;g.beginPath();g.moveTo(0,y);g.quadraticCurveTo(x*.55,y+4,x,ty);g.quadraticCurveTo(mix(x,360,.5),y-3,360,y);g.stroke();
 g.shadowBlur=0;spark(g,x,ty,3+4*pull,butter);
 for(let k=1;k<=3;k++){g.save();g.globalAlpha*=.22/k;line(g,[[0,y+4*k],[x,ty+4*k],[360,y+4*k]],mint,1);g.restore()}
}
function double(g,s,f,input,v){
 const t=gate(f,20,44,105,141),side=input.point?clip(input.point[0]/360,.18,.86):.84;
 const cx=mix(180,side*360,t),cy=mix(330,input.point?clip(input.point[1],103,510):143,t),w=mix(340,115,t),h=w*1.52;
 g.save();g.globalCompositeOperation='screen';g.globalAlpha*=t*.83;
 g.drawImage(input.echoFrame||v,cx-w/2,cy-h/2,w,h);
 g.restore();
 if(t>.25){g.save();g.globalAlpha*=t;line(g,[[cx-w*.43,cy+h*.52],[cx-w*.43+8,cy+h*.52+4],[cx+w*.36,cy+h*.52+4]],lilac,1.1);
 mono(g,'ECHO +'+(input.delay||8)+'f',cx,cy+h*.52+17,8,lilac);g.restore()}
}
function dust(g,s,f,input){
 let [x,y]=point(s,f,'track');const manual=input.tap;
 const kick=manual?manual.f:90;
 if(manual){x=manual.x;y=manual.y}
 const age=f-kick;
 if(age<0){const w=1+.16*Math.sin(f*.3);spark(g,x,y,6*w,butter);dot(g,x,y,1.8,'white');
 for(let i=1;i<4;i++)dot(g,x+2*i,y-3*i,.8,'#f9deba')}
 else if(age<22)pop(g,x,y,age,butter);
 else {const t=clip((age-22)/28);g.save();g.globalAlpha*=(1-t);g.translate(x-15*t,y-33*t);g.rotate(-t*.4);g.fillStyle=butter;g.fillRect(-2,-2,4,4);g.restore()}
}
function spinner(g,s,f,input){
 const x=184,y=98,bonus=input.taps||0;const solved=f>=Math.max(43,96-bonus*13);
 if(!solved){const r=16+Math.sin(f*.1)*2;
 for(let i=0;i<10;i++){const a=i*TAU/10+f*(.09+.02*bonus);g.save();g.globalAlpha*=.18+.82*i/9;ring(g,x,y,r,mint,3,a,a+.3);g.restore()}
 pane(g,x-42,y+28,84,20,'#667999');mono(g,'THINKING',x,y+42,10,'#ddedff');
 }else{spark(g,x,y,15+2*Math.sin(f*.1),butter);dot(g,x,y+21,1.5,butter);mono(g,'AHA!',x,y+42,12,butter);
 pop(g,x,y,f-Math.max(43,96-bonus*13),butter)}
}
function miniature(g,s,f,input,v){
 const a=gate(f,18,47,118,143),loc=input.point||[85,492],x=loc[0],y=loc[1],w=76*a,h=100*a;
 if(w<1)return;
 g.save();g.globalAlpha*=a;
 ring(g,x,y+2,w*.4,mint,1.3,0,Math.PI);
 g.globalCompositeOperation='screen';
 g.drawImage(input.echoFrame||v,x-w/2,y-h,w,h);
 g.globalCompositeOperation='source-over';
 for(let i=1;i<=4;i++){const k=i/5;g.save();g.globalAlpha*=.09;line(g,[[x,y+7],[x-w*.5+k*w,y-h*.86]],mint,.8);g.restore()}
 spark(g,x,y+7,4,mint);mono(g,'BACKUP 01',x,y+25,8,mint);
 if(f>66)heart(g,x+w*.38,y-h-3+3*Math.sin(f*.13),.7,pink);g.restore();
}
function tape(g,s,f,input){
 const left=49,y=516,w=262;const reversing=f>=100&&f<126;
 pane(g,left,y,w,39,reversing?lilac:mint);
 // Editorial palindrome. The timeline marker itself unwinds with the recorded sneeze.
 let t=f<100?f/100:f<126?1-(f-100)/26*.57:f<152?.43+(f-126)/26*.57:1;
 line(g,[[left+37,y+20],[left+w-18,y+20]],'#495978',2);
 for(let i=0;i<15;i++)line(g,[[left+38+i*14.5,y+17],[left+38+i*14.5,y+23]],'#596886',1);
 const p=left+37+t*(w-55);line(g,[[p,y+11],[p,y+29]],butter,3);
 mono(g,reversing?'◂◂':'▸',left+18,y+25,16,reversing?lilac:mint);
 mono(g,reversing?'UNDO SNEEZE':'SNEEZE HISTORY',180,y+56,9,reversing?lilac:mint);
}
function glass(g,s,f,input){
 const knocks=input.knocks||[];
 const pulses=[...s.beats.map(([at,x,y])=>({f:at,x,y,reply:false})),...knocks.flatMap(k=>[k,{...k,f:k.f+12,reply:true}])];
 for(const k of pulses){const age=f-k.f;if(age<0||age>33)continue;
  const life=1-age/34;g.save();g.globalAlpha*=life;
  for(let i=0;i<3;i++){const r=age*(1.45+i*.55)+3;ring(g,k.x,k.y,r,k.reply?butter:mint,2-i*.4)}
  if(k.reply)spark(g,k.x,k.y,4*life,butter);g.restore()}
}
function cat(g,s,f,input){
 const [px,py]=point(s,f,'track'),t=ramp(f,45,90),goal=input.point||[72,174];
 const x=mix(goal[0],px,t),y=mix(goal[1],py,t)+Math.sin(f*.13)*(1-t)*6;
 g.save();g.translate(x,y);g.rotate(-.10+.07*Math.sin(f*.12));
 g.fillStyle='#131925';g.strokeStyle=mint;g.lineWidth=1.8;g.lineJoin='round';
 const poly=pts=>{g.beginPath();g.moveTo(...pts[0]);for(const p of pts.slice(1))g.lineTo(...p);g.closePath();g.fill();g.stroke()};
 if(t<.42){poly([[-9,-13],[11,1],[2,3],[6,12],[2,14],[-3,5],[-8,10]])}
 else {poly([[-15,3],[-14,-15],[-5,-9],[6,-9],[14,-16],[15,4],[10,11],[-8,12]]);
 line(g,[[-8,0],[-6,2],[-4,0]],butter,1.4);line(g,[[4,0],[6,2],[8,0]],butter,1.4);
 line(g,[[-1,5],[1,5],[0,6]],pink,1);line(g,[[-10,5],[-20,3]],mint,1);line(g,[[10,5],[20,3]],mint,1);
 const pets=input.taps||0;heart(g,19, -19-3*Math.sin(f*.13),.47+.06*Math.min(pets,4),pink)}
 g.restore();
}
const effects={scan:thread,echo:double,pixel:dust,buffer:spinner,backup:miniature,undo:tape,glass,cursor:cat};
export function drawProjection(canvas,portrait,scene,frame,input={}){
 const g=canvas.getContext('2d',{alpha:false});g.save();g.setTransform(canvas.width/W,0,0,canvas.height/H,0,0);
 g.fillStyle='#07080b';g.fillRect(0,0,W,H);g.drawImage(portrait,0,0,W,H);
 const level=gate(frame,6,23,scene.frames-23,scene.frames-7);
 if(level>0){
  g.save();g.globalAlpha=level;g.lineCap='round';
  // Low-contrast raster and a travelling line keep the face readable.
  g.fillStyle='rgba(94,175,214,.035)';for(let y=frame%5;y<H;y+=5)g.fillRect(0,y,W,.65);
  const sweep=H-(frame*4.6%H);line(g,[[0,sweep],[W,sweep]],'rgba(130,226,255,.09)',.75);
  effects[scene.id](g,scene,frame,input,portrait);g.restore();
 }
 g.restore();
}

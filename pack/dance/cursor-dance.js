// Drives the same electrical limb renderer used by WickGamer's catch and drawing hands.
(function (global) {
  'use strict';
  const takes = global.WickDanceCaptures, phrases = global.WickDancePhrases;
  const clamp = (v, lo=0, hi=1) => Math.max(lo, Math.min(hi, v));
  const ease = x => (x=clamp(x), x*x*(3-2*x));
  let proportions = {armLength:1, legLength:1, armWidth:1, legWidth:1};
  function setProportions(settings) {
    for (const key of Object.keys(proportions)) {
      if (Number.isFinite(settings[key])) proportions[key]=clamp(settings[key], .65, 1.45);
    }
  }
  function read(key, seconds) {
    const t=takes[key], frame=clamp(seconds*t.fps,0,t.frames.length-1), idx=Math.floor(frame);
    const a=t.frames[idx], b=t.frames[Math.min(t.frames.length-1,idx+1)];
    return a.map((n,i)=>i<34?n+(b[i]-n)*(frame-idx):Number(a[i]===1 && (frame===idx || b[i]===1)));
  }
  function pack(v) {
    // A longer leg raises the emitter. The ankle stays in stage coordinates.
    return {v,x:v[0],y:1.8+(v[1]-1.8)*proportions.legLength,tilt:v[2],yaw:v[3],grow:1};
  }
  function atSource(key,seconds) {
    const legacy={grossman:['tom',5],stage:['tom',5],footwork:['out',.125]};
    if(legacy[key]){seconds-=legacy[key][1];key=legacy[key][0];}
    return pack(read(key,seconds));
  }
  function createRoutine({bars=4,seed=1,sequence}={}) {
    if(!Number.isInteger(bars)||bars<1)throw Error('Expected a positive bar count');
    if(sequence&&(!sequence.length||sequence.some(i=>!phrases[i])))throw Error('Unknown dance phrase');
    let state=seed>>>0;
    const rand=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);
    const plan=[],joins=[];
    function get(bar,u){const p=phrases[plan[bar]];return read(p.take,p.start+u*60/p.bpm);}
    for(let i=0;i<bars;i++){
      const recent=plan.slice(-5).map(j=>phrases[j].take);
      const options=phrases.map((_,j)=>j).filter(j=>!recent.includes(phrases[j].take));
      plan.push(sequence?sequence[i%sequence.length]:options[Math.floor(rand()*options.length)]);
      if(!i)continue;
      const prev=sampleBar(i-1,4), first=get(i,0);
      // Choose the loaded foot before the cut. Carry its existing floor point until the incoming foot lifts.
      const rank=(b,f)=>prev[34+f]*2+first[34+f]+prev[b+7]+first[b+7];
      const support=rank(4,0)>=rank(12,1)?0:1;
      const release=[0,0];
      for(let f=0;f<2;f++){
        const b=f===0?4:12;
        if(f!==support)continue;
        for(let u=0;u<4;u+=1/32){
          const p=get(i,u);
          if(p[b+7]<1.55 || (!p[34+f] && u>.22 && Math.abs(p[b+6]-first[b+6])>.13))break;
          release[f]=u;
        }
      }
      joins[i]={prev,first,support,release};
    }
    function sampleBar(i,u){
      const v=get(i,u);if(!i)return v;
      const {prev,first,support,release}=joins[i],w=ease(u/.45);
      for(let j=0;j<34;j++)if(![10,11,18,19].includes(j))v[j]=prev[j]+(v[j]-prev[j])*w;
      for(const [f,b] of [[0,4],[1,12]]){
        const j=b+6, ox=v[j],oy=v[j+1];
        if(f===support){
          const a=ease((u-release[f])/.46);
          v[j]=prev[j]+(ox-prev[j])*a;v[j+1]=prev[j+1]+(oy-prev[j+1])*a;
          if(a===0)v[34+f]=prev[34+f];
          if(a>0&&a<1&&Math.abs(ox-prev[j])>.12){v[j+1]-=.19*Math.sin(Math.PI*a);v[34+f]=0;}
        }else if(u<.6){
          const a=ease(u/.6);v[j]=prev[j]+(ox-prev[j])*a;v[j+1]=prev[j+1]+(oy-prev[j+1])*a;
          if(Math.abs(first[j]-prev[j])>.10)v[j+1]-=.30*Math.sin(Math.PI*a);
          v[34+f]=0;
        }
        v[b+4]+=.38*w*(v[j]-ox);v[b+5]+=.38*w*(v[j+1]-oy);
      }
      return v;
    }
    return {plan,bars,sample(beat,{kick=0,snare=0,energy=.65,reduced=false}={}){
      const b=clamp(beat,0,bars*4),i=Math.min(bars-1,Math.floor(b/4)),v=sampleBar(i,b-i*4);
      v[1]+=.07*clamp(kick);v[7]-=.12*clamp(snare);v[15]-=.12*clamp(snare);
      for(const j of [4,5,6,7,12,13,14,15])v[j]*=.88+.18*clamp(energy);
      if(reduced){
        const rest=[0,.1,0,0,-.46,0,-.72,.45,-.41,.94,-.53,1.8,.46,0,.72,.45,.41,.94,.53,1.8];
        for(let j=0;j<34;j++)v[j]=(rest[j]||0)+.28*(v[j]-(rest[j]||0));
      }
      return Object.assign(pack(v),{phrase:plan[i],bar:i,beat:b});
    }};
  }
  function drawLimbs(rig,c,p,x,y,unit,now,layer) {
    const v=p.v, arms=[],legs=[],S=proportions;
    const point=(xx,yy)=>({x:x+xx*unit,y:y+yy*unit});
    for(const [b,side,d] of [[4,-1,20],[12,1,25]]){
      const shoulderX=side*(.36-.09*Math.abs(v[32]))+.14*v[32];
      const shoulderY=-.39+side*.40*v[30];
      const hipX=side*(.20-.06*Math.abs(v[33]))+.23*v[33];
      const hipY=.07+side*.30*v[31];
      const arm=(i)=>{
        const horizontal=(v[i]-shoulderX)*S.armLength,down=v[i+1]+.18;
        const vertical=down*(down>0?.61:1)*S.armLength;
        // Compress a hanging arm into the cursor's proportions; preserve the sweep and overhead reach.
        const height=shoulderY+vertical;
        return point(shoulderX+horizontal,Math.min(height,1.66-p.y));
      };
      const wrist=arm(b+2), elbow=arm(b);
      const toe=point(v[b+6]-p.x,v[b+7]-p.y);
      // Shape the knee from the observed bend, interpolating between the actual hip and the locked ankle.
      const f=.5,dx=v[b+6]-v[0],dy=v[b+7]-v[1];
      const bendX=v[b+4]-v[0]-dx*f, bendY=v[b+5]-v[1]-dy*f;
      const knee=point(hipX*(1-f)+(v[b+6]-p.x)*f+bendX*S.legLength,
        hipY*(1-f)+(v[b+7]-p.y)*f+bendY*S.legLength);
      const style={kind:'elbow',bend:1,ratio:.48,seed:side+2,pose:'open',fs:1.1};
      const facing=Math.abs(v[d+4])>.20?Math.sign(v[d+4]):side;
      const roll=clamp((1.8-v[b+7])*.40,0,.72)*-side;
      const legWidth=(.56+.05*v[d+3])*S.legWidth;
      // arm2 draws the shoe's sole .77 stroke units below the endpoint. Compensate when thickness changes.
      const heel={x:toe.x,y:toe.y-.77*rig.k*legWidth};
      legs.push(()=>rig.arm2(c,point(hipX,hipY),heel,-side,0,now,{...style,joint:knee,foot:true,
        facing,footLength:.65+.60*Math.abs(v[d+4]),scale:legWidth,roll},1));
      arms.push(()=>{
        const open=clamp(.48+Math.abs(v[b+2])*.18+.17*v[d+1]);
        const tip=rig.arm2(c,point(shoulderX,shoulderY),wrist,-side,1-open,now,{...style,
          joint:elbow,scale:(.61+.09*v[d+2])*S.armWidth,fs:1.06+.12*v[d+1],roll:v[d]+.17*v[d+1]},1);
        if(tip)rig[side<0?'tipL':'tipR']=tip;
      });
    }
    c.save(); c.lineJoin='round';c.lineCap='round';
    if(layer==='arms'){c.globalCompositeOperation='source-over';const n=v[27]>v[22]?1:0;arms[1-n]();arms[n]();}
    else{const n=v[28]>v[23]?1:0;legs[1-n]();legs[n]();}
    c.restore();
  }
  global.WickCursorDance={phrases,atSource,createRoutine,drawLimbs,setProportions};
})(globalThis);

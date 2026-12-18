// Feed once per scheduled sixteenth. Read from the same AudioContext during paint.
(function(global){
  'use strict';
  class DeckDanceClock {
    constructor({bars=4,seed=1,energy=.65,sequence}={}) {
      this.routine=global.WickCursorDance.createRoutine({bars,seed,energy,sequence});
      this.limit=bars*16;
      this.count=0;
      this.events=[];
      this.endTime=Infinity;
    }
    step(time,stepIndex,secondsPerStep,lanes,mute={},gridEnd=time+secondsPerStep) {
      if(this.count===0 && stepIndex!==0 || this.count>=this.limit)return;
      const hit=id=>!!lanes[id] && lanes[id][stepIndex]>=0 && !mute[id];
      const active=Object.keys(lanes).filter(hit).length;
      this.events.push({time,phase:this.count/4,span:secondsPerStep,kick:hit('kick'),snare:hit('snare'),active});
      this.count++;
      if(this.count===this.limit)this.endTime=gridEnd;
    }
    sample(time,reduced=false) {
      if(!this.events.length||time<this.events[0].time||time>=this.endTime)return null;
      let i=this.events.length-1;
      while(i>=0&&this.events[i].time>time)i--;
      const e=this.events[i], next=this.events[i+1];
      const span=next?next.time-e.time:(i===this.limit-1?this.endTime-e.time:e.span);
      const f=Math.max(0,Math.min(1,(time-e.time)/span));
      let kick=0,snare=0,energy=0,weight=0;
      for(let j=i;j>=Math.max(0,i-7);j--){
        const item=this.events[j],age=Math.max(0,time-item.time);
        if(item.kick)kick=Math.max(kick,Math.exp(-age/.105));
        if(item.snare)snare=Math.max(snare,Math.exp(-age/.085));
        const w=1/(1+i-j);energy+=w*Math.min(1,item.active/3);weight+=w;
      }
      return this.routine.sample(e.phase+f/4,{kick,snare,energy:energy/weight,reduced});
    }
  }
  global.DeckDanceClock=DeckDanceClock;
})(globalThis);

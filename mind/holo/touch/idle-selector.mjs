// Matching rest poses let the player join short performances into a phrase.
export const intents = {
  waiting:   {settle: 52, listen: 15, watch: 13, fidget: 13, amusement: 6, play: 1},
  listening: {settle: 22, listen: 56, watch: 13, fidget: 3, amusement: 6},
  curious:   {listen: 20, watch: 52, fidget: 15, settle: 7, amusement: 6},
  playful:   {play: 34, amusement: 36, fidget: 17, watch: 8, settle: 5}
};
const follow = {
  settle: {listen: 2, watch: 1}, listen: {settle: 2, amusement: 1},
  watch: {listen: 1, amusement: 2, fidget: 1}, fidget: {settle: 2, amusement: 1},
  amusement: {settle: 2, play: 1}, play: {amusement: 2, settle: 1}
};
function weighted(entries, random) {
  let mark = random() * entries.reduce((n, [,w]) => n+w, 0);
  for (const [key, w] of entries) { mark -= w; if (mark < 0) return key; }
  return entries.at(-1)[0];
}
export function makeIdleSelector(clips, random=Math.random) {
  if (!clips.length) throw new Error('An idle collection needs at least one clip.');
  const history = [], counts = new Map();
  let previous, previousIntent, paired = false;
  return {
    next(intent='waiting') {
      const weights = intents[intent];
      if (!weights) throw new Error('Unknown idle intent: '+intent);
      const eligible = clips.filter(c => weights[c.family]);
      if (!eligible.length) throw new Error('No clips for '+intent);
      // Honor the longest possible recent-history window, even with a custom subset.
      let window = Math.min(6, eligible.length-1);
      let pool = eligible;
      while (window > 0) {
        pool = eligible.filter(c => !history.slice(-window).includes(c.id));
        if (pool.length) break;
        window--;
      }
      if (!pool.length) pool = eligible;
      const families = [...new Set(pool.map(c=>c.family))];
      const available = families.length>1 ? families.filter(f=>f!==previous?.family) : families;
      const canFollow = previous && !paired && previousIntent===intent;
      const candidates = canFollow ? available.filter(f=>follow[previous.family]?.[f]) : [];
      const join = candidates.length>0 && random() < (intent==='playful' ? .50 : .30);
      const options = join ? candidates : available;
      const family = weighted(options.map(f=>[f,join?follow[previous.family][f]:weights[f]]),random);
      const variants = pool.filter(c=>c.family===family);
      const least = Math.min(...variants.map(c=>counts.get(c.id)||0));
      const fresh = variants.filter(c=>(counts.get(c.id)||0)===least);
      const clip = fresh[Math.floor(random()*fresh.length)];
      counts.set(clip.id,least+1);
      history.push(clip.id); if (history.length>6) history.shift();
      const pause = previous && !join ? (intent==='playful' ? .30+random()*1.55 : .65+random()*2.85) : 0;
      previous=clip; previousIntent=intent; paired=join;
      return {clip, linked:join, pauseSeconds:pause, rate:Math.round((.94+random()*.12)*1000)/1000};
    },
    breakPhrase(){ previousIntent=undefined; paired=false; }
  };
}

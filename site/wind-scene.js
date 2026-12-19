// Wind Scene, native-sound player.js (4322d75c161139f4), with site controls.
// Speaker artwork from estmcmxci/site, src/components/Sound.astro.
(() => {
'use strict';
// Note patterns preserved from the user's existing arrangement.
// The original oscillator and impulse-response functions are from Soundscape.astro.
const BPM = 84, BAR = 4 * 60 / BPM;
const score = [
[
  "[f5 e5 c5 a4 d5@2 ~ d5]",
  "[c5 a4 f4 g4 a4@2 g4@2]",
  "[e4 f4 a4 c5 [g4,c5,e5]@2 f5@2]",
  "[[f4,g4,c5] ~ ~ e5]",
  "[f5 e5 c5 a4 d5@2 ~ d5]",
  "[c5 a4 f4 g4 a4@2 g4@2]",
  "[e4 f4 a4 c5 [g4,c5,e5] d5 [a4,c5] d5]",
  "[[g4,a4,d5] ~ d6 e6]",
  "[f6 e6 c6 a5 d6@2 ~ d6]",
  "[c6 a5 f5 g5 a5@2 g5@2]",
  "[e5 f5 a5 c6 e6@2 f6@2]",
  "[[f5,g5,c6]@3 e6]",
  "[f6 e6 c6 a5 d6@2 ~ d6]",
  "[c6 a5 f5 g5 a5@2 g5@2]",
  "[e5 f5 a5 c6 e6 d6 c6 d6]",
  "[[g5,a5,d6]@7 [f6,a6]]",
  "[[f6,a6]@2 [e6,g6] [d6,f6]]",
  "[[c6,e6]@2 [d6,f6] [e6,g6]]",
  "[[c6,e6]@3 [a5,c6]]",
  "[[a5@3 ~],[f5 e5 f5 [a5,c6]]]",
  "[[g5,bb5]@2 [a5,c6] [bb5,d6]]",
  "[[c6,e6]@2 [d6,f6] [e6,g6]]",
  "[e6,[c6 a5 g5 a5]]",
  "[c6,[eb5@2 f5@2 g5 a5 bb5 c6]]",
  "[[f6,a6]@2 [e6,g6] [d6,f6]]",
  "[[c6,e6]@2 [d6,f6] [e6,g6]]",
  "[[f6,a6]@2 [e6,g6] [d6,f6]]",
  "[[e6 d6 e6 f6],[a5@5 g5 a5 c6]]",
  "[[a6@2 g6 f6],a5]",
  "[[e6 d6 c#6 d6],b5]",
  "[e6,b5]",
  "[[c#6,e6]@2 d5 e5]"
],
[
  "[d3 a3 e4 d3 bb2 f3 c4 bb2]",
  "[a2 e3 c3 c4 f2 f3 e2 e3]",
  "[d2 a2 e3 d3 g2 d3@2 g3]",
  "[c3 g3 d4 f4 [c4,e4]@2 ~@2]",
  "[d3 a3 e4 d3 bb2 f3 c4 bb2]",
  "[a2 e3 c3 c4 f2 f3 e2 e3]",
  "[d2 a2 e3 d3 g2 g3 a2 a3]",
  "[d3 a3 e4 g4 [d4,f#4]@4]",
  "[[c4,d4,f4,c5] [bb3,d4,f4]]",
  "[[a3,e4,g4,a4] [bb3,c4,f4,bb4] [c4,f4,a4,c5] [a3,c#4,e4,g4]]",
  "[[d4,f4,a4,c5] [g3,c4,f4]]",
  "[[c4,g4],[f4 e4]]",
  "[[c4,d4,f4,c5] [bb3,d4,f4]]",
  "[[a3,e4,g4,a4] [bb3,c4,f4,bb4] [c4,f4,a4,c5] [a3,c#4,e4,g4]]",
  "[[d4,f4,a4,c5] [[c4,f4],[g3 a3]]]",
  "[[d4,a4],[g4 f#4]]",
  "[[bb3,d4] [bb3,d4] ~ [bb3,d4] [bb3,d4] [bb3,d4] ~ [bb3,d4]]",
  "[[bb3,c4] [bb3,c4] ~ [bb3,c4] [bb3,c4] [bb3,c4] ~ [bb3,c4]]",
  "[[a3,c4] [a3,c4] ~ [a3,c4] [a3,c4] [a3,c4] ~ [a3,c4]]",
  "[[d4,a4] [d4,a4] ~ [d4,a4] [d4,a4] [d4,a4] ~ [d4,a4]]",
  "[[g3,bb3] [g3,bb3] ~ [g3,bb3] [g3,bb3] [g3,bb3] ~ [g3,bb3]]",
  "[[c4,g4] [c4,g4] ~ [c4,g4] [c4,g4] [c4,g4] ~ [c4,g4]]",
  "[[f3,a3] [f3,a3] ~ [f3,a3] [f3,a3] [f3,a3] ~ [f3,a3]]",
  "[[f3,a3] [f3,a3] ~ [f3,a3] [f3,a3] [f3,a3] ~ [f3,a3]]",
  "[[bb3,d4] [bb3,d4] ~ [bb3,d4] [bb3,d4] [bb3,d4] ~ [bb3,d4]]",
  "[[bb3,c4] [bb3,c4] ~ [bb3,c4] [bb3,c4] [bb3,c4] ~ [bb3,c4]]",
  "[[b3,d4] [b3,d4] ~ [b3,d4] [b3,d4] [b3,d4] ~ [b3,d4]]",
  "[[b3,d4] [b3,d4] ~ [b3,d4] [b3,d4] [b3,d4] ~ [b3,d4]]",
  "[[g3,d4] [g3,d4] ~ [g3,d4] [g3,d4] [g3,d4] ~ [g3,d4]]",
  "[[g#3,d4] [g#3,d4] ~ [g#3,d4] [g#3,d4] [g#3,d4] ~ [g#3,d4]]",
  "[[a3,d4] [a3,d4] ~ [a3,d4] [a3,d4] [a3,d4] ~ [a3,d4]]",
  "[a3,c#4,e4]"
]
];
const OFFSETS = [-0.05, 0.05, 12.02, 11.98, 19, 24];
const RELDUR = [1, 1, 0.7, 0.7, 0.5, 0.4];
const PANS = [-1, 1, -1, 1, -0.5, 0.5];
const SCALE = 0.018;
const LOOKAHEAD = 0.6, SCHEDULE_MS = 120;
const FADE_IN = 5, FADE_OUT = 1.6;
let ctx, master, bus, timer, running = false, starting = false;
let cycleStart = 0, nextEvent = 0;
let output, muted = false, paused = false, stopping = false;
const mtof = n => 440 * 2 ** ((n - 69) / 12);
const makeIR = (context, seconds, decay) => {
    const rate = context.sampleRate;
    const len = Math.floor(rate * seconds);
    const buf = context.createBuffer(2, len, rate);
    for (let c = 0; c < 2; c += 1) {
      const d = buf.getChannelData(c);
      let last = 0;
      for (let i = 0; i < len; i += 1) {
        last = last * 0.78 + (Math.random() * 2 - 1) * 0.22;
        d[i] = last * Math.pow(1 - i / len, decay);
      }
    }
    return buf;
  };
const build = () => {
  const context = new AudioContext();
  ctx = context;
  master = context.createGain();
  master.gain.value = 0.0001;
  const hp = context.createBiquadFilter();
  hp.type = 'highpass';
  hp.frequency.value = 60;
  hp.Q.value = 0.7;
  const limiter = context.createDynamicsCompressor();
  limiter.threshold.value = -10;
  limiter.ratio.value = 12;
  limiter.attack.value = 0.004;
  limiter.release.value = 0.25;
  const conv = context.createConvolver();
  conv.buffer = makeIR(context, 2.8, 2.8);
  const wetLP = context.createBiquadFilter();
  wetLP.type = 'lowpass';
  wetLP.frequency.value = 3200;
  const wet = context.createGain();
  wet.gain.value = 0.42;
  bus = context.createGain();
  bus.connect(master);
  bus.connect(conv).connect(wetLP).connect(wet).connect(master);
  // A unity output stage allows true mute without altering the score or master fade.
  output = context.createGain();
  output.gain.value = silent() ? 0 : 1;
  master.connect(hp).connect(limiter).connect(output).connect(context.destination);
};
const playNote = (n, velIn, when, parts) => {
    const context = ctx;
    if (!context) return;
    const vel = velIn + Math.random() * 0.1; // one-sided, as the source
    const tilt = Math.pow(0.8, (n - 69) / 12); // low notes louder and longer
    const dur = 5 * tilt;
    const a1 = tilt * (0.5 + vel);
    const a2 = a1 * (0.1 + 0.7 * vel);
    const a3 = a2 * (0.1 + 0.5 * vel);
    const amps = [a1, a1, a2, a2, a3, a3 * 0.5];
     const count = Math.min(parts, OFFSETS.length);
    for (let i = 0; i < count; i += 1) {
      const amp = amps[i] * SCALE;
      if (amp < 0.0004) continue; // inaudible partial, do not spend a node
      const life = dur * RELDUR[i];
      const osc = context.createOscillator();
      const g = context.createGain();
      const pan = context.createStereoPanner();
      osc.type = 'sine';
      osc.frequency.value = mtof(n + OFFSETS[i]);
      pan.pan.value = PANS[i];
      g.gain.setValueAtTime(0.0001, when);
      g.gain.linearRampToValueAtTime(amp, when + 0.003);
      g.gain.exponentialRampToValueAtTime(amp * 0.001, when + life);
      osc.connect(g).connect(pan).connect(bus);
      osc.start(when);
      osc.stop(when + life + 0.05); // released to GC on its own
    }
  };
// Parse the existing score's nested sequences, chords, rests and duration weights.
function parseBar(s) {
  const tokens = s.match(/\[|\]|,|@\d+(?:\.\d+)?|[a-g](?:#|b)*-?\d+|~/gi) || [];
  if(tokens.join('') !== s.replace(/\s/g,'')) throw new Error('Unparsed notation: '+s);
  let i=0;
  function atom() {
    let token=tokens[i++], node;
    if(token === '[') {
      const voices=[[]];
      while(i<tokens.length && tokens[i]!==']') {
        if(tokens[i]===',') { i++; voices.push([]); }
        else voices[voices.length-1].push(atom());
      }
      if(tokens[i++]!==']') throw new Error('Unclosed group');
      node={voices, weight:1};
    } else {
      if(token==='~') node={note:null,weight:1};
      else if(/^[a-g][#b]*-?\d+$/i.test(token)) node={note:token,weight:1};
      else throw new Error('Unexpected token '+token);
    }
    if(tokens[i] && tokens[i][0]==='@') node.weight=Number(tokens[i++].slice(1));
    return node;
  }
  const node=atom();
  if(i!==tokens.length) throw new Error('Trailing token');
  return node;
}
function noteMidi(s) {
  const [,name,acc,octave]=/^([a-g])([#b]*)(-?\d+)$/i.exec(s);
  const base={c:0,d:2,e:4,f:5,g:7,a:9,b:11};
  return (Number(octave)+1)*12 + base[name.toLowerCase()] + [...acc].reduce((n,a)=>n+(a==='#'?1:-1),0);
}
function flatten(node,start,length,out) {
  if('note' in node) { if(node.note) out.push({note:noteMidi(node.note),offset:start,duration:length}); return; }
  for(const sequence of node.voices) {
    const total=sequence.reduce((s,n)=>s+n.weight,0);
    let at=start;
    for(const n of sequence) {
      const dur=length*n.weight/total;
      flatten(n,at,dur,out); at+=dur;
    }
  }
}
const events = score.flatMap((bars,hand)=>bars.flatMap((bar,idx)=>{
  const out=[]; flatten(parseBar(bar),0,BAR,out);
  return out.map(e=>({
    // Existing right-hand octave adjustment retained.
    note:e.note+(hand===0 && idx>=16 && (idx!==31 || e.offset<BAR/2)?-12:0),
    time:idx*BAR+e.offset,
    vel:hand===0?0.65:0.35
  }));
})).sort((a,b)=>a.time-b.time);
const total=score[0].length*BAR;

const get = id => document.getElementById('wind-'+id);
const button=get('button'), panel=get('panel'), play=get('play'), stopButton=get('stop');
const volume=get('volume'), controls=get('controls'), error=get('error');
let lastLevel=volume.value;
const silent=()=>muted||volume.valueAsNumber===0;
const targetVolume=()=>Math.max(.0001,volume.valueAsNumber/100);
function label(control,text) {
  control.setAttribute('aria-label',text);
  control.title=text;
}
function update() {
  const playing=running&&!paused;
  label(play,playing?'Pause':paused?'Resume':'Play');
  const expanded=!controls.inert;
  label(button,expanded?(silent()?'Unmute':'Mute'):'Wind Scene');
  if(!expanded) button.title=panel.getAttribute('aria-label')+(silent()?' · Muted':playing?' · Playing':paused?' · Paused':'');
  play.classList.toggle('playing',playing);
  button.classList.toggle('playing',playing);
  button.classList.toggle('silent',silent());
  volume.style.setProperty('--level',volume.value+'%');
  volume.setAttribute('aria-valuetext',volume.value+'%');
  stopButton.disabled=!running;
  play.setAttribute('aria-disabled',String(starting||stopping));
}
function tick() {
  if(!running||paused||ctx.state!=='running') return;
  const now=ctx.currentTime;
  // Skip stale events rather than playing a backlog after a stall.
  while(true) {
    if(nextEvent===events.length) {
      nextEvent=0; cycleStart+=total;
    }
    const e=events[nextEvent], when=cycleStart+e.time;
    if(when>now+LOOKAHEAD) break;
    if(when>=now-0.05) playNote(e.note,e.vel,Math.max(now,when+(Math.random()-.5)*.008),6);
    nextEvent++;
  }
}

function hold(param,t) {
  if(param.cancelAndHoldAtTime) param.cancelAndHoldAtTime(t);
  else {
    const value=param.value;
    param.cancelScheduledValues(t);
    param.setValueAtTime(value,t);
  }
}
function adjust(changeLevel) {
  update();
  if(!ctx||ctx.state==='closed') return;
  const t=ctx.currentTime;
  if(changeLevel&&running){
    hold(master.gain,t);
    master.gain.setTargetAtTime(targetVolume(),t,.08);
  }
  hold(output.gain,t);
  output.gain.linearRampToValueAtTime(silent()?0:1,t+.015);
}
volume.addEventListener('input',()=>{
  muted=false;
  if(volume.valueAsNumber>0) lastLevel=volume.value;
  adjust(true);
});
function toggleMute(){
  const restore=volume.valueAsNumber===0;
  muted=!silent();
  if(restore) volume.value=lastLevel;
  adjust(restore);
}

function schedule() {
  clearInterval(timer);
  if(running&&!paused&&!document.hidden) {
    tick();
    timer=setInterval(tick,SCHEDULE_MS);
  }
}
async function release(){
  running=paused=false;
  clearInterval(timer);
  const c=ctx;
  ctx=master=bus=output=null;
  if(c&&c.state!=='closed') await c.close().catch(()=>{});
}
async function toggle(){
  if(starting||stopping) return;
  error.textContent='';
  starting=true;
  update();
  try {
    if(!running){
      build();
      await ctx.resume();
      running=true;
      cycleStart=ctx.currentTime+0.15; nextEvent=0;
      master.gain.exponentialRampToValueAtTime(targetVolume(),ctx.currentTime+FADE_IN);
    }else if(paused){
      await ctx.resume();
      paused=false;
    }else{
      await ctx.suspend();
      paused=true;
    }
    if(document.hidden&&!paused) await ctx.suspend();
    schedule();
  } catch {
    await release();
    error.textContent='Audio unavailable. Press Play to retry.';
  } finally {
    starting=false;
    update();
  }
}
async function stop(){
  if(!running||starting||stopping) return;
  stopping=true;
  running=false;
  clearInterval(timer);
  if(document.activeElement===stopButton) play.focus({preventScroll:true});
  update();
  try {
    if(ctx.state==='running'&&!paused){
      const t=ctx.currentTime;
      hold(master.gain,t);
      master.gain.exponentialRampToValueAtTime(.0001,t+FADE_OUT);
      await new Promise(resolve=>setTimeout(resolve,FADE_OUT*1000+100));
    }
  } finally {
    await release();
    stopping=false;
    update();
  }
}
play.addEventListener('click',toggle);
stopButton.addEventListener('click',stop);
document.addEventListener('visibilitychange',()=>{
  if(!ctx||!running||paused||starting) return;
  const c=ctx;
  clearInterval(timer);
  (document.hidden?c.suspend():c.resume()).then(()=>{
    if(ctx===c) schedule();
  }).catch(()=>{
    if(ctx===c&&running){paused=true;update();}
  });
});

// The speaker stays at the right edge as the transport slides into view.
function expand(open,restore=false){
  if(panel.classList.contains('open')===open) return;
  controls.inert=!open;
  panel.classList.toggle('open',open);
  if(open) button.removeAttribute('aria-expanded');
  else button.setAttribute('aria-expanded','false');
  update();
  if(open) play.focus({preventScroll:true});
  else if(restore) button.focus({preventScroll:true});
}
button.addEventListener('click',()=>{
  if(controls.inert) expand(true);
  else toggleMute();
});
function outside(e){
  if(!controls.inert&&!panel.contains(e.target)) expand(false);
}
document.addEventListener('pointerdown',outside,true);
document.addEventListener('focusin',outside);
panel.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&!controls.inert){
    e.preventDefault();e.stopPropagation();expand(false,true);
  }
  if(e.key.startsWith('Arrow')||e.key==='Home'||e.key==='End') e.stopPropagation();
});
window.addEventListener('hashchange',()=>expand(false));
update();
})();

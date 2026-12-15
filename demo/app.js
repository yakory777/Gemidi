'use strict';
const $ = id => document.getElementById(id);
const ids=['freq','osc2','detune','cutoff','q','rate','depth','attack','decay','sustain','release'];
const units={freq:'Гц',osc2:'',detune:'центов',cutoff:'Гц',q:'',rate:'Гц',depth:'центов',attack:'с',decay:'с',sustain:'',release:'с'};
const value=id=>Number($(id).value);
let ctx=null,nodes=null,held=false,envPlan=null,raf=0;
function showValues(){ids.forEach(id=>$(id+'-out').value=`${value(id)} ${units[id]}`);}
function currentEnv(t){
  if(!envPlan)return 0;
  const p=envPlan,dt=Math.max(0,t-p.t);
  if(p.releasing)return Math.max(0,p.start*(1-dt/p.r));
  if(dt<p.a)return p.start+(1-p.start)*dt/p.a;
  if(dt<p.a+p.d)return 1+(p.s-1)*(dt-p.a)/p.d;
  return p.s;
}
function update(){
  showValues();if(!nodes)return;
  const t=ctx.currentTime;
  nodes.o1.type=nodes.o2.type=$('wave').value;
  nodes.o1.frequency.setTargetAtTime(value('freq'),t,.02);
  nodes.o2.frequency.setTargetAtTime(value('freq'),t,.02);
  nodes.o2.detune.setTargetAtTime(value('detune'),t,.02);
  const level=value('osc2');
  nodes.g1.gain.setTargetAtTime(1/(1+level),t,.02);
  nodes.g2.gain.setTargetAtTime(level/(1+level),t,.02);
  nodes.filter.frequency.setTargetAtTime(value('cutoff'),t,.02);
  nodes.filter.Q.setTargetAtTime(value('q'),t,.02);
  nodes.lfo.frequency.setTargetAtTime(value('rate'),t,.02);
  nodes.lfoDepth.gain.setTargetAtTime(value('depth'),t,.02);
}
async function start(){
  if(ctx){await ctx.resume();return;}
  const Ctx=window.AudioContext||window.webkitAudioContext;
  if(!Ctx)throw new Error('В этом браузере нет Web Audio.');
  ctx=new Ctx();await ctx.resume();
  const o1=ctx.createOscillator(),o2=ctx.createOscillator(),g1=ctx.createGain(),g2=ctx.createGain();
  const filter=ctx.createBiquadFilter();filter.type='lowpass';
  const env=ctx.createGain();env.gain.value=0;
  const master=ctx.createGain();master.gain.value=.08;
  const analyser=ctx.createAnalyser();analyser.fftSize=2048;
  const lfo=ctx.createOscillator(),lfoDepth=ctx.createGain();
  o1.connect(g1);o2.connect(g2);g1.connect(filter);g2.connect(filter);
  filter.connect(env);env.connect(master);master.connect(analyser);analyser.connect(ctx.destination);
  lfo.connect(lfoDepth);lfoDepth.connect(o1.detune);lfoDepth.connect(o2.detune);
  nodes={o1,o2,g1,g2,filter,env,master,analyser,lfo,lfoDepth};
  update();o1.start();o2.start();lfo.start();
  $('start').disabled=true;$('mute').disabled=false;$('gate').disabled=false;
  $('status').textContent='Готово. Удерживай GATE, чтобы услышать звук.';
  draw();
}
function gate(on){
  if(!nodes||held===on)return;
  const t=ctx.currentTime,startLevel=currentEnv(t),param=nodes.env.gain;
  param.cancelScheduledValues(t);param.setValueAtTime(startLevel,t);
  held=on;$('gate').classList.toggle('active',on);
  if(on){
    envPlan={t,start:startLevel,a:value('attack'),d:value('decay'),s:value('sustain'),r:value('release'),releasing:false};
    param.linearRampToValueAtTime(1,t+envPlan.a);
    param.linearRampToValueAtTime(envPlan.s,t+envPlan.a+envPlan.d);
  }else{
    envPlan={t,start:startLevel,r:value('release'),releasing:true};
    param.linearRampToValueAtTime(0,t+envPlan.r);
  }
}
async function stop(){
  gate(false);if(!ctx)return;
  nodes.master.gain.setValueAtTime(0,ctx.currentTime);
  cancelAnimationFrame(raf);await ctx.close();ctx=null;nodes=null;envPlan=null;held=false;
  $('start').disabled=false;$('mute').disabled=true;$('gate').disabled=true;
  $('gate').classList.remove('active');$('status').textContent='Звук выключен.';
}
function draw(){
  if(!nodes)return;
  const canvas=$('scope'),c=canvas.getContext('2d'),buf=new Float32Array(nodes.analyser.fftSize);
  nodes.analyser.getFloatTimeDomainData(buf);c.clearRect(0,0,canvas.width,canvas.height);
  c.strokeStyle='#283b42';c.lineWidth=1;
  for(let x=0;x<canvas.width;x+=50){c.beginPath();c.moveTo(x,0);c.lineTo(x,canvas.height);c.stroke();}
  for(let y=0;y<canvas.height;y+=44){c.beginPath();c.moveTo(0,y);c.lineTo(canvas.width,y);c.stroke();}
  c.strokeStyle='#9ff2b0';c.lineWidth=2;c.beginPath();
  for(let i=0;i<buf.length;i++){
    const x=i/(buf.length-1)*canvas.width,y=canvas.height/2-buf[i]*canvas.height*4;
    if(i===0)c.moveTo(x,y);else c.lineTo(x,y);
  }c.stroke();raf=requestAnimationFrame(draw);
}
ids.forEach(id=>$(id).addEventListener('input',update));$('wave').addEventListener('change',update);
$('start').addEventListener('click',()=>start().catch(e=>{$('status').textContent=e.message;stop();}));
$('mute').addEventListener('click',stop);
$('gate').addEventListener('pointerdown',e=>{e.preventDefault();$('gate').setPointerCapture(e.pointerId);gate(true);});
$('gate').addEventListener('pointerup',()=>gate(false));$('gate').addEventListener('pointercancel',()=>gate(false));
$('gate').addEventListener('keydown',e=>{if(e.code==='Space'||e.code==='Enter'){e.preventDefault();gate(true);}});
$('gate').addEventListener('keyup',e=>{if(e.code==='Space'||e.code==='Enter'){e.preventDefault();gate(false);}});
window.addEventListener('keydown',e=>{if(e.code==='Space'&&!e.repeat&&!['INPUT','SELECT','BUTTON'].includes(e.target.tagName)){e.preventDefault();gate(true);}});
window.addEventListener('keyup',e=>{if(e.code==='Space')gate(false);});window.addEventListener('blur',()=>gate(false));
document.addEventListener('visibilitychange',()=>{if(document.hidden)gate(false);});showValues();

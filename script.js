(()=>{
const d=document,root=d.documentElement,RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
root.classList.add('js');
const $=(s,c=d)=>c.querySelector(s),$$=(s,c=d)=>[...c.querySelectorAll(s)];
/* intro: once per session */
const intro=$('#intro');
if(intro&&!RM){let seen=false;try{seen=sessionStorage.getItem('tmm-intro')}catch(e){}
 if(!seen){intro.hidden=false;const done=()=>{intro.hidden=true;try{sessionStorage.setItem('tmm-intro','1')}catch(e){}};
  intro.addEventListener('click',done);d.addEventListener('keydown',e=>{if(e.key==='Escape')done()},{once:true});setTimeout(done,2500)}}
/* menu */
const menu=$('.menu'),nav=$('#nav');
if(menu){menu.addEventListener('click',()=>{const o=menu.getAttribute('aria-expanded')!=='true';menu.setAttribute('aria-expanded',o);nav.classList.toggle('open',o);d.body.style.overflow=o?'hidden':''});
 $$('#nav a').forEach(a=>a.addEventListener('click',()=>{menu.setAttribute('aria-expanded','false');nav.classList.remove('open');d.body.style.overflow=''}))}
/* reveal */
const rv=$$('.reveal');
if('IntersectionObserver' in window&&!RM){const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('on');io.unobserve(e.target)}}),{rootMargin:'0px 0px -6% 0px'});rv.forEach(el=>io.observe(el))}else rv.forEach(el=>el.classList.add('on'));
/* count up */
$$('[data-count]').forEach(el=>{const t=parseFloat(el.dataset.count),dec=(el.dataset.count.split('.')[1]||'').length;if(RM)return;
 const io=new IntersectionObserver(es=>{if(!es[0].isIntersecting)return;io.disconnect();const t0=performance.now();
  const step=n=>{const k=Math.min(1,(n-t0)/1200),v=t*(1-Math.pow(1-k,3));el.textContent=v.toFixed(dec);if(k<1)requestAnimationFrame(step);else el.textContent=el.dataset.count};el.textContent=(0).toFixed(dec);requestAnimationFrame(step)});io.observe(el)});
/* van-side cargo door slideshow */
const van=$('.van-side');
if(van){const bay=$('.bay',van),sl=$$('.bay-slide',van),dots=$$('.bay-dot',van),tags=JSON.parse(van.dataset.tags),
 n=$('.bt-n',van),tt=$('.bt-t',van),tc=$('.bt-c',van),pb=$('.bay-pause',van);let i=0,busy=false,paused=RM,timer;
 const show=j=>{j=(j+sl.length)%sl.length;if(j===i||busy)return;busy=true;
  const swap=()=>{sl[i].classList.remove('on');dots[i].classList.remove('on');i=j;sl[i].classList.add('on');dots[i].classList.add('on');n.textContent=String(i+1).padStart(2,'0');tt.textContent=tags[i][0];tc.textContent=tags[i][1]};
  if(RM){swap();busy=false;return}
  bay.classList.add('shut');setTimeout(()=>{swap();setTimeout(()=>{bay.classList.remove('shut');setTimeout(()=>busy=false,850)},260)},860)};
 const loop=()=>{clearInterval(timer);if(!paused)timer=setInterval(()=>{if(!d.hidden)show(i+1)},5600)};
 van.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  if(b.dataset.act==='next')show(i+1);else if(b.dataset.act==='prev')show(i-1);else if(b.classList.contains('bay-dot'))show(+b.dataset.i);
  else if(b===pb){paused=!paused;pb.setAttribute('aria-pressed',paused);pb.setAttribute('aria-label',paused?'Play slideshow':'Pause slideshow');pb.textContent=paused?'▶':'❚❚'}loop()});
 van.addEventListener('mouseenter',()=>clearInterval(timer));van.addEventListener('mouseleave',loop);loop()}
/* tool chest drawers */
$$('[data-chest]').forEach(ch=>{const pulls=$$('.dr-pull',ch);
 const set=(b,o)=>{b.setAttribute('aria-expanded',o);b.closest('.drawer').classList.toggle('open',o);$('#'+b.getAttribute('aria-controls')).hidden=!o};
 pulls.forEach((b,k)=>{b.addEventListener('click',()=>{const o=b.getAttribute('aria-expanded')!=='true';pulls.forEach(p=>p!==b&&set(p,false));set(b,o)});
  b.addEventListener('keydown',e=>{let t=null;if(e.key==='ArrowDown')t=pulls[(k+1)%pulls.length];else if(e.key==='ArrowUp')t=pulls[(k-1+pulls.length)%pulls.length];else if(e.key==='Home')t=pulls[0];else if(e.key==='End')t=pulls[pulls.length-1];if(t){e.preventDefault();t.focus()}})})});
/* clipboard */
$$('[data-clip]').forEach(c=>{const ch=$$('.cb-chk',c),cnt=$('.clip-count',c),m=$('.clip-meter',c);
 const up=()=>{const k=ch.filter(x=>x.checked).length;cnt.textContent=k+' / '+ch.length+' checked';m.style.setProperty('--p',(k/ch.length*100)+'%')};ch.forEach(x=>x.addEventListener('change',up))});
/* work order */
const wo=$('[data-wo]');
if(wo){const pv=$('[data-wo-preview]',wo),a=$('[data-wo-sms]',wo),chips=$$('.chip',wo);
 const build=()=>{const w=wo.where.value.trim(),c=wo.car.value.trim(),n=wo.note.value.trim(),p=chips.filter(x=>x.getAttribute('aria-pressed')==='true').map(x=>x.textContent);
  let t='Hi Tevin, I need a mobile mechanic.';if(w)t+='\nCar is at: '+w;if(c)t+='\nVehicle: '+c;if(p.length)t+='\nProblem: '+p.join(', ');if(n)t+='\nNotes: '+n;
  pv.textContent=t;a.href='sms:+19046217077?&body='+encodeURIComponent(t)};
 chips.forEach(x=>x.addEventListener('click',()=>{x.setAttribute('aria-pressed',x.getAttribute('aria-pressed')!=='true');build()}));wo.addEventListener('input',build)}
/* scroll: torque needle + how-road van */
const tq=$('.torque'),how=$('.how');let raf=0;
const onS=()=>{raf=0;const H=root.scrollHeight-innerHeight,p=H>0?scrollY/H:0;
 if(tq){tq.style.setProperty('--p',p.toFixed(3));$('.tq-needle span',tq).textContent=Math.round(p*100)}
 if(how&&!RM){const r=how.getBoundingClientRect(),q=Math.min(1,Math.max(0,(innerHeight-r.top)/(innerHeight+r.height)));how.style.setProperty('--p',q.toFixed(3))}};
addEventListener('scroll',()=>{if(!raf)raf=requestAnimationFrame(onS)},{passive:true});onS();
/* horn easter egg */
const horn=$('.horn');let hits=0,ht;
if(horn)horn.addEventListener('click',()=>{hits++;clearTimeout(ht);ht=setTimeout(()=>hits=0,900);if(hits<3)return;hits=0;
 try{const A=new(window.AudioContext||window.webkitAudioContext)(),g=A.createGain();g.gain.value=.08;g.connect(A.destination);[392,494].forEach(f=>{const o=A.createOscillator();o.type='square';o.frequency.value=f;o.connect(g);o.start();o.stop(A.currentTime+.45)})}catch(e){}
 const v=$('.ftr-van');if(v&&!RM){v.classList.remove('go');void v.offsetWidth;v.classList.add('go')}});
})();

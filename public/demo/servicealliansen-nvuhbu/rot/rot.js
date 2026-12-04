
document.querySelectorAll('.mode button').forEach(b=>b.addEventListener('click',()=>{
 document.querySelectorAll('.mode button').forEach(x=>x.setAttribute('aria-pressed',x===b));
 document.querySelectorAll('[data-jan]').forEach(el=>el.textContent=el.dataset[b.dataset.m]);
}));
if(new URLSearchParams(location.search).get('m')==='mar')document.querySelector('[data-m=mar]').click();
document.querySelectorAll('.sw').forEach(b=>b.addEventListener('click',()=>{
 document.documentElement.style.setProperty('--wall',b.dataset.c);
 document.querySelectorAll('.sw').forEach(x=>x.setAttribute('aria-pressed',x===b));
}));
const fl=document.getElementById('fl');
if(fl){const secs=[...document.querySelectorAll('main section')];
 const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)fl.textContent=secs.indexOf(e.target)+1;}),{rootMargin:'-45% 0px -50% 0px'});
 secs.forEach(s=>io.observe(s));}
const f=document.querySelector('form');if(f&&!document.getElementById('rot-form'))f.addEventListener('submit',e=>{e.preventDefault();f.querySelector('.ok').hidden=false;});

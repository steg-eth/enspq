(()=>{
const NAVEL=document.getElementById('nav'),LT=document.getElementById('ltree'),MT=document.getElementById('lmtog'),LM=document.getElementById('lmain'),SC=LM.querySelector('.ledger');
const shutF=x=>LM.querySelectorAll('.fold[aria-expanded=true]').forEach(b=>{if(b!==x){b.setAttribute('aria-expanded','false');b.nextElementSibling.hidden=true}});
const setX=(b,o)=>{b.setAttribute('aria-expanded',o);b.closest('tr').classList.toggle('op',o);document.getElementById(b.getAttribute('aria-controls')).hidden=!o};
const Q=document.getElementById('q'),SRCH=document.getElementById('srch'),SRB=document.getElementById('srb'),LNONE=document.getElementById('lnone'),TOP=document.querySelector('.top');
const isL=()=>document.documentElement.dataset.view==='ledger';
let saved=null;
const xpOf=r=>{const x=r.nextElementSibling;return x&&x.classList.contains('xp')?x:null};
const restore=()=>{if(!saved){LNONE.hidden=true;return}
 const cur=(LT.querySelector('.lvb[aria-current=true]')||{dataset:{}}).dataset.id;
 saved.forEach(([t,c,o])=>{t.classList.toggle('c',c);t.classList.toggle('open',o);const gb=t.querySelector('.gb');if(gb)gb.setAttribute('aria-expanded',!c);
  t.querySelectorAll('tr[data-p]').forEach(r=>{r.hidden=false;const x=xpOf(r);if(x)x.hidden=!r.classList.contains('op')});
  const mr=t.querySelector('tr.mr');if(mr)mr.hidden=false;t.hidden=t.dataset.lv!==cur});
 saved=null;LNONE.hidden=true};
const filter=v=>{const w=v.trim().toLowerCase().split(/\s+/).filter(Boolean);if(!w.length){restore();return}
 if(!saved)saved=[...LM.querySelectorAll('tbody.grp')].map(t=>[t,t.classList.contains('c'),t.classList.contains('open')]);
 shutF(null);let n=0;
 LM.querySelectorAll('tbody.grp').forEach(t=>{let any=0;t.classList.remove('c');t.classList.add('open');
  t.querySelectorAll('tr[data-p]').forEach(r=>{const hit=w.every(x=>r.dataset.p.toLowerCase().includes(x));r.hidden=!hit;const x=xpOf(r);if(x)x.hidden=!hit||!r.classList.contains('op');if(hit){any++;n++}});
  const mr=t.querySelector('tr.mr');if(mr)mr.hidden=true;t.hidden=!any;const gb=t.querySelector('.gb');if(gb)gb.setAttribute('aria-expanded','true')});
 LNONE.hidden=n>0;SC.scrollTop=0};
const openL=()=>{SRCH.hidden=false;SRB.setAttribute('aria-expanded','true');Q.focus()};
const closeL=()=>{Q.value='';filter('');SRCH.hidden=true;SRB.setAttribute('aria-expanded','false');SRB.focus()};
/* in the ledger view these capture listeners run first and keep the atlas search handlers out of it */
SRCH.addEventListener('input',e=>{if(!isL())return;e.stopPropagation();filter(Q.value)},true);
SRCH.addEventListener('keydown',e=>{
 if(!isL())return;
 e.stopPropagation();
 if(e.isComposing)return;
 if(e.key==='Escape'){e.preventDefault();closeL();return}
 if(e.key!=='Enter'||!Q.value.trim()||e.metaKey||e.ctrlKey||e.altKey||e.shiftKey)return;
 e.preventDefault();
 const row=LM.querySelector('tbody.grp:not([hidden]) tr[data-p]:not([hidden])');
 if(!row)return;
 const group=row.closest('tbody');
 group.classList.remove('c');
 group.querySelector('.gb').setAttribute('aria-expanded','true');
 const details=row.querySelector('.xb');
 if(details)setX(details,true);
 // Archived files without a card have a source link but no detail row.
 const target=details||row.querySelector('.fc a');
 target?.focus({preventScroll:true});
 row.scrollIntoView({block:'center',inline:'nearest'});
},true);
TOP.addEventListener('click',e=>{if(!isL()||!e.target.closest('#srb'))return;e.stopPropagation();SRCH.hidden?openL():closeL()},true);
window.onViewChange=v=>{restore();if(v==='atlas'&&(Q.value||NAVEL.classList.contains('searching'))){Q.value='';Q.dispatchEvent(new Event('input',{bubbles:true}))}else Q.value='';SRCH.hidden=true;SRB.setAttribute('aria-expanded','false')};
const closeMap=()=>{NAVEL.classList.remove('open');MT.setAttribute('aria-expanded','false')};
MT.addEventListener('click',()=>{const o=NAVEL.classList.toggle('open');MT.setAttribute('aria-expanded',o)});
const show=id=>{if(saved){Q.value='';restore()}shutF(null);
 LT.querySelectorAll('.lvb').forEach(b=>{const on=b.dataset.id===id;on?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current');if(on)MT.textContent=b.textContent});
 LM.querySelectorAll('tbody.grp').forEach(g=>g.hidden=g.dataset.lv!==id);SC.scrollTop=0};
LT.addEventListener('click',e=>{const lv=e.target.closest('.lvb');if(lv){e.stopPropagation();show(lv.dataset.id);closeMap()}});
window.addEventListener('keydown',e=>{
 if(!isL()||e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||!['ArrowLeft','ArrowRight'].includes(e.key))return;
 const ae=document.activeElement;
 if(ae.isContentEditable||ae.matches('input,textarea,select'))return;
 const current=LT.querySelector('.lvb[aria-current=true]');
 const next=e.key==='ArrowRight'?current?.nextElementSibling:current?.previousElementSibling;
 if(!next?.matches('.lvb'))return;
 e.preventDefault();
 const moveFocus=LT.contains(ae)||LM.contains(ae);
 show(next.dataset.id);
 if(moveFocus)(next.getClientRects().length?next:MT).focus({preventScroll:true});
});
LM.addEventListener('click',e=>{
 e.stopPropagation();
 const gb=e.target.closest('.gb');if(gb){shutF(null);const c=gb.closest('tbody').classList.toggle('c');gb.setAttribute('aria-expanded',!c);return}
 const xb=e.target.closest('.xb');if(xb){shutF(null);setX(xb,xb.getAttribute('aria-expanded')!=='true');return}
 const m=e.target.closest('.more');
 if(m){const tb=m.closest('tbody');const o=tb.classList.toggle('open');m.setAttribute('aria-expanded',o);m.textContent=o?m.dataset.less:m.dataset.more;if(!o)tb.querySelectorAll('tr.x .xb[aria-expanded=true]').forEach(b=>setX(b,false));return}
 const b=e.target.closest('.fold');shutF(b);if(!b)return;
 const o=b.getAttribute('aria-expanded')==='true';b.setAttribute('aria-expanded',!o);const f=b.nextElementSibling;f.hidden=o;
 if(!o){const r=b.getBoundingClientRect();f.style.top=(r.bottom+8)+'px';const w=document.documentElement.clientWidth;if(r.left+360>w){f.style.left='';f.style.right=Math.max(8,w-r.right)+'px'}else{f.style.right='';f.style.left=r.left+'px'}}
});
document.addEventListener('click',e=>{if(!LM.contains(e.target))shutF(null)});
document.addEventListener('keydown',e=>{
 if(e.key!=='Escape'||!isL())return;
 if(!SRCH.hidden&&!LM.querySelector('.fold[aria-expanded=true]'))closeL();
 shutF(null);closeMap();
});
LM.addEventListener('scroll',()=>shutF(null),{passive:true,capture:true});
})()

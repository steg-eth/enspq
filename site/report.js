(()=>{
const RM=document.getElementById('rmain'),P=[...RM.querySelectorAll(':scope>.pg')],N=document.getElementById('nav'),MT=document.getElementById('rmtog');
const TOP=[...document.querySelectorAll('#rtree .rail>li>a')];let cur=0;
const skip=document.querySelector('a.skip');
const baseSkip=skip.textContent,baseHref=skip.getAttribute('href'),baseNav=N.getAttribute('aria-label');
const cycle=document.getElementById('view-cycle');
const views=[...document.querySelectorAll('.views.vd a[data-view]')];
function nextView(v){
 return views[(views.findIndex(a=>a.dataset.view===v)+1)%views.length];
}
cycle.addEventListener('click',()=>{
 const current=document.documentElement.dataset.view;
 if(current==='report')stampReturn();
 const destination=nextView(current);
 destination.click();
 // Keep the switch tappable while the square changes color.
 window.setView(destination.dataset.view,true);
});
function markView(v) {
 const active=views.find(a=>a.dataset.view===v);
 const label=active.getAttribute('aria-label')+'. Switch to '+nextView(v).getAttribute('aria-label');
 cycle.setAttribute('aria-label',label);
 cycle.title=label;
 const report=v==='report';
 N.setAttribute('aria-label',report?'Report sections':baseNav);
 skip.textContent=report?'Skip to report content':baseSkip;
 skip.setAttribute('href',report?'#rmain':baseHref);
 if(!report)N.classList.remove('report-narrow');
}
markView(document.documentElement.dataset.view);
window.addEventListener('keydown',e=>{
 if(!e.altKey&&!e.metaKey&&!e.ctrlKey)RM.classList.add('by-key');
},true);
window.addEventListener('pointerdown',()=>RM.classList.remove('by-key'),true);

const closeMenu=()=>{N.classList.remove('open');MT.setAttribute('aria-expanded','false')};
const rnav=()=>{
 if(document.documentElement.dataset.view!=='report')return;
 const above=getComputedStyle(N).position==='sticky' && N.getBoundingClientRect().width>innerWidth*.6;
 N.classList.toggle('report-narrow',above && N.clientWidth<16*parseFloat(getComputedStyle(document.documentElement).fontSize));
 const height=above?Math.ceil(N.getBoundingClientRect().height):0;
 document.documentElement.style.setProperty('--rnav',height+'px');
 RM.style.setProperty('--top',above?height+12+'px':'0px');
};
const focusTarget=el=>{
 if(!el)return;
 if(!el.matches('a,button,input,[tabindex]'))el.tabIndex=-1;
 el.focus({preventScroll:true});
};
const plainClick=e=>!e.defaultPrevented&&!e.button&&!e.altKey&&!e.ctrlKey&&!e.metaKey&&!e.shiftKey;
const stampReturn=source=>{
 if(document.documentElement.dataset.view!=='report')return;
 const origin=source?.matches('a.tlink,a.trlink,a.clink,a.alink')?Array.from(RM.querySelectorAll('a[href]')).indexOf(source):-1;
 history.replaceState({...history.state,reportReturn:{hash:location.hash,y:window.scrollY,origin}},'');
};
document.addEventListener('click',e=>{
 if(!plainClick(e))return;
 const a=e.target.closest('a[href^="#report"],#rmain a.alink,a.brand');
 if(a&&!a.classList.contains('skip'))stampReturn(a);
},true);
const show=(i,t,navigate,back)=>{
 P.forEach((p,j)=>p.hidden=j!==i);cur=i;
 TOP.forEach(a=>{const on=P[i].id===a.getAttribute('href').slice(1);a.classList.toggle('on',on);a.parentElement.classList.toggle('cur',on);a.parentElement.classList.remove('shut');on?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current')});
 fold();rnav();window.paintLayout();
 const heading=P[i].querySelector('h1');
 let target=t&&t!==P[i]?t:heading;
 if(target.matches('tr[id]')&&target.closest('.tw.design'))target=document.getElementById(target.id+'-mobile')||target;
 if(back){
   const source=back.origin>=0?RM.querySelectorAll('a[href]')[back.origin]:null;
   if(navigate)focusTarget(source&&source.getClientRects().length?source:heading);
   scrollTo({top:back.y,left:0,behavior:'instant'});
 }else{
   if(target===heading)scrollTo({top:0,left:0,behavior:'instant'});
   else target.scrollIntoView({block:'start',behavior:'instant'});
   if(navigate)focusTarget(target);
 }
 pu();
};
const fold=()=>TOP.forEach(a=>{const li=a.parentElement;if(li.querySelector(':scope>ol'))a.setAttribute('aria-expanded',li.classList.contains('cur')&&!li.classList.contains('shut'))});
document.getElementById('rtree').addEventListener('click',e=>{
 const a=e.target.closest('.rail>li>a');if(!a)return;
 const li=a.parentElement;if(li.classList.contains('cur')&&li.querySelector(':scope>ol')){e.preventDefault();li.classList.toggle('shut');fold()}
});
const route=(event)=>{
 const h=decodeURIComponent(location.hash.slice(1));if(!(h==='report'||h.startsWith('report-')))return;
 closeMenu();
 const t=h!=='report'&&document.getElementById(h),i=t?P.findIndex(p=>p.contains(t)):0;
 const saved=history.state?.reportReturn;
 const back=saved?.hash===location.hash?saved:null;
 show(i<0?0:i,t,event?.type==='hashchange'||event?.type==='keyboard',back);
};
window.addEventListener('hashchange',route);
window.addEventListener('resize',rnav);
new ResizeObserver(rnav).observe(N);
window.addEventListener('keydown',e=>{
 if(!isR()||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName))return;
 if(e.key==='Escape'&&N.classList.contains('open')&&SRCH.hidden){closeMenu();MT.focus();return}
 if(e.key!=='ArrowRight'&&e.key!=='ArrowLeft')return;
 const i=cur+(e.key==='ArrowRight'?1:-1);if(i<0||i>=P.length)return;
 e.preventDefault();stampReturn();location.hash=i?P[i].id:'report';
});
MT.addEventListener('click',()=>{
 const open=N.classList.toggle('open');MT.setAttribute('aria-expanded',String(open));
 if(open&&!SRCH.hidden)closeR(false);
});
/* the report search (owner, 2026-12-15): it finds sections and subsections by title and text. In the report view these capture listeners run first and keep the atlas and ledger handlers out. */
const Q=document.getElementById('q'),SRCH=document.getElementById('srch'),SRB=document.getElementById('srb'),RT=document.getElementById('rtree'),TP=document.querySelector('.top');
const isR=()=>document.documentElement.dataset.view==='report';
const RR=document.createElement('div');RR.id='rres';RR.className='res';RR.hidden=true;RT.after(RR);
const PH0=Q.placeholder,AL0=Q.getAttribute('aria-label');
const esc2=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let RI=null;
const buildR=()=>{if(RI)return;RI=[];
 P.forEach(p=>{const a=RT.querySelector('.rail>li>a[href="#'+p.id+'"]'),pt=a?a.textContent.trim():'';const sc={id:p.id,ti:pt,part:'',tx:[]};RI.push(sc);let cur=sc;
  [...p.children].forEach(c=>{if(c.tagName==='H2'&&c.id){cur={id:c.id,ti:c.textContent.trim(),part:pt,tx:[]};RI.push(cur)}else if(c.tagName!=='H1'&&c.tagName!=='H2')cur.tx.push(c.textContent)})});
 RI.forEach(e=>{e.s=(e.ti+' '+e.tx.join(' ')).toLowerCase();e.t=e.ti.toLowerCase()})};
const status=document.createElement('span');
status.id='rstatus';status.setAttribute('role','status');status.setAttribute('aria-live','polite');status.setAttribute('aria-atomic','true');
N.appendChild(status);
let statusTimer;
const announce=count=>{
 clearTimeout(statusTimer);
 if(count===null){status.textContent='';return}
 statusTimer=setTimeout(()=>{status.textContent=count===0?'No matches':count===1?'1 result':count+' results'},170);
};
const rfilter=v=>{
 const w=v.trim().toLowerCase().split(/\s+/).filter(Boolean);
 if(!w.length){RR.hidden=true;RR.replaceChildren();N.classList.remove('rsearching');announce(null);return}
 buildR();N.classList.add('rsearching');
 const hits=RI.filter(e=>w.every(t=>e.s.includes(t))).map(e=>({e,r:e.t.includes(w[0])?0:1})).sort((a,b)=>a.r-b.r).slice(0,40);
 RR.innerHTML=hits.length?hits.map(({e})=>'<a href="#'+e.id+'"><b>'+esc2(e.ti)+'</b>'+(e.part?'<span>'+esc2(e.part)+'</span>':'')+'</a>').join(''):'<p class="none">No matches.</p>';
 RR.hidden=false;announce(hits.length);
};
const openR=()=>{closeMenu();Q.placeholder='Search the report';Q.setAttribute('aria-label','Search the report');SRCH.hidden=false;SRB.setAttribute('aria-expanded','true');Q.focus()};
const closeR=(restore=true)=>{Q.value='';rfilter('');SRCH.hidden=true;SRB.setAttribute('aria-expanded','false');Q.placeholder=PH0;Q.setAttribute('aria-label',AL0);if(restore)SRB.focus()};
const small=()=>matchMedia('(max-width:900px)').matches;
TP.addEventListener('click',e=>{if(!isR()||!e.target.closest('#srb'))return;e.stopPropagation();SRCH.hidden?openR():closeR()},true);
SRCH.addEventListener('input',e=>{if(!isR())return;e.stopPropagation();rfilter(Q.value)},true);
SRCH.addEventListener('keydown',e=>{
 if(!isR())return;e.stopPropagation();
 if(e.key==='Escape'){e.preventDefault();closeR()}
 else if(e.key==='Enter'){e.preventDefault();RR.querySelector('a')?.click()}
},true);
RR.addEventListener('click',e=>{
 if(!plainClick(e))return;
 const a=e.target.closest('a');if(!a)return;
 const next=a.hash;e.preventDefault();
 if(small())closeR(false);
 if(location.hash===next){history.replaceState({...history.state,reportReturn:null},'');route({type:'keyboard'})}
 else location.hash=next;
});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&isR()&&!SRCH.hidden)closeR()});
const PB=document.createElement('div');PB.id='pbar';PB.setAttribute('aria-hidden','true');document.body.appendChild(PB);
const pu=()=>{if(!isR())return;const r=RM.getBoundingClientRect();const t=r.height-innerHeight;const f=t<=0?1:Math.min(1,Math.max(0,-r.top/t));PB.style.transform='scaleX('+f+')'};
addEventListener('scroll',pu,{passive:true});addEventListener('resize',pu);addEventListener('hashchange',()=>setTimeout(pu,50));document.addEventListener('click',()=>setTimeout(pu,50));addEventListener('load',pu);
let VT=null,VTT=0; /* UI test F-3, 2026-12-15: data-view changes about 95 ms after a press (view transition), so fast presses read the old view; VT holds the view the last press aimed at */
/* owner, 2026-12-15: Shift+Right and Shift+Left move between the three views in the order of the squares (Report, Atlas, Ledger) and wrap around. It runs in the capture phase so the atlas arrow keys do not also move a card. */
addEventListener('keydown',e=>{if(!e.shiftKey||e.altKey||e.ctrlKey||e.metaKey||(e.key!=='ArrowRight'&&e.key!=='ArrowLeft'))return;const ae=document.activeElement;if(ae&&(/^(INPUT|TEXTAREA|SELECT)$/.test(ae.tagName)||ae.isContentEditable))return;
 const V=['report','atlas','ledger'],now=performance.now(),i=V.indexOf(VT&&now-VTT<700?VT:document.documentElement.dataset.view),j=(i+(e.key==='ArrowRight'?1:2))%3,a=document.querySelector('.views a[data-view="'+V[j]+'"]');if(!a)return;e.preventDefault();e.stopImmediatePropagation();VT=V[j];VTT=now;a.click()},true);
/* Use the active view's search button so its own filtering and focus rules apply. */
window.addEventListener('keydown',e=>{
 if(e.key!=='/'||e.defaultPrevented||e.ctrlKey||e.metaKey||e.altKey||document.activeElement.isContentEditable||document.activeElement.matches('input,textarea,select'))return;
 e.preventDefault();
 if(SRCH.hidden)SRB.click();else Q.focus();
});
/* UI test F-1, 2026-12-15: the skip link pointed at #main, which the router reads as an atlas card, so it threw Report and Ledger readers into the Atlas. It now moves focus to the heading of the card or page you are on and leaves the hash alone. */
document.addEventListener('click',e=>{if(!e.target.closest('a.skip'))return;e.preventDefault();e.stopImmediatePropagation();const v=document.documentElement.dataset.view;const h=v==='report'?P[cur].querySelector('h1,h2'):v==='ledger'?document.querySelector('#lmain h1'):document.querySelector('#card h1');if(h){if(v==='report'){closeMenu();rnav();h.scrollIntoView({block:'start'});focusTarget(h)}else{h.tabIndex=-1;h.focus()}}},true);
/* owner, 2026-12-15: the Steg logo goes to the home of the view you are in: the report cover, the first layer of the ledger at the top, the atlas cover (it linked to the atlas cover from every view) */
TP.addEventListener('click',e=>{if(!e.target.closest('.brand'))return;const v=document.documentElement.dataset.view;if(!SRCH.hidden)SRB.click();
 if(v!=='atlas'){e.preventDefault();const h=v==='report'?'#report':'#ledger';if(location.hash!==h)location.hash=h}
 if(v==='ledger'){const b=document.querySelector('#ltree .lvb');if(b)b.click()}
 scrollTo(0,0);document.querySelectorAll('#lmain .ledger').forEach(l=>l.scrollTo(0,0));const n=document.querySelector('.wrap > nav > .nin');if(n)n.scrollTop=0});
const prevVC=window.onViewChange;window.onViewChange=v=>{if(prevVC)prevVC(v);
 N.classList.remove('open');
 N.querySelectorAll('.mtog').forEach(b=>b.setAttribute('aria-expanded','false'));
 markView(v);announce(null);if(v==="report")requestAnimationFrame(()=>{
 if(!isR())return;
 rnav();window.paintLayout();
 if(history.state?.reportReturn?.hash===location.hash)route({type:'hashchange'});
});setTimeout(pu,50);if(v!=='report'){Q.placeholder=PH0;Q.setAttribute('aria-label',AL0)}RR.hidden=true;RR.innerHTML='';N.classList.remove('rsearching')};
P.forEach((p,j)=>p.hidden=j!==0);route();if(!document.querySelector('#rtree .rail>li.cur'))TOP[0].parentElement.classList.add('cur');fold();addEventListener('load',route)})()

(()=>{
const css=document.createElement('style');css.id='report-table-styles';css.textContent=`
:root[data-view=report] #nav{z-index:12}
@media(max-width:900px){
  :root[data-view=report] #nav{box-shadow:0 -1.2rem 0 var(--g1)}
  html #rmain .twx[id]{scroll-margin-top:calc(var(--rnav,0px) + 1.5rem)}
}
#rmain .twx .tw.design{padding:0 15px;overflow:visible}
#rmain .twx .tw.design>table{display:none}
#rmain .twx .tw{overflow:visible}
#rmain .twx.more::after{display:none}
#rmain .tw table thead th{overflow-wrap:normal;word-break:normal;white-space:normal!important;letter-spacing:.045em;line-height:1.4}
#rmain .tw table td[class=num],#rmain .tw table thead th.n{text-align:right}
#rmain .tw table thead th:not(.n),#rmain .tw table tbody td:not([class=num]),#rmain .tw table tfoot td:not([class=num]){text-align:left}
#rmain .tw table thead th{background:var(--panel)}
#rmain .tw table:not(.kv) thead{position:sticky;top:var(--top,0px);z-index:2;background:var(--panel);box-shadow:0 1px 0 var(--g3)}
#rmain .tw table td,#rmain .tw table tbody th{overflow-wrap:anywhere}
#rmain #report-table-16 .tw table thead th,#rmain #report-table-2 .tw table thead th{white-space:nowrap!important}
#rmain #report-table-16 .tw table td.num{padding-left:.7rem}
#rmain #report-table-1 .tw th,#rmain #report-table-1 .tw td{white-space:normal!important;width:auto;text-align:left;padding-right:4px}
#rmain #report-table-1 .tw th:last-child,#rmain #report-table-1 .tw td:last-child{text-align:right;padding-right:8px}
#rmain #report-table-a-1 .tw table td:last-child,#rmain #report-table-a-1 .tw table th:last-child{text-align:center}
#rmain #report-table-b-1 table tbody .commit-list{margin:4px 0 0;font-size:12px;line-height:1.9}
#rmain #report-table-b-1 table th[scope=row] summary{cursor:pointer;color:var(--g6);font-size:12px}
#rmain #report-table-c-1 .tw table th,#rmain #report-table-c-1 .tw table td{text-align:inherit}
#rmain #report-table-c-1 .tw table th:last-child,#rmain #report-table-c-1 .tw table td:not([colspan]){text-align:right}
#rmain #report-table-c-1 .tw table tbody.checksums td{text-align:left}
#rmain #report-table-c-1 .tw.small :is(table,tbody,tr,tbody:first-of-type th,tbody td){display:block;width:100%;box-sizing:border-box;text-align:left!important}
#rmain #report-table-c-1 .tw.small table thead{display:none}
#rmain #report-table-c-1 .tw.small table tbody:first-of-type tr{padding:10px 0;border-bottom:1px solid var(--g3)}
#rmain #report-table-c-1 .tw.small table tbody:first-of-type th,#rmain #report-table-c-1 .tw.small table tbody:first-of-type td{padding:0;border:0}
#rmain #report-table-c-1 .tw.small table tbody:first-of-type th{font-size:12px;color:var(--g6);margin-bottom:2px}
#rmain .tw table th{padding-top:12px;padding-bottom:12px}
#rmain .tw .try{font:400 14px/1.42 var(--sans);font-variant-numeric:tabular-nums;color:var(--g9);text-align:left}
#rmain .try :is(.item,.group,.title,.meta,.pair,.cols,dt,dd,dl,.sectiontitle,details,summary){padding:0;margin:0;box-sizing:border-box}
#rmain .try .item{padding:13px 0;border-bottom:1px solid var(--g3);overflow-wrap:anywhere}
#rmain .try .item:last-child{border:0}
#rmain .try .group{padding:12px 15px;margin:0 -15px;font-size:13px;background:var(--g1);line-height:1.35;font-weight:600;position:sticky;top:var(--top,0px);z-index:1;overflow-wrap:anywhere}
#rmain .try .group:first-child{border-radius:8px 8px 0 0}
#rmain .try .title{font-weight:600;line-height:1.4;display:block;margin-bottom:6px}
#rmain .try .meta{font-size:12px;line-height:1.35;color:var(--g6);margin:3px 0}
#rmain .try .pair{display:flex;align-items:baseline;justify-content:space-between;gap:10px;padding:3px 0}
#rmain .try dt,#rmain .try summary{font-size:13px;color:var(--g6);font-weight:400}
#rmain .try dd{font-size:14px;font-weight:550;white-space:nowrap}
#rmain .try .cols{display:grid;grid-template-columns:1fr 1fr;gap:0 12px;margin-top:8px}
#rmain .try .cols>div{display:flex;flex-flow:column;justify-content:space-between}
#rmain .try .cols dd{font-size:16px;line-height:1.3}
#rmain .try .cols dt{font-size:12px;line-height:1.3}
#rmain .try .total{border-top:1px solid var(--g6)}
#rmain .try .total dd{font-weight:700}
#rmain .try .tagged{margin:7px 0 2px}
#rmain .try summary{cursor:pointer;margin-top:5px;padding:3px 0}
#rmain .try .commit-list{gap:5px 12px;line-height:2;font-size:12px}
#rmain .try .chip{font-size:12px}
#rmain .try .chip.c-crqc{font-size:11px}
#rmain .try .band{display:grid;grid-template-columns:repeat(6,1fr);text-align:center;gap:3px}
#rmain .try .band .chip{padding:.28rem .38rem;margin:3px 0}
#rmain .try .note{font-size:13px;line-height:1.4}
#rmain .try .trio{grid-template-columns:1fr 1fr 1fr;gap:12px}
#rmain .try .short dl{display:flex;flex-wrap:wrap;justify-content:space-between;gap:2px 12px}
#rmain .try .short .pair{gap:7px;padding:1px 0}
#rmain .try .short dd,#rmain .try .short dt{font-size:13px}
#rmain .try .smalltitle{font-size:14px;line-height:1.4;font-weight:500;margin-bottom:5px}
#rmain .try .anchor{display:block;padding:2px 0;overflow-wrap:anywhere}
#rmain .try .metric{border-top:1px solid var(--g3);margin-top:6px;padding-top:6px}
#rmain #report-table-b-1 .try .pair{padding:0}
#rmain #report-table-b-1 .layer-heading[id]{scroll-margin-top:calc(var(--top,0px) + 3.5rem)}
#rmain :is(#report-table-4,#report-table-a-1) :is(tr,.item)[id]{scroll-margin-top:calc(var(--top,0px) + 5rem)}
#rmain :is(#report-table-4,#report-table-a-1) :is(tr,.item)[tabindex="-1"]:focus{outline:none}
#rmain #report-table-b-1 :is(.layer-heading,.group)[tabindex="-1"]:focus{outline:none}
#rmain #report-table-b-1 .try .title{margin-bottom:4px}
#rmain #report-table-b-1 .try .item{padding:10px 0}
#rmain #report-table-b-1 .try .commit-list{margin-top:3px}
#rmain #report-table-3 .try .pair{padding:1px 0}
#rmain #report-table-3 .try .item{padding:11px 0}
#rmain .tw table tbody td{word-break:normal}
#rmain .tw table thead th.n{padding-left:5px;padding-right:5px}
#rmain .tw table tr :last-child.n{padding-right:0}
#rmain .tw table tbody td.num,#rmain .tw table tfoot td.num{padding-right:5px}
#rmain .tw table tbody td.num:last-child,#rmain .tw table tfoot td.num:last-child{padding-right:0}
#rmain .tw table tbody td:nth-child(3){text-wrap:pretty}
#rmain #report-table-1 table thead th{padding-right:8px}
#rmain #report-table-1 table thead{position:static}
#rmain :is(#report-table-9,#report-table-10,#report-table-11,#report-table-12,#report-table-13,#report-table-14) .tw table thead th{white-space:nowrap!important}
#rmain :is(#report-table-9,#report-table-10,#report-table-11,#report-table-12,#report-table-13,#report-table-14) .tw table tr :nth-child(3){padding-right:2px}
#rmain :is(#report-table-9,#report-table-10,#report-table-11,#report-table-12,#report-table-13,#report-table-14) .tw table thead th:last-child{padding-left:14px}
#rmain .tw .try[hidden]{display:none!important}
#rmain .tw .try a:focus-visible,#rmain .tw summary:focus-visible{outline:2px solid currentColor;outline-offset:2px}
#rmain .tw a,#rmain .tw summary{scroll-margin-block-start:calc(var(--top,0px) + 5rem)}
#rmain .tw .try .short .pair{flex-shrink:0}
#rmain .tw table tbody tr>td.num,#rmain .tw table tfoot tr>td.num{font-variant-numeric:tabular-nums}
#rmain #report-table-a-1 .tw table thead th,#rmain #report-table-b-1 .tw table thead th,#rmain #report-table-1 .tw table thead th{white-space:nowrap!important}
#rmain .tw .try .group{isolation:isolate;background-color:var(--g1)}
#rmain .tw table tbody tr:focus-within,#rmain .tw .try .item:focus-within{background-color:var(--g1)}
@media print{#rmain .tw .try{display:none!important}#rmain .twx .tw.design>table{display:table}#rmain .tw table thead{position:static!important}#rmain .tw .commit-list{display:flex!important}}
`;document.head.appendChild(css);
let shorten={'1':['First update path','Findings'],'3':['Layer','Cards','Tagged cards','In scope','Need new crypto','ENS can start','No change','Unassessed'],'4':['Layer','Component','Cards','Tagged cards','Need new crypto','ENS can start'],'5':['First update path','Findings','Local','Inherited','ENS can start','Blocked'],'7':['ENS role','Local','Inherited','ENS can start'],'8':['Third-party dependency','Local','Inherited','Blocked'],'15':['Layer','Rows','In scope','Need new crypto','ENS can start (files)'],'b-1':['Repository','Reviewed','Need new crypto','ENS can start']};

for(const root of document.querySelectorAll('#rmain .twx')){
const tw=root.querySelector('.tw'),table=tw.querySelector('table'),id=root.id.slice(13),I=Number(id),body=[...table.rows].slice(1);
const group=(s,anchor='')=>'<div role="heading" aria-level="3" class="group"'+(anchor?' id="'+anchor+'-mobile"':'')+'>'+s+'</div>';
const caption=root.nextElementSibling;
if(caption && caption.matches('.fig')){
  caption.id=root.id+'-caption';
  table.setAttribute('aria-labelledby',caption.id);
}
for(const r of body){
  if(r.cells[0]?.tagName==='TD' && r.cells[0].colSpan===1)r.cells[0].setAttribute('role','rowheader');
}
let last='',output='';
for(const row of body){
const t=[...row.cells].map(c=>c.innerHTML), f=row.parentElement.tagName==='TFOOT';
const name=s=>'<div class="title">'+s+'</div>', meta=s=>'<div class="meta">'+s+'</div>',pair=(k,v,cls='')=>'<div class="pair '+cls+'"><dt>'+k+'</dt><dd>'+v+'</dd></div>';
const metric=(k,v)=>'<div><dt>'+k+'</dt><dd>'+v+'</dd></div>',cols=(a,cls='')=>'<dl class="cols '+cls+'">'+a.map(([k,v])=>metric(k,v)).join('')+'</dl>';
if(row.classList.contains('layer-heading')){output+=group(t[0],row.id);continue}
if([4,9,10,11,12,13,14].includes(I)||id==='a-1'){if(t[0]!==last&&!f){output+=group(t[0]);last=t[0]}}
let inside='',cl='';
if(I===1){inside=name(t[0])+'<dl>'+pair('Findings',t[1])+'</dl>'}
if(I===2){inside=name(t[0]+' &nbsp;'+t[1])+'<div class="note">'+t[2]+'</div>'}
if(I===3){inside=name(t[0])+'<dl>'+pair('Cards',t[1])+pair('Broken by a CRQC',t[2],'sub')+'</dl><dl class="metric">'+pair('In scope',t[3])+pair('Need new cryptography',t[4])+pair('ENS can start',t[5],'sub')+pair('No change needed',t[6])+pair('Unassessed',t[7])+'</dl>'}
if(I===4){inside=name(f?t[0]:t[1])+'<dl>'+pair('Cards',t[2])+pair('Broken by a CRQC',t[3],'sub')+pair('Need new cryptography',t[4])+pair('ENS can start',t[5],'sub')+'</dl>'}
if(I===5){inside=name(t[0])+'<dl>'+['Findings','Local','Inherited','ENS can start','Blocked'].map((v,i)=>pair(v,t[i+1])).join('')+'</dl>'}
if(I===6){inside=name(t[0])+'<dl class="band">'+[...table.rows[0].cells].slice(1,7).map((v,i)=>metric(v.innerHTML,t[i+1])).join('')+'</dl><dl class="metric">'+pair('Total',t[7])+'</dl>'}
if(I===7||I===8){inside=name(t[0])+'<dl>'+pair('Local',t[1])+pair('Inherited',t[2])+pair(I===7?'ENS can start':'Blocked',t[3])+'</dl>'}
if(I>=9&&I<=14){inside=(f?name('Total · '+t[2]):meta(t[1])+'<div class="smalltitle">'+t[2]+'</div>')+'<dl>'+pair('Findings',t[3])+pair('ENS can start',t[4])+'</dl>';cl='short'}
if(I===15){inside=name(t[0])+'<dl>'+['Rows','In scope','Need new crypto','ENS can start (files)'].map((v,i)=>pair(v,t[i+1])).join('')+'</dl>'}
if(I===16){inside=name(t[0])+'<dl>'+pair('No change needed',t[1])+pair('Unassessed',t[2])+'</dl>'}
if(id==='a-1'){inside=meta(t[1])+'<div class="anchor">'+t[2]+'</div>'+(t[3].includes('c-crqc')?'<div class="tagged">'+t[3]+'</div>':'')}
if(id==='b-1'){const holder=row.cells[0].cloneNode(true),commits=holder.querySelector('.commit-list'),n=commits?.querySelectorAll('a').length||0;if(commits)commits.remove();
 inside=name(holder.innerHTML)+'<dl>'+pair('Reviewed',t[1])+pair('Need new crypto',t[2])+pair('ENS can start',t[3])+'</dl>'+(commits?(n>1?'<details><summary>'+n+' commits</summary>'+commits.outerHTML+'</details>':commits.outerHTML):'');
 if(n>1){const s=row.cells[0].querySelector('.commit-list');s.outerHTML='<details><summary>'+n+' commits</summary>'+s.outerHTML+'</details>'}}
if(inside)output+='<div class="item '+cl+(f?' total':'')+'"'+(row.id?' id="'+row.id+'-mobile"':'')+'>'+inside+'</div>';
}
if (I>=9&&I<=14)for(const row of body){
const node=row.cells[2]?.querySelector('a.alink');if(!node)continue;node.innerHTML=node.innerHTML.replace(/([a-z])([A-Z])/g,'$1<wbr>$2').replaceAll('._','.<wbr>_')}
let h=shorten[id];if(I>=9&&I<=14)h=['Layer','Component','Atlas title','Findings','ENS can start'];
if(h)Array.from(table.rows[0].cells).forEach((c,i)=>{const original=c.textContent.trim();if(original!==h[i]){c.title=original;c.setAttribute('aria-label',original)}c.textContent=h[i]});
if(output){let block=document.createElement('div');block.className='try';block.hidden=true;block.setAttribute('role','group');if(caption?.id)block.setAttribute('aria-labelledby',caption.id);block.innerHTML=output;tw.append(block)}
}
const main=document.getElementById('rmain');
function placeTables(){
  if (document.documentElement.dataset.view!=='report')return;
  const nav=document.getElementById('nav'),navRect=nav.getBoundingClientRect();
  const above=getComputedStyle(nav).position==='sticky'&&navRect.width>innerWidth*.6;
  main.style.setProperty('--top',above?Math.ceil(navRect.height+12)+'px':'0px');
  const visibles=Array.from(main.querySelectorAll('.pg:not([hidden]) .twx>.tw')).filter(x=>x.clientWidth>0);
  for(const tw of visibles){
    const rem=parseFloat(getComputedStyle(document.documentElement).fontSize);
    tw.classList.toggle('small',tw.clientWidth<Math.max(460,24*rem));
    tw.classList.toggle('tight',tw.clientWidth<15*rem);
    const list=tw.querySelector('.try');
    if(!list)continue;
    const id=tw.parentElement.id.slice(13),table=tw.querySelector('table');
    let useList=id==='1'?tw.clientWidth<14*rem:tw.clientWidth<(['2','16'].includes(id)?Math.max(460,24*rem):Math.max(600,34*rem));
    if(!useList){
      tw.classList.remove('design');
      useList=table.scrollWidth>tw.clientWidth || table.getBoundingClientRect().right>tw.getBoundingClientRect().right-1 ||
        Array.from(table.querySelectorAll('thead th')).some(el=>el.scrollWidth>el.clientWidth+1);
    }
    if(useList===list.hidden){
      const from=useList?table:list,to=useList?list:table;
      const prev=from.querySelectorAll('details');
      to.querySelectorAll('details').forEach((el,i)=>{el.open=!!prev[i]?.open});
    }
    list.hidden=!useList;
    tw.classList.toggle('design',useList);
  }
}
window.paintLayout=placeTables;
window.addEventListener('resize',placeTables);
document.fonts.ready.then(placeTables);
placeTables();
})();

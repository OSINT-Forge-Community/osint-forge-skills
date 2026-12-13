STYLE = """
.panel-body,.panel-heading,.citation-table td,.versions>div,.zone figcaption{min-width:0;overflow-wrap:anywhere}
.panel-body h3{margin-top:.65rem}.panel-body .field{max-width:100%}.panel-body select{min-width:0}
.panel-body blockquote,.citation-table blockquote{margin:.5rem 0;padding:.6rem .9rem;border-left:3px solid var(--brand);background:var(--soft);white-space:pre-wrap}
.location{color:var(--muted);font-size:.8rem;margin-top:.4rem}
:target{outline:2px solid var(--ring);outline-offset:-2px;scroll-margin-top:1rem}
.lane-picker{margin:.8rem 0;width:20rem}
.time-axis rect{fill:var(--brand);stroke:none}.time-axis a:hover rect{fill:var(--warn)}
.scale{display:flex;flex-wrap:wrap;justify-content:space-between;font-size:.78rem;color:var(--muted);gap:.5rem}
.track ol,.lifetimes{padding:0;list-style:none;margin:.4rem 0 1rem}
.track li,.lifetimes li{padding:.5rem 0 .7rem 1.25rem;border-left:2px solid var(--line);margin-left:.35rem;position:relative;font-size:.88rem}
.track li{display:grid;grid-template-columns:minmax(14rem,30%) 1fr;gap:.8rem}
.track li:before,.lifetimes li:before{content:"";position:absolute;left:-.37rem;top:.94rem;width:.62rem;height:.62rem;border-radius:50%;background:var(--brand);box-shadow:0 0 0 3px var(--surface)}
.track li[data-lane=unknown]:before{background:var(--warn);border-radius:1px;transform:rotate(45deg)}
.track li strong{display:block;font-variant-numeric:tabular-nums}
.track a,.lifetimes p{font-size:.8rem}.track li:hover,.lifetimes li:hover{background:var(--soft)}
.matrix-label{display:none}.matrix{margin-top:1rem}.matrix td,.matrix th{padding:.65rem .8rem;min-width:9rem;text-transform:none;font-size:.85rem;letter-spacing:normal;color:var(--ink);vertical-align:middle}
.matrix tbody th{min-width:14rem;background:var(--surface);font-weight:500}.matrix td{text-align:center}.matrix tr:hover td{background:var(--soft)}
.matrix thead th:not(:first-child){text-align:center}.matrix .badge{font-size:.8rem;padding:.3rem .6rem}
.versions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.9rem;border-top:1px solid var(--line);margin-top:.9rem;padding-top:.9rem}
.versions strong{font-size:.8rem;color:var(--muted)}.versions p{font: .85rem/1.6 ui-monospace,monospace;white-space:pre-wrap}
.versions del{color:var(--bad);background:var(--bad-soft)}.versions ins{color:var(--brand);background:var(--brand-soft)}
.zone{display:grid;grid-template-columns:minmax(8rem,24%) 1fr;gap:1rem;margin:1rem 0;align-items:center;font-size:.87rem}
.zone svg{width:100%;height:9rem}.zone .selection{fill:var(--brand-soft);stroke:var(--brand);stroke-width:2;vector-effect:non-scaling-stroke}
.origins,#omit{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,17rem),1fr));gap:.8rem;margin:1rem 0}
.origin{padding:.9rem;background:var(--soft);border-radius:9px;font-size:.85rem}.origin h3{margin-top:0}.origin button{margin-top:.6rem}
#scenario,.edge-detail{border-top:1px solid var(--line);margin-top:.9rem;padding-top:.55rem}
#scenario summary,.edge-detail summary{font-size:.95rem;font-weight:650;padding:.55rem 0}
#omit label{font-size:.85rem;display:flex;align-items:center;gap:.55rem;min-height:44px}
#omit input{flex-shrink:0}#effects:not(:empty){border-left:3px solid var(--warn);padding:.75rem 1rem;background:var(--warn-soft);margin:1rem 0;font-size:.85rem}
#effects p{margin-top:.4rem}#network{display:grid;grid-template-columns:29% 30% 29%;justify-content:space-between;align-items:center;position:relative;margin:1.5rem 0}
#network>svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;background:transparent}
#network>div{display:grid;min-width:0;gap:.65rem;position:relative}
.node{border:1px solid var(--line);border-radius:11px;background:var(--surface);padding:.7rem .85rem;overflow-wrap:anywhere;font-size:.87rem}
.node>a{font-weight:700}.node p{margin:.2rem 0}.node button{font-size:.78rem;padding:.32rem .55rem;margin-top:.25rem;min-height:36px}
#center .node{border-color:var(--brand);background:var(--brand-soft)}.node[data-kind=contradicts]{border-left:4px solid var(--bad)}
#network .node.changed{background:var(--warn-soft);border-color:var(--warn)}.node.omitted p{text-decoration:line-through}
.node small{font-size:.77rem;display:block;color:var(--muted)}.node .flag{color:var(--warn);font-weight:650}
@media(max-width:760px){
#network,.track li,.zone,.versions{grid-template-columns:1fr}
#network{gap:2.5rem}#network>div:empty{display:none}.track li{gap:.15rem}
.citation-table thead{display:none}.citation-table,.citation-table tbody,.citation-table tr,.citation-table td{display:block;width:100%}
.citation-table tr{border-bottom:1px solid var(--line);padding:.7rem 1rem}.citation-table td{padding:.24rem 0;border:0}
.matrix,.matrix tbody,.matrix tbody tr,.matrix tbody th{display:block;width:100%;min-width:0}
.matrix thead{display:none}.matrix tbody th{padding:.7rem;background:var(--soft)}
.matrix td{display:flex;align-items:center;justify-content:space-between;gap:.45rem;min-width:0;padding:.6rem 0;text-align:left}
.matrix-label{display:block}.matrix tbody tr{margin-bottom:1rem}
.tools{flex-wrap:wrap}.tools select{max-width:100%}.section-nav{gap:.5rem 1rem}.node button{min-height:44px}
}
@media print{.lane-picker,#effects{display:none}.track[hidden]{display:block!important}.track li[hidden]{display:grid!important}
.matrix th,.matrix td,.matrix tbody th{min-width:0;padding:.15rem;font-size:8pt}.matrix .badge{font-size:7pt;padding:0}
.versions,.zone,.origin,.track li{break-inside:avoid}.origins{display:block}.edge-detail{display:block}}
"""

SCRIPT = """
const get=id=>document.getElementById(id);
const tr=(a,b)=>document.documentElement.lang==='fr'?b:a;
const reveal=id=>{
  const record=get(id);
  if(!record||!id.startsWith('row-'))return;
  if(record.hidden){
    search.value='';kind.value='';focus.value='';history.checked=record.dataset.historical==='true';filter();
  }
  record.scrollIntoView({block:'center'});
};
document.addEventListener('click',event=>{
  const anchor=event.target.closest('a[href^="#row-"]');
  if(anchor)reveal(anchor.getAttribute('href').slice(1));
});
window.addEventListener('hashchange',()=>reveal(location.hash.slice(1)));
if(location.hash)reveal(location.hash.slice(1));
get('lane')?.addEventListener('change',event=>{
  const value=event.target.value;
  for(const track of document.querySelectorAll('.track')){
    for(const entry of track.querySelectorAll('li'))entry.hidden=!!value&&![entry.dataset.lane,entry.dataset.role].includes(value);
    track.hidden=!track.querySelector('li:not([hidden])');
  }
});
function relationships(){
  const target=get('target'),chart=get('network'),svg=chart.querySelector('svg');
  const left=get('upstream'),middle=get('center'),right=get('downstream');
  const names=new Map(Array.from(target.options,o=>[o.value,o]));
  const edges=Array.from(document.querySelectorAll('.edge-list li'),e=>({
    from:e.dataset.from,to:e.dataset.to,kind:e.dataset.edge,label:e.querySelector('span').textContent
  }));
  const detail=document.querySelector('.edge-detail');
  const nodes=Array.from(names.keys());
  const incoming=new Map(nodes.map(id=>[id,[]])),outgoing=new Map(nodes.map(id=>[id,[]]));
  for(const edge of edges){incoming.get(edge.to).push(edge);outgoing.get(edge.from).push(edge);}
  const checks=Array.from(document.querySelectorAll('#omit input'));
  const svgNS='http://www.w3.org/2000/svg';
  function draw(){
    svg.replaceChildren();
    const area=chart.getBoundingClientRect(),center=middle.getBoundingClientRect();
    const vertical=matchMedia('(max-width:760px)').matches;
    if(vertical){
      for(const col of [left,right]){
        if(!col.children.length)continue;
        const line=document.createElementNS(svgNS,'path');
        const x=area.width/2,y=(col===left?center.top-36:center.bottom+5)-area.top;
        line.setAttribute('d','M'+x+' '+y+' v23 m-5 -5 l5 5 5 -5');
        line.setAttribute('stroke','var(--brand)');line.setAttribute('fill','none');
        svg.append(line);
      }
      return;
    }
    for(const column of [left,right])for(const box of column.querySelectorAll('.node')){
      const rect=box.getBoundingClientRect();
      const a=column===left?rect:center,b=column===left?center:rect;
      const x=a.right-area.x,y=a.top-area.y+a.height/2,X=b.left-area.x-4,Y=b.top-area.y+b.height/2;
      const m=(x+X)/2;
      const path=document.createElementNS(svgNS,'path');
      const color=box.classList.contains('omitted')?'var(--muted)':box.dataset.kind==='contradicts'?'var(--bad)':'var(--brand)';
      path.setAttribute('d','M'+x+' '+y+' C'+m+' '+y+' '+m+' '+Y+' '+X+' '+Y+' m-5 -4 l5 4 -5 4');
      path.setAttribute('stroke',color);path.setAttribute('stroke-width','1.6');path.setAttribute('fill','none');
      if(box.classList.contains('omitted'))path.setAttribute('stroke-dasharray','4 3');
      svg.append(path);
    }
  }
  function text(parent,tag,value){
    const el=document.createElement(tag);el.textContent=value;parent.append(el);return el;
  }
  function refresh(){
    const excluded=new Set(checks.filter(c=>c.checked).map(c=>c.value));
    const affected=new Map();
    const effects=get('effects');
    if(effects)effects.replaceChildren();
    if(excluded.size){
      const impacts=document.createDocumentFragment();
      for(const id of nodes){
        if(!id.startsWith('C'))continue;
        const causes=[],remaining=[];
        for(const e of incoming.get(id)){
          if(e.kind==='premise'&&affected.has(e.from))causes.push(tr('premise ','prémisse ')+e.from);
          if(e.kind==='supports'&&!excluded.has(e.from))remaining.push(e.from);
          if(excluded.has(e.from)&&['supports','contradicts'].includes(e.kind))
            causes.push((e.kind==='supports'?tr('support removed ','appui retiré '):tr('objection removed ','objection retirée '))+e.from);
        }
        if(!causes.length)continue;
        const label=causes.join(', ')+tr(' · Remaining support ',' · Appuis restants ')+(remaining.join(', ')||'—');
        affected.set(id,label);
        const row=document.createElement('p');
        text(row,'a',id).href='#row-'+id;
        text(row,'span',' · '+names.get(id).dataset.state+' · '+label);
        impacts.append(row);
      }
      text(effects,'strong',tr('Simulation · affected claims including history','Simulation · conclusions touchées, historique inclus')+' · '+affected.size);
      effects.append(impacts);
    }
    function box(parent,id,edge){
      const item=document.createElement('div'),option=names.get(id);
      item.className='node';
      if(edge){item.dataset.kind=edge.kind;text(item,'small',edge.label);}
      text(item,'a',id).href='#row-'+id;
      text(item,'p',option.textContent.slice(id.length+3));
      if(option.dataset.state)text(item,'small',option.dataset.state);
      if(excluded.has(id)||affected.has(id)){
        item.classList.add(excluded.has(id)?'omitted':'changed');
        text(item,'small',excluded.has(id)?tr('Excluded','Écartée'):tr('Affected','Touchée')).className='flag';
      }
      if(edge){
        const button=text(item,'button',tr('Focus','Centrer')+' · '+id);
        button.type='button';
        button.addEventListener('click',()=>{target.value=id;refresh();target.focus();});
      }else if(get('cite-'+id+'-0'))text(item,'a',tr('Read citations','Voir les citations')).href='#cite-'+id+'-0';
      parent.append(item);
    }
    const selected=target.value;
    for(const col of [left,right,middle])col.replaceChildren();
    box(middle,selected);
    for(const [col,items] of [[left,incoming.get(selected)],[right,outgoing.get(selected)]]){
      if(items.length)text(col,'strong',col===left?tr('Incoming links','Liens entrants'):tr('Outgoing links','Liens sortants'));
      for(const edge of items.slice(0,12))box(col,col===left?edge.from:edge.to,edge);
      if(items.length>12)text(col,'a','+ '+(items.length-12)+' · '+tr('All links','Tous les liens')).href='#edge-list';
    }
    draw();
  }
  get('keep')?.addEventListener('click',()=>{for(const c of checks)c.checked=false;refresh();});
  get('omit')?.addEventListener('change',refresh);
  for(const button of document.querySelectorAll('[data-group]'))button.addEventListener('click',()=>{
    const ids=new Set(button.dataset.group.split(' '));
    for(const c of checks)c.checked=ids.has(c.value);
    get('scenario').open=true;refresh();get('scenario').scrollIntoView({block:'start'});
  });
  chart.hidden=false;
  target.value=target.dataset.initial;
  target.addEventListener('change',refresh);
  refresh();
  if(window.ResizeObserver)new ResizeObserver(draw).observe(chart);
  window.addEventListener('resize',draw);
  detail.open=false;
  window.addEventListener('beforeprint',()=>{detail.dataset.prior=String(detail.open);detail.open=true;});
  window.addEventListener('afterprint',()=>{detail.open=detail.dataset.prior==='true';});
  document.addEventListener('click',e=>{if(e.target.closest('a[href="#edge-list"]'))detail.open=true;});
}
if(get('network'))relationships();
"""

'use strict';
const records = window.FUNDING;
const byId = id => document.getElementById(id);
const query = byId('query'), channel = byId('channel'), year = byId('year'), context = byId('context');
const supportType = byId('support-type');
const supportTypes = [...new Set(records.map(r=>r.support_type).filter(Boolean))].sort();
const group = byId('group');
const recipientNode = r => (group.checked && r.institution) || r.recipient;
const graph = byId('graph'), detail = byId('detail'), ledger = byId('ledger');
const svgNS = 'http://www.w3.org/2000/svg';
const colors = {NSF:'#60d9cb',Venture:'#ffcb77',Philanthropy:'#c8acff',Other:'#a4b9d4',Support:'#f49bc2'};
const channelLabel = r => r.channel === 'Support' ? 'Additional support' : r.channel;
let expanded = false, view = 'network', selection = null;

function html(tag, value, cls) {
  const e = document.createElement(tag);
  if (value != null) e.textContent = value;
  if (cls) e.className = cls;
  return e;
}
function svg(tag, attrs) {
  const e = document.createElementNS(svgNS, tag);
  for (const [k,v] of Object.entries(attrs)) e.setAttribute(k,v);
  return e;
}
function sourceLink(url) {
  if (!/^https?:\/\//i.test(url || '')) return null;
  const a = html('a','View source ↗');
  a.href = url; a.target = '_blank'; a.rel = 'noopener noreferrer';
  return a;
}
function money(amount,currency) {
  if (amount == null) return 'Amount unverified or undisclosed';
  const sym = {USD:'$',EUR:'€',GBP:'£'}[currency] || (currency ? currency+' ' : '');
  return sym + amount.toLocaleString('en-US',{maximumFractionDigits:2});
}
function value(r, fiscalYear = year.value) {
  if (r.channel !== 'NSF') return r.amount;
  if (fiscalYear && fiscalYear !== '?') return r.annual[fiscalYear] ?? null;
  const known = Object.values(r.annual).filter(v=>v!=null);
  return known.length ? known.reduce((a,b)=>a+b,0) : null;
}
function recordAmount(r, fiscalYear) {
  if (r.related_record) return 'Included in existing round';
  if (r.support_type === 'In-kind support') return 'In-kind value undisclosed';
  return money(value(r,fiscalYear),r.currency);
}
function filter(fiscalYear = year.value) {
  const terms = query.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
  return records.filter(r => {
    if (r.context && !context.checked) return false;
    if (channel.value && r.channel !== channel.value) return false;
    if (channel.value === 'Support' && supportType.value && r.support_type !== supportType.value) return false;
    const y = fiscalYear;
    if (y === '?' && r.fy != null) return false;
    if (y && y !== '?' && (r.channel === 'NSF' ? !(r.annual[y] > 0) : String(r.fy) !== y)) return false;
    const searchable = [r.recipient,r.title,r.institution,r.program,r.classification,r.domain,r.status,...r.funders].join(' ').toLowerCase();
    return terms.every(t=>searchable.includes(t));
  });
}
function sample(rows) {
  if (expanded || query.value.trim() || channel.value === 'Support') return rows;
  const chosen = new Set();
  for (const c of Object.keys(colors)) {
    const subset = rows.filter(r=>r.channel===c);
    const top = subset.slice().sort((a,b)=>{
      const weight = r => r.context ? 0 : r.classification==='Core' || r.counted ? 2 : 1;
      return weight(b)-weight(a) || (value(b)||0)-(value(a)||0);
    });
    for (const name of [...new Set(top.map(recipientNode))].slice(0,channel.value ? 14 : 5))
      chosen.add(c+'\0'+name);
  }
  return rows.filter(r=>chosen.has(r.channel+'\0'+recipientNode(r)));
}
function displayRecord(r, fiscalYear = year.value) {
  const e=html('article',null,'record');
  e.append(html('div',channelLabel(r)+' · '+r.status,'meta'),html('strong',r.title),
    ...((r.program || r.support_type) ? [html('div',[r.recipient,r.institution].filter(Boolean).join(' · '),'meta')] : []),
    html('div',recordAmount(r,fiscalYear),'amount'));
  const period = r.channel==='NSF' ? (fiscalYear && fiscalYear!=='?' ? 'FY'+fiscalYear+' obligations' : 'FY2024–FY2026 obligations') : [r.fy ? 'FY'+r.fy : 'FY not assigned',r.date].filter(Boolean).join(' · ');
  e.append(html('div',[period,r.classification,r.domain,r.qualifier].filter(Boolean).join(' · '),'meta'));
  if (r.channel==='NSF') e.append(html('div',Object.entries(r.annual).map(([y,v])=>'FY'+y+': '+(v==null?'—':money(v,r.currency))).join(' · '),'meta'));
  e.append(html('p',r.note));
  const link=sourceLink(r.source); if(link)e.append(link);
  for (const [i,url] of (r.additional_sources || []).entries()) {
    const extra=sourceLink(url);
    if(extra){extra.textContent='Source '+(i+2)+' ↗'; e.append(' · ',extra);}
  }
  if(r.related_record){
    const round=records.find(record=>record.id===r.related_record);
    const button=html('button','View audited round');
    button.onclick=()=>pick('record',round.id,round.recipient,[round]);
    e.append(' ',button);
  }
  if(r.cohort_source && r.source!==r.cohort_source){const c=sourceLink(r.cohort_source); c.textContent='Cohort announcement ↗'; e.append(' · ',c);}
  return e;
}
function show(name,rows,fiscalYear) {
  detail.replaceChildren(html('div','RECORD INSPECTOR','kicker'),html('h3',name));
  if (!rows) {
    detail.append(html('p',view==='time' ? 'Select a year in any chart to inspect its underlying records and sources.' : 'Select a funder, recipient, or connection to see the underlying records, amounts, and sources.'));
    detail.append(html('p','Amounts use different measures. Research obligations, company rounds, and philanthropic commitments have no combined total.'));
    return;
  }
  const clear=html('button','Clear selection');
  clear.onclick=()=>{selection=null;render();};
  detail.append(html('p',rows.length+' matching '+(rows.length===1?'record':'records')),clear,...rows.map(r=>displayRecord(r,fiscalYear)));
  detail.scrollTop=0;
}
function active(el,handler) {
  el.setAttribute('tabindex','0'); el.setAttribute('role','button');
  el.addEventListener('click',handler);
  el.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();handler();}});
}
function network(rows) {
  graph.replaceChildren();
  if(!rows.length){graph.append(html('p','No matching records. Change the filters or include context records.','empty'));return;}
  const links=new Map();
  for (const r of rows) {
    const funders = r.funders.length ? r.funders : ['Funder not specified'];
    for (const from of funders) {
      const key = JSON.stringify([from,recipientNode(r),r.channel,r.context,r.support_type]);
      if(!links.has(key)) links.set(key,{key,from,to:recipientNode(r),channel:r.channel,context:r.context,type:r.support_type,rows:[]});
      links.get(key).rows.push(r);
    }
  }
  const left=[...new Set([...links.values()].map(l=>l.from))];
  const right=[...new Set(rows.map(recipientNode))];
  const h=Math.max(420,Math.max(left.length,right.length)*32+18);
  const heightFor = (i,n)=> n===1 ? h/2 : 22+i*(h-44)/(n-1);
  const coords=(items)=>new Map(items.map((name,i)=>[name,heightFor(i,items.length)]));
  const ly=coords(left), ry=coords(right);
  const canvas=svg('svg',{viewBox:'0 0 760 '+h,'aria-label':'Funders connect to recipients and projects'});
  for (const l of links.values()) {
    const y1=ly.get(l.from),y2=ry.get(l.to);
    const path=svg('path',{d:`M 242 ${y1} C 340 ${y1}, 412 ${y2}, 510 ${y2}`,class:'edge',stroke:colors[l.channel]});
    if(l.context || l.type === 'In-kind support')path.setAttribute('stroke-dasharray','4 4');
    const label=[l.from+' → '+l.to,l.type,l.rows.length+(l.rows.length===1?' record':' records')].filter(Boolean).join(' · ');
    const title=svg('title',{}); title.textContent=label; path.append(title);
    path.setAttribute('aria-label',label);
    if(selection){
      const hit=selection.side==='edge' ? selection.name===l.key : selection.side==='left' ? selection.name===l.from : selection.name===l.to;
      path.classList.add(hit?'selected':'dim');
    }
    active(path,()=>pick('edge',l.key,label,l.rows));
    canvas.append(path);
  }
  for (const [side,positions,x,w] of [['left',ly,12,230],['right',ry,510,238]]) {
    for (const [name,y] of positions) {
      const linked=rows.filter(r=>side==='left' ? (r.funders.length?r.funders:['Funder not specified']).includes(name) : recipientNode(r)===name);
      const node=svg('g',{class:'node',transform:`translate(${x},${y-12})`,'aria-label':name});
      if(selection?.side===side&&selection.name===name)node.classList.add('selected');
      const label=svg('text',{x:10,y:16});
      label.textContent=name.length>31 ? name.slice(0,30)+'…' : name;
      const title=svg('title',{});title.textContent=name;
      node.append(svg('rect',{width:w,height:24,rx:5}),label,title);
      active(node,()=>pick(side,name,name,linked));
      canvas.append(node);
    }
  }
  graph.append(canvas);
}
function pick(side,name,title,rows) {
  selection={side,name,title,rows};
  const top=graph.scrollTop, left=graph.scrollLeft;
  render();
  graph.scrollTop=top;graph.scrollLeft=left;
  if(matchMedia('(max-width: 900px)').matches)detail.scrollIntoView({block:'nearest'});
}
function table(rows) {
  ledger.replaceChildren();
  if(!rows.length){ledger.append(html('p','No matching records.','empty'));return;}
  const t=html('table'), head=t.createTHead().insertRow();
  for(const title of ['Recipient / record','Funder or supporter','Channel','Amount'])head.append(html('th',title));
  const body=t.createTBody();
  for(const r of rows){
    const tr=body.insertRow();
    const b=html('button',[recipientNode(r),r.recipient===recipientNode(r)?'':r.recipient,r.title].filter(Boolean).join(' · '));
    b.onclick=()=>pick('record',r.id,r.recipient,[r]);
    tr.insertCell().append(b);
    tr.insertCell().textContent=r.funders.join(', ') || 'Not specified';
    tr.insertCell().textContent=[channelLabel(r),r.support_type].filter(Boolean).join(' · ');
    tr.insertCell().textContent=recordAmount(r);
  }
  ledger.append(t);
}
const years = [2024, 2025, 2026];
function timeSeries(rows, name, channelName, explanation, amountFor, matches, currency='', allowUndated=false) {
  const card=html('section',null,'time-series '+channelName.toLowerCase());
  card.append(html('h3',name),html('p',explanation,'time-note'));
  const bins=years.map(y=>{
    const entries=rows.filter(r=>matches(r,y));
    return {y,entries,n:entries.reduce((n,r)=>n+amountFor(r,y),0)};
  });
  const max=Math.max(1,...bins.map(b=>b.n));
  const format=n=>currency ? money(n,currency) : n.toLocaleString('en-US')+(n===1?' record':' records');
  const select=(label,entries,y)=>{
    selection={title:name+' · '+label,rows:entries,fiscalYear:y ? String(y) : ''};
    show(selection.title,entries,selection.fiscalYear);
    if(matchMedia('(max-width: 900px)').matches) detail.scrollIntoView({block:'nearest'});
  };
  for (const [i,b] of bins.entries()) {
    const label='FY'+b.y, prev=bins[i-1]?.n;
    const btt=html('button',null,'time-bar');
    const delta=prev>0 && b.entries.length && currency
      ? ((b.n/prev-1)*100) : null;
    const change=delta===null ? '' : ' · '+(delta>0?'+':'')+delta.toFixed(1)+'% vs prior FY';
    btt.append(html('span',label),html('strong',b.entries.length ? format(b.n)+change : 'No matching records'));
    const track=html('span',null,'time-track'), fill=html('span');
    fill.style.width=(b.n/max*100)+'%';track.append(fill);btt.append(track);
    btt.disabled=!b.entries.length;
    btt.onclick=()=>select(label,b.entries,b.y);
    card.append(btt);
  }
  if(allowUndated){
    const undated=rows.filter(r=>matches(r,null));
    if(undated.length){
      const b=html('button','FY unassigned · '+format(undated.reduce((n,r)=>n+amountFor(r,null),0)),'time-undated');
      b.onclick=()=>select('FY unassigned',undated,null);
      card.append(b);
    }
  }
  return card;
}
function timeline(rows) {
  const panel=byId('timeline');
  panel.replaceChildren(html('p','Fiscal years run October–September. Search and channel filters apply across all three years. Bars use a separate scale for each measure.','time-note'));
  const showChannel=c=>!channel.value||channel.value===c;
  if(showChannel('NSF')) for(const [key,label] of [['Core','NSF · evaluation central'],['Component','NSF · evaluation component']]){
    panel.append(timeSeries(rows,label,'NSF','Reported obligations on selected awards, by obligation year.',
      (r,y)=>r.annual[y],(r,y)=>r.channel==='NSF'&&r.counted&&r.classification===key&&r.annual[y]>0,'USD'));
  }
  if(showChannel('Venture')) for(const c of ['USD','EUR']){
    panel.append(timeSeries(rows,'Venture rounds · '+c,'Venture','Documented whole-company financing by audited round year.',
      r=>r.amount,(r,y)=>r.channel==='Venture'&&r.counted&&r.currency===c&&r.fy===y,c,true));
  }
  if(showChannel('Philanthropy')){
    panel.append(timeSeries(rows,'Philanthropy · record count','Philanthropy',
      'Coverage of dated records, not dollars or unique grants. One cohort can generate several records; commitments can overlap.',
      ()=>1,(r,y)=>r.channel==='Philanthropy'&&r.fy===y,'',true));
  }
  if(showChannel('Other')){
    panel.append(timeSeries(rows,'Other · record count','Other',
      'Public funding and infrastructure context. Records include non-funding relationships and do not form a spending series.',
      ()=>1,(r,y)=>r.channel==='Other'&&r.fy===y,'',true));
  }
  if(showChannel('Support')) for(const type of supportTypes){
    if (!rows.some(r=>r.support_type===type && (r.fy===null || years.includes(r.fy)))) continue;
    panel.append(timeSeries(rows,type+' · record count','Support',
      'Additional support disclosures. Counts are records and carry no dollar total.',
      ()=>1,(r,y)=>r.support_type===type&&r.fy===y,'',true));
  }
  panel.append(html('p','Changes describe this audited sample. Coverage, award timing, and funding definitions differ across channels. Unassigned records are kept outside annual values.','time-note'));
}
function render() {
  const isTime=view==='time', rows=filter(isTime ? '' : year.value), isGraph=view==='network';
  const displayed=isGraph ? sample(rows) : rows;
  byId('view-title').textContent=isTime?'Funding over time':'Funding network';
  year.closest('label').hidden=isTime;
  byId('support-filter').hidden=channel.value!=='Support';
  group.closest('label').hidden=isTime;
  byId('timeline').hidden=!isTime;
  byId('graph-panel').hidden=!isGraph; ledger.hidden=isGraph||isTime;
  byId('expand').hidden=!isGraph||(!expanded&&rows.length===displayed.length);
  byId('expand').textContent=expanded?'Show overview':'Show all connections';
  byId('result').textContent=isGraph&&displayed.length!==rows.length
    ? displayed.length+' of '+rows.length+' matching records shown'
    : rows.length+' matching '+(rows.length===1?'record':'records');
  byId('network-tab').setAttribute('aria-pressed',String(isGraph));
  byId('ledger-tab').setAttribute('aria-pressed',String(view==='ledger'));
  byId('time-tab').setAttribute('aria-pressed',String(isTime));
  if(isGraph)network(displayed); else if(isTime)timeline(rows); else table(rows);
  show(selection?.title||'Follow a connection',selection?.rows,selection?.fiscalYear);
}
function reset(){selection=null;render();}
for(const el of [query,channel,year,context,group,supportType])el.addEventListener(el===query?'input':'change',()=>{
  if(el===year && year.value==='2027')context.checked=true;
  reset();
});
byId('schmidt').onclick=()=>{channel.value='Philanthropy';year.value='';query.value='Schmidt Sciences';reset();};
byId('support').onclick=()=>{channel.value='Support';supportType.value='';year.value='';query.value='';reset();};
byId('expand').onclick=()=>{expanded=!expanded;reset();};
byId('network-tab').onclick=()=>{view='network';reset();};
byId('time-tab').onclick=()=>{view='time';reset();};
byId('ledger-tab').onclick=()=>{view='ledger';reset();};
document.querySelectorAll('.metric').forEach(b=>b.onclick=()=>{
  channel.value=channel.value===b.dataset.channel?'':b.dataset.channel;
  query.value='';year.value='';reset();
  document.querySelector('.explorer').scrollIntoView({block:'start'});
});
for (const type of supportTypes) supportType.append(html('option',type));
byId('footer-summary').textContent='Public-source audit · '+records.length+' records · local edition';
render();

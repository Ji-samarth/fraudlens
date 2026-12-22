'use strict';
const el = id => document.getElementById(id);
const put = (id, html) => { el(id).innerHTML = html; };
const pct = x => (100 * x).toFixed(1) + '%';
const hits = rows => rows.reduce((n, row) => n + row.fraud, 0);
const names = {History:'History', Amount:'Amount', Logistic:'Logistic'};
const colors = {History:'#007c69', Amount:'#5365ca', Logistic:'#be590e'};
const keys = Object.keys(names);
const chart = content => '<svg aria-hidden="true" viewBox="0 0 540 250">' + content + '</svg>';
const text = (x,y,t) => '<text x="'+x+'" y="'+y+'" text-anchor="middle">'+t+'</text>';
const bar = (x,y,w,h,c) => '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>';
const series = {};
for (const key of keys) {
  const counts = Array(101).fill(0);
  for (const row of models[key].rows) counts[row.rank] += row.fraud;
  series[key] = counts.map((_,i) => [i,counts.slice(0,i+1).reduce((a,b)=>a+b)]);
}
const maximum = Math.ceil(Math.max(...keys.map(k=>series[k][100][1]))/100)*100;

function draw(curve, limit) {
  const scale = curve ? 1 : maximum;
  const x = v => 58 + 452*v/(curve ? 1 : 100);
  const y = v => 185 - 170*v/scale;
  let svg = '';
  for (let i=0;i<=4;i++) {
    const t = i/4;
    svg += bar(58,y(t*scale),452,1,'#dce5eb') + text(29,y(t*scale)+5,curve?pct(t):t*scale)
      + text(58+t*452,207,curve?pct(t):t*100);
  }
  keys.forEach((key,i)=>{
    const points = (curve?models[key].curve:series[key]).map(([a,b])=>x(a)+','+y(b)).join(' ');
    svg += '<polyline fill="none" stroke="'+colors[key]+'" stroke-width="2.7" points="'+points+'"/>'
      + bar(60+i*155,232,22,4,colors[key])+text(128+i*155,239,key);
  });
  if (!curve) {
    const current = el('model').value;
    svg += bar(x(limit),15,1,170,'#475767')+'<circle r="6" fill="'+colors[current]+'" stroke="white" cx="'+x(limit)+'" cy="'+y(series[current][limit][1])+'"/>';
  }
  return chart(svg);
}

let rows = [], offset = 0;
function inspect(r) {
  const mean = r.prior_mean;
  const mode = el('model').value;
  const prior = mean == null ? 'Unavailable' : mean.toFixed(2);
  const ratio = mean == null ? 'Unavailable' : (r.amount/(1+mean)).toFixed(2);
  put('details','<b>#'+r.TRANSACTION_ID+' · Day '+r.day+' · '+(r.fraud?'Fraud':'False positive')+'</b>'
    +'<p>Amount '+r.amount.toFixed(2)+' · Earlier mean '+prior+' · Relative amount '+ratio+'×</p>'
    +'<p>Risk score '+r.score.toFixed(5)+' · Ranked '+r.rank+' for review that day. '
    +(mode==='Amount'?'Only amount informed this score.':'All three inputs inform this score. Relative amount = amount / (1 + earlier mean).')+'</p>');
}
function page() {
  const visible = rows.slice(offset, offset+8);
  put('list',visible.map(r=>'<tr><td><button>#'+r.TRANSACTION_ID+'</button></td><td>'+r.day+'</td><td>'+r.amount.toFixed(2)+'</td><td>'+r.score.toFixed(5)+'</td><td>'+r.rank+'</td><td>'+(r.fraud?'Fraud':'False positive')+'</td></tr>').join(''));
  el('list').querySelectorAll('button').forEach((btn,i)=>btn.onclick=()=>inspect(visible[i]));
  if (visible.length) inspect(visible[0]);
  else put('details','No matching reviews. Clear the ID or change the outcome filter.');
  put('page',rows.length?(offset+1)+'–'+(offset+visible.length)+' of '+rows.length:'0 results');
  el('prev').disabled = !offset;
  el('next').disabled = offset+8>=rows.length;
}
function filter() {
  const id = el('search').value.trim().replace(/^#/,'');
  const type = el('filter').selectedIndex;
  rows = models[el('model').value].rows.filter(r=>r.rank<=+el('limit').value
    && String(r.TRANSACTION_ID).includes(id) && (!type || r.fraud===2-type));
  offset=0;
  page();
}
function update() {
  const k = +el('limit').value;
  const key = el('model').value;
  const model = models[key];
  const tp = series[key][k][1], fp = k*20-tp;
  put('count',k+' / day · '+k*20+' reviews');
  put('stats',[['Frauds detected',tp+' / 931'],['Precision',pct(tp/(20*k))],['Recall',pct(tp/931)],['Average precision',model.ap]].map(([a,b])=>'<article><small>'+a+'</small><strong>'+b+'</strong></article>').join(''));
  put('matrix',[['Fraud detected',tp],['False positives',fp],['Fraud missed',931-tp],['True negatives',(37973-931-fp).toLocaleString()]].map(([a,b])=>'<div>'+a+'<strong>'+b+'</strong></div>').join(''));
  const diff = tp-series.Amount[k][1];
  put('gain',key==='Amount'?'Amount-only baseline':Math.abs(diff)+(diff<0?' fewer':' more')+' detections than amount alone at '+k+' reviews per day');
  put('capacity',draw(false,k));
  put('compare',keys.map(m=>{
    const n = series[m][k][1];
    return '<tr class="'+(m===key?'active':'')+'"><td>'+m+'</td><td>'+n+'</td><td>'+pct(n/(20*k))+'</td><td>'+pct(n/931)+'</td><td>'+models[m].ap+'</td></tr>';
  }).join(''));
  const h = 179 / Math.max(...model.daily);
  put('distribution',chart(model.daily.map((total,i)=>{
    const n = hits(model.rows.filter(r=>r.day===41+i && r.rank<=k));
    const x = 10+i*26;
    return '<g><title>Day '+(41+i)+': '+n+' of '+total+' caught</title>'+bar(x,208-h*total,20,h*total,'#dbe4ec')+bar(x,208-h*n,20,h*n,colors[key])+text(x+10,201-h*total,total)+(i%4===0?text(x+12,235,41+i):'')+'</g>';
  }).join('')));
  filter();
}
el('prev').onclick=()=>{offset-=8;page();};
el('next').onclick=()=>{offset+=8;page();};
for (const id of ['limit','model']) el(id).oninput=update;
for (const id of ['search','filter']) el(id).oninput=filter;
put('curve',draw(true));
update();

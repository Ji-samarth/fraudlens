'use strict';
const byId = id => document.getElementById(id);
const mean = xs => xs.reduce((sum, x) => sum + x, 0) / xs.length;
const fmt = n => Math.round(n).toLocaleString('en-US');
const names = {amount: 'Amount', score: 'Network score', value: 'Value proxy'};

function render() {
  const recovery = +byId('rate').value / 100;
  const cost = +byId('cost').value;
  byId('rateText').value = Math.round(recovery * 100) + '%';
  byId('costText').value = cost + ' units';
  const utility = r => recovery * r.captured - 5 * r.reviews - cost * r.false_alarms;
  const baseline = new Map(streams.filter(r => r.policy === 'score').map(r => [r.seed, utility(r)]));
  const gains = streams.filter(r => r.policy === 'value').map(r => ({
    seed:r.seed, delta:utility(r) - baseline.get(r.seed)
  }));
  const avg = mean(gains.map(g => g.delta));
  byId('gain').textContent = (avg > 0 ? '+' : '') + fmt(avg) + ' units';
  byId('wins').textContent = 'Higher utility in ' + gains.filter(g => g.delta > 0).length + ' of 10 streams.';
  const top = Math.max(0,...gains.map(g => g.delta));
  const bottom = Math.min(0,...gains.map(g => g.delta));
  const scale = 100 / (top - bottom || 1);
  const zero = top * scale;
  byId('chart').style.setProperty('--zero', zero + '%');
  byId('chart').innerHTML = gains.map(({seed,delta}) => {
    const color = delta < 0 ? '#bd520e' : '#08796d';
    const offset = zero - Math.max(delta, 0)*scale;
    return '<div title="Stream '+seed+' / '+fmt(delta)+' units"><b>'+ (delta/1000).toFixed(1) +
      '</b><div class="bar"><span style="background:'+color+';height:'+Math.abs(delta)*scale+
      '%;top:'+offset+'%"></span></div>'+seed+'</div>';
  }).join('');
  byId('rows').innerHTML = Object.keys(names).map(key => {
    const rows = streams.filter(r => r.policy === key);
    const cells = [mean(rows.map(r => r.hits)).toFixed(1),mean(rows.map(r => r.false_alarms)).toFixed(1),
      (100 * mean(rows.map(r => r.captured/r.fraud_total))).toFixed(2)+'%',fmt(mean(rows.map(utility)))];
    return '<tr><th scope="row">'+names[key]+'</th>'+cells.map(x => '<td>'+x+'</td>').join('')+'</tr>';
  }).join('');
}
for(const id of ['rate','cost']) byId(id).oninput = render;
byId('reset').onclick = () => {
  byId('rate').value = 50;
  byId('cost').value = 10;
  render();
};
render();


(function(){var el=document.getElementById('reviews-board');if(!el)return;var countries=el.dataset.countries.split(',');
fetch('/reviews-board.json').then(function(r){return r.json()}).then(function(d){
var cs=document.createElement('select');cs.setAttribute('aria-label','Country');countries.forEach(function(c){var o=document.createElement('option');o.value=c;o.textContent=d[c].name;cs.appendChild(o)});
var ts=document.createElement('select');ts.setAttribute('aria-label','Topic');
function topics(){ts.innerHTML='';Object.keys(d[cs.value].topics).forEach(function(t){var o=document.createElement('option');o.value=t;o.textContent=t.replace(/-/g,' ');ts.appendChild(o)})}
var list=document.createElement('ol');list.className='rb-list';
function render(){var items=d[cs.value].topics[ts.value]||[];var n=items.length>=10?10:items.length>=5?5:items.length>=3?3:items.length;
list.innerHTML=items.slice(0,n).map(function(x){return '<li><a href="'+x.url+'" rel="noopener">'+x.name+'</a> — '+x.detail+' <small>('+x.source+')</small></li>'}).join('')||'<li>Verified reviews collection in progress for this topic and country.</li>';
el.querySelector('.rb-count').textContent=n?('Top '+n+' verified listings'):'No verified listings yet';}
cs.onchange=function(){topics();render()};ts.onchange=render;topics();
el.querySelector('.rb-controls').append(cs,ts);el.appendChild(list);render();});})();

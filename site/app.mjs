const $=id=>document.getElementById(id),names={source:'Pointwise source stage',box:'Coefficient box',ellipsoid:'Gaussian ellipsoid',calibrated:'Frame calibration'},colors={source:'#9b452a',box:'#6b5b85',ellipsoid:'#365d91',calibrated:'#176b6a'};
let data,domain='recorded',method='calibrated',example,condition,position=0,timer=null,loadedNoteId=null;
const number=(n,d=2)=>Number(n).toFixed(d),pct=n=>number(100*n,1)+'%';
const polynomial=(c,t)=>c[0]+c[1]*t+c[2]*t*t/2;
const escape=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function stop(){if(timer)clearInterval(timer);timer=null;if($('play'))$('play').textContent='Play once';}
function options(){
 stop();position=0;
 if(domain==='recorded'){
  const cases=data.recorded.filter(r=>r.kind==='recorded'&&r.app===$('application').value&&r.horizon===Number($('horizon').value));
  $('example').innerHTML=cases.map((r,i)=>`<option value="${i}">Person ${r.user} · ${number(r.origin_seconds)} s${r.covered.calibrated?'':' · calibrated miss'}</option>`).join('');
  example=cases[Number($('example').value)||0];condition=data.summary.recorded.find(r=>r.horizon===Number($('horizon').value));
 }else{
  condition=data.model.find(r=>r.users===Number($('users').value)&&r.horizon===Number($('model-horizon').value)&&r.velocity===Number($('velocity').value)&&r.family===$('family').value);
  const cases=data.model_examples.filter(r=>r.condition===condition.id);
  $('model-example').innerHTML=cases.map((r,i)=>`<option value="${i}">Frame ${r.id.split('-frame')[1]}${r.covered[method]?'':' · selected method misses'}</option>`).join('');example=cases[0];
 }
 render();
}
function choose(){stop();position=0;example=domain==='recorded'?data.recorded.filter(r=>r.kind==='recorded'&&r.app===$('application').value&&r.horizon===Number($('horizon').value))[Number($('example').value)]:data.model_examples.filter(r=>r.condition===condition.id)[Number($('model-example').value)];render();}
function render(){
 if(!example){$('trace').innerHTML='<title id="trace-title">No eligible saved frame</title><desc id="trace-description">No eligible example was saved for this condition.</desc>';return;}
 const b=domain==='recorded'?example.bounds[method]:example.bounds[method][0];
 const c=domain==='recorded'?example.mean_coefficients:example.mean_coefficients[0];
 const maxStep=domain==='recorded'?example.times.length-1:40;
 position=Math.min(position,maxStep);$('position').max=maxStep;$('position').value=position;
 const times=domain==='recorded'?example.times:Array.from({length:41},(_,i)=>i*example.horizon/40);
 const observed=domain==='recorded'?example.observed_angles:times.map(t=>polynomial(example.coefficients[0],t));
 const means=times.map(t=>polynomial(c,t));
 const min=Math.min(...observed,...means,b[0]),max=Math.max(...observed,...means,b[1]);const pad=Math.max((max-min)*.12,.005),lo=min-pad,hi=max+pad;
 const X=t=>70+650*t/example.horizon,Y=a=>285-240*(a-lo)/(hi-lo);
 const path=values=>values.map((a,i)=>`${i?'L':'M'}${X(times[i]).toFixed(3)},${Y(a).toFixed(3)}`).join(' ');
 let grid='';for(let i=0;i<5;i++){let v=lo+(hi-lo)*i/4;grid+=`<line x1="70" x2="720" y1="${Y(v)}" y2="${Y(v)}" stroke="#ded8ca"/><text x="60" y="${Y(v)+4}" text-anchor="end" font-size="12" fill="#655d52">${number(v,2)}</text>`;}
 $('trace').innerHTML=`<title id="trace-title">${domain==='recorded'?'Recorded head departure angle':'Simulated first-user angular trajectory'}</title><desc id="trace-description">${escape(names[method])} spans ${number(b[0],3)} to ${number(b[1],3)} degrees. This entire ${domain==='recorded'?'recorded frame':'simulated all-user frame'} ${example.covered[method]?'is covered':'is not covered'}. Plot shows ${domain==='recorded'?'one recorded person':'the first user only; all-user coverage is evaluated separately'}.</desc>${grid}<rect x="70" y="${Y(b[1])}" width="650" height="${Y(b[0])-Y(b[1])}" fill="${colors[method]}" fill-opacity=".13"/><line x1="70" x2="720" y1="${Y(b[0])}" y2="${Y(b[0])}" stroke="${colors[method]}"/><line x1="70" x2="720" y1="${Y(b[1])}" y2="${Y(b[1])}" stroke="${colors[method]}"/><path d="${path(means)}" fill="none" stroke="#365d91" stroke-width="2" stroke-dasharray="6 4"/><path d="${path(observed)}" fill="none" stroke="#176b6a" stroke-width="3"/><line x1="${X(times[position])}" x2="${X(times[position])}" y1="35" y2="285" stroke="#302922" stroke-dasharray="3 4"/><circle cx="${X(times[position])}" cy="${Y(observed[position])}" r="6" fill="#176b6a" stroke="#fffdf8" stroke-width="2"/><text x="70" y="18" font-size="13" fill="#655d52">Angle (degrees)</text><text x="70" y="312" font-size="12" fill="#655d52">0</text><text x="720" y="312" text-anchor="end" font-size="12" fill="#655d52">${number(example.horizon*1000,0)} ms</text>`;
 $('phone-angle-range').textContent=`${number(lo,2)} to ${number(hi,2)}`;
 $('phone-time-end').textContent=`${number(example.horizon*1000,0)} ms`;
 $('clock').textContent=number(times[position]*1000,0)+' ms';$('region-legend').style.color=colors[method];
 $('plot-caption').textContent=domain==='recorded'?'Future positions are checked only at published 4 ms samples. The causal predictor uses the preceding 80 ms.':'First user shown. Continuous quadratic extrema, including turning points, determine coverage for every simulated user.';
 $('methods').innerHTML=Object.keys(names).map(m=>{
  const range=domain==='recorded'?example.bounds[m]:example.bounds[m][0];return `<div class="method"><div><strong style="color:${colors[m]}">${names[m]}</strong><span>${number(range[1]-range[0],3)}° wide</span><small>${example.covered[m]?'Whole saved frame covered':'Whole saved frame missed'}${domain==='model'?' · all users':''}</small></div><button data-method="${m}" aria-pressed="${method===m}">Show ${m==='calibrated'?'calibration':m}</button></div>`;
 }).join('');
 $('case-label').textContent=example.id;
 $('case-scope').textContent=domain==='recorded'?'A hypothetical base-station angle from real head positions. Not measured radio coverage. Source variances are borrowed from the paper, not fitted to this dataset.':'Authored Gaussian-coefficient scenario. The selected family changes errors without recalibrating the margin. Individual-user plots do not replace the all-user endpoint.';
 $('frame-status').textContent=`${number(times[position]*1000,0)} ms: ${number(observed[position],3)}°. ${observed[position]>=b[0]-1e-10&&observed[position]<=b[1]+1e-10?'This sampled point is inside.':'This sampled point is outside.'} Whole ${domain==='model'?'all-user ':''}frame: ${example.covered[method]?'covered':'missed'}.`;
 if(loadedNoteId!==example.id){try{$('review').value=localStorage.getItem('sweep-room:'+example.id)||'';$('note-status').textContent='';}catch{$('note-status').textContent='Local storage is unavailable. Export still works.';}loadedNoteId=example.id;}
 aggregate();
}
function aggregate(){
 let rows,description;
 if(domain==='recorded'){
  rows=Object.keys(names).map(m=>({m,width:condition.methods[m].participant_macro_width_degrees,coverage:condition.methods[m].participant_macro_coverage}));
  description=`At ${number(condition.horizon*1000,0)} ms, ${condition.windows.toLocaleString()} held-out windows from ${condition.heldout_users.length} people. Calibration loses ${condition.source_calibrated_paired.loss} windows and fixes ${condition.source_calibrated_paired.fix} versus the source stage. Coverage below is averaged equally across people.`;
 }else{rows=Object.keys(names).map(m=>({m,width:condition.methods[m].common_width,coverage:condition.methods[m].coverage}));description=`${condition.users} users, ${number(condition.horizon*1000,0)} ms, ${condition.velocity} degrees/s, ${condition.family}. ${condition.test_frames.toLocaleString()} held-out model frames. Coverage requires every user's continuous trajectory to fit.`;}
 $('aggregate-text').textContent=description;
 const max=Math.max(...rows.map(r=>r.width));let body='<title id="aggregate-title">Angular width and whole-frame coverage</title><desc id="aggregate-description">'+escape(description)+' The accompanying table provides exact values.</desc>';
 rows.forEach((r,i)=>{let y=45+i*60;body+=`<text x="10" y="${y}" font-size="14" fill="#302922">${names[r.m]}</text><rect x="230" y="${y-17}" width="${370*r.width/max}" height="22" fill="${colors[r.m]}"/><text x="620" y="${y}" font-size="14" fill="#302922">${number(r.width,3)}°</text><text x="740" y="${y}" font-size="14" fill="#302922">${pct(r.coverage)}</text>`;});
 body+='<text x="230" y="285" font-size="13" fill="#655d52">Angular width (degrees), zero baseline</text><text x="725" y="285" font-size="13" fill="#655d52">Coverage</text>';$('aggregate').innerHTML=body;
 $('phone-coverage').replaceChildren(...rows.map(({m,width,coverage})=>{
  const row=document.createElement('li');
  const label=document.createElement('strong');
  label.textContent=names[m];
  const value=document.createElement('span');
  value.textContent=`${number(width,3)}° wide · ${pct(coverage)} covered`;
  const track=document.createElement('span');
  track.className='phone-angle-track';
  track.setAttribute('aria-hidden','true');
  const bar=document.createElement('span');
  bar.style.width=`${100*width/max}%`;
  bar.style.backgroundColor=colors[m];
  track.append(bar);
  row.append(label,value,track);
  return row;
 }));
 $('aggregate-caption').textContent=domain==='recorded'?'Participant-average width and sampled future coverage. Bars show width only; coverage is printed separately.':'Common angular width and simulated all-user continuous-frame coverage. Gaussian calibration is frozen under the Student-t shift.';
 $('summary-table').innerHTML='<table><caption>Exact values for this condition</caption><thead><tr><th>Method</th><th>Mean width</th><th>Coverage</th></tr></thead><tbody>'+rows.map(r=>`<tr><th>${names[r.m]}</th><td>${number(r.width,6)}°</td><td>${pct(r.coverage)}</td></tr>`).join('')+'</tbody></table>';
}
function note(message){$('note-status').textContent=message;}
function act(action){
 if(action==='retry'){load(true);return;}if(!example)return;
 if(action==='play'){if(timer){stop();return;}if(matchMedia('(prefers-reduced-motion: reduce)').matches){note('Reduced motion is enabled. Use Step to inspect each position.');return;}if(position===Number($('position').max))position=0;$('play').textContent='Pause';timer=setInterval(()=>{position++;render();if(position>=Number($('position').max))stop();},100);}
 if(action==='step'){stop();position=Math.min(position+1,Number($('position').max));render();}
 if(action==='reset'){stop();position=0;render();}
 if(action==='save'){try{localStorage.setItem('sweep-room:'+example.id,$('review').value);note('Review note saved on this browser.');}catch{note('Storage failed. Export a copy instead.');}}
 if(action==='clear'){try{localStorage.removeItem('sweep-room:'+example.id);$('review').value='';note('Saved note cleared.');}catch{note('Storage is unavailable.');}}
 if(action==='export'){
  const report={project:'Sweep Room',case:example,domain,selected_method:method,position_index:position,note:$('review').value,condition_summary:condition,limitations:data.summary.limitations,sources:['https://arxiv.org/abs/2512.08162v1','https://zenodo.org/records/10836884']};
  const blob=new Blob([JSON.stringify(report,null,2)+'\n'],{type:'application/json'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='sweep-room-review.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);note('Review exported as JSON.');
 }
}
document.addEventListener('click',e=>{const action=e.target.closest('[data-action]');if(action)act(action.dataset.action);const tab=e.target.closest('[data-domain]');if(tab){domain=tab.dataset.domain;document.querySelectorAll('[data-domain]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.domain===domain)));$('recorded-controls').hidden=domain!=='recorded';$('model-controls').hidden=domain!=='model';options();}const m=e.target.closest('[data-method]');if(m){method=m.dataset.method;render();}});
document.addEventListener('change',e=>{if(['application','horizon','users','model-horizon','velocity','family'].includes(e.target.id))options();if(['example','model-example'].includes(e.target.id))choose();});
document.addEventListener('input',e=>{if(e.target.id==='position'){stop();position=Number(e.target.value);render();}});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});new IntersectionObserver(entries=>{if(!entries[0].isIntersecting)stop();}).observe($('workbench'));matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',stop);
function resumeAfterRetry(retry) {
  if (document.activeElement !== retry) return;
  const title = document.querySelector('h1');
  title.tabIndex = -1;
  title.focus();
}
async function load(retrying = false) {
 const retry = document.querySelector('[data-action="retry"]');
 if (retry.getAttribute('aria-disabled') === 'true') return;
 if (retrying) retry.setAttribute('aria-disabled', 'true');

 $('loading').hidden=false;if(!retrying)$('error').hidden=true;$('loaded').hidden=true;
 try{const response=await fetch('study.json',{cache:'no-cache'});if(!response.ok)throw Error(`HTTP ${response.status}`);data=await response.json();if(data.model.length!==36||!data.recorded.length)throw Error('Missing study records');
 $('validation-text').textContent='Independent validation checked 9,437,184 saved model decisions and all 56,903 eligible recorded windows, including raw-input hashes, causal predictors, range bounds and missing-window rules.';
 const rejected=data.ledger.reduce((a,r)=>a+r.candidate_windows-r.eligible_windows,0),candidates=data.ledger.reduce((a,r)=>a+r.candidate_windows,0);$('ledger').textContent=`${candidates.toLocaleString()} candidate windows; ${candidates-rejected} eligible; ${rejected.toLocaleString()} excluded by finite-position or continuous-interval rules. Reasons can overlap. See the repository ledger for every person/application/horizon.`;
 $('loaded').hidden=false;options();
 resumeAfterRetry(retry);$('error').hidden=true;}catch(error){$('error').hidden=false;}finally{$('loading').hidden=true;retry.removeAttribute('aria-disabled');}
}
load();

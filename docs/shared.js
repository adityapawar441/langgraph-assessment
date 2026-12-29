const $=id=>document.getElementById(id), val=id=>$(id).value
const fmt=(v,d=1)=>v==null?'—':Number(v).toFixed(d)
const mean=a=>a.length?a.reduce((s,v)=>s+v,0)/a.length:null
const tile=(title,number,detail)=>'<div class="tile"><small>'+title+'</small><strong>'+number+'</strong><div class="sub">'+detail+'</div></div>'
function select(id,title,options){return '<label>'+title+'<select id="'+id+'">'+options.map(x=>'<option>'+x+'</option>').join('')+'</select></label>'}
function table(keys,rows){return '<div class="scroll"><table><thead><tr>'+keys.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'}
function setup(html){
 $('options').innerHTML=html+'<button id="clear" type="button">Reset</button><button class="primary" type="button" id="export">Export CSV ↓</button>'
 $('options').onchange=()=>refresh()
 $('clear').onclick=()=>{$('options').reset();refresh()}
 $('options').onsubmit=e=>e.preventDefault()
 $('export').onclick=()=>{
    const rows=selected(), keys=Object.keys(rows[0])
    const csv=[keys,...rows.map(r=>keys.map(k=>r[k]))].map(r=>r.map(v=>'"'+String(v??'').replaceAll('"','""')+'"').join(',')).join('\r\n')
    const link=document.createElement('a')
    link.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}))
    link.download=document.body.className+'-selection.csv'; link.click()
    setTimeout(()=>URL.revokeObjectURL(link.href),1000)
 }
 refresh()
}
function tabs(id,labels,current,action){
 $(id).innerHTML=labels.map(x=>'<button type="button" aria-pressed="'+(current===x)+'" class="'+(current===x?'on':'')+'">'+x+'</button>').join('')
 for(const b of $(id).children)b.onclick=()=>action(b.textContent)
}
const weather=document.body.className==='weather',field=weather?'city':'symbol'
let cursor,metric,series,playing
const label=r=>weather?String(r.hour).padStart(2,'0')+':00':r.date.slice(5).replace('-','/')
const selected=()=>DATA.filter(r=>r[field]===val(field)&&r.scenario===val('scenario'))
function stop(){clearInterval(playing);playing=null;if($('play'))$('play').textContent='▶ Play'}
function refresh(){
 stop();series=selected();cursor=weather?14:series.length-1;metric=weather?'Temperature':'Price'
 $('view').innerHTML='<div class="tiles" id="stats"></div><div class="grid"><article><div class="row"><h2 id="title"></h2><div id="switch" class="key"></div></div><div id="legend" class="legend"></div><div id="plot"></div><div class="row"><div class="key"><button id="play">▶ Play</button><button id="prev" aria-label="Previous observation">←</button><button id="next" aria-label="Next observation">→</button></div><strong id="stamp"></strong></div><input class="slider" type="range" aria-label="Selected observation" min="0" max="'+(series.length-1)+'" id="cursor"><div class="scale"><span>'+label(series[0])+'</span><span>Drag to inspect</span><span>'+label(series.at(-1))+'</span></div></article><article class="ink" id="meaning" aria-live="polite"></article></div><div class="pair"><article id="comparison"></article><article id="why"></article></div><article><details><summary>View the LangGraph report for this observation</summary><pre id="raw"></pre></details><details><summary>Explore all observations in this scenario</summary><div id="all"></div></details></article>'
 $('cursor').oninput=e=>move(+e.target.value);$('prev').onclick=()=>move(cursor-1);$('next').onclick=()=>move(cursor+1)
 $('play').onclick=()=>{if(playing){stop();return}if(cursor===series.length-1)cursor=-1
 $('play').textContent='Ⅱ Pause';playing=setInterval(()=>{cursor++;draw();if(cursor===series.length-1)stop()},750)}
 $('plot').onclick=e=>{const box=$('plot').getBoundingClientRect();move(Math.round((e.clientX-box.left-margin)/span*(series.length-1)))}
 change(metric)
}
function move(n){stop();cursor=Math.min(series.length-1,Math.max(0,n));draw()}
function change(key){
 metric=key; tabs('switch',weather?['Temperature','Wind']:['Price','RSI'],metric,change)
 $('title').textContent=weather?'Hourly conditions':'40 simulated sessions'
 draw()
}
const margin=46
let span
function draw(){
 const r=series[cursor]
 $('cursor').value=cursor;$('prev').disabled=!cursor;$('next').disabled=cursor===series.length-1
 $('stamp').textContent=weather?'15 Jan 2026 · '+label(r)+' local':r.date
 $('raw').textContent=r.report
 render(r)
 chart()
}
function chart(){
 const w=$('plot').clientWidth,h=238,base=205
 span=w-margin-17
 const cols=lines(),a=cols.flatMap(([name,values])=>values)
 const rsi=metric==='RSI',pad=Math.max((Math.max(...a)-Math.min(...a))*.15,1)
 const lo=rsi?0:Math.min(...a)-pad,hi=rsi?100:Math.max(...a)+pad
 const x=i=>margin+span*i/(series.length-1),y=v=>base-(base-12)*(v-lo)/(hi-lo)
 const ticks=rsi?[0,30,50,70,100]:Array.from({length:5},(_,i)=>lo+i*(hi-lo)/4)
 const grid=ticks.map(t=>'<path stroke="#dce5ea" stroke-dasharray="4 3" d="M'+margin+' '+y(t)+'H'+(w-12)+'"/><text x="'+(margin-7)+'" y="'+(y(t)+4)+'" text-anchor="end">'+fmt(t,rsi?0:1)+'</text>').join('')
 const labels=Array.from({length:w<480?4:6},(_,i)=>Math.round(i*(series.length-1)/(w<480?3:5))).map(i=>'<text x="'+(x(i)-(i===series.length-1?6:0))+'" y="228" text-anchor="middle">'+label(series[i])+'</text>').join('')
 const shapes=cols.map(([name,v,color],k)=>{
 let path=v.map((p,i)=>(i?'L':'M')+x(i)+','+y(p)).join(' ')
 return (k?'':'<path d="'+path+' L'+x(v.length-1)+' '+base+'H'+margin+'Z" fill="url(#fade)"/>')+'<path d="'+path+'" stroke="'+color+'" stroke-linejoin="round" stroke-width="'+(k?2:3)+'" fill="none"/><circle cx="'+x(cursor)+'" cy="'+y(v[cursor])+'" r="5" fill="'+color+'" stroke="white" stroke-width="2"/>'
 }).join('')
 $('legend').innerHTML=cols.map(([name,v,color])=>'<span style="--dot:'+color+'">'+name+' <b>'+fmt(v[cursor],weather?1:2)+'</b></span>').join('')
 $('plot').innerHTML='<svg class="chart" role="img" aria-label="'+metric+' series. Use the time slider to inspect each value." viewBox="0 0 '+w+' '+h+'" font-size="11" fill="#506979"><defs><linearGradient id="fade" x2="0" y2="1"><stop stop-color="'+cols[0][2]+'" stop-opacity=".22"/><stop offset="1" stop-color="'+cols[0][2]+'" stop-opacity=".01"/></linearGradient></defs>'+grid+labels+'<path stroke="#637a87" stroke-dasharray="3 3" d="M'+x(cursor)+' 6V205"/>'+shapes+'</svg>'
}
window.addEventListener('resize',()=>{if(series)chart()})
function variants(r){return DATA.filter(v=>v[field]===r[field]&&label(v)===label(r))}
function start(){
 const unique=k=>[...new Set(DATA.map(x=>x[k]))]
 setup(select(field,weather?'Location':'Fictional ticker',unique(field))+select('scenario','Mock scenario',unique('scenario'))+(weather?select('unit','Display units',['°C · km/h','°F · mph']):''))
}

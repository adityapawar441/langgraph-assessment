const imperial=()=>val('unit').startsWith('°F')
const temp=t=>imperial()?32+t*1.8:t, speed=s=>imperial()?s*.621371:s
const degrees=()=>imperial()?'°F':'°C',unit=()=>imperial()?'mph':'km/h'
function lines(){return metric==='Temperature'?[['Temperature '+degrees(),series.map(r=>temp(r.temp)),'#1464ad']]:[['Wind '+unit(),series.map(r=>speed(r.wind)),'#087b73']]}
function render(r){
 const min=Math.min(...series.map(t=>t.temp)),max=Math.max(...series.map(t=>t.temp)),peak=Math.max(...series.map(t=>t.wind))
 const f=t=>fmt(temp(t))+degrees(),s=v=>fmt(speed(v))+' '+unit()
 $('stats').innerHTML=tile('Temperature',f(r.temp),r.category+' · '+label(r))+tile('Wind speed',s(r.wind),'Day peak '+s(peak))+tile('Daily low',f(min),label(series.find(t=>t.temp===min))+' local time')+tile('Daily high',f(max),label(series.find(t=>t.temp===max))+' local time')
 $('meaning').innerHTML='<div class="eyebrow">Agent reading · '+r.city+'</div><h2>'+r.condition+'</h2><p>At '+label(r)+' the agent classifies '+f(r.temp)+' as <b>'+r.category+'</b>. Wind is '+s(r.wind)+'.</p><hr><div class="eyebrow">What changes today?</div><p>The simulated temperature spans '+fmt((max-min)*(imperial()?1.8:1))+degrees()+'. Wind peaks at '+label(series.find(t=>t.wind===peak))+', when it reaches '+s(peak)+'.</p>'
 $('comparison').innerHTML='<h2>Same city, different conditions</h2><p>Compare the simulated reports at '+label(r)+' local time.</p>'+table(['Scenario','Temp','Wind','Condition'],variants(r).map(x=>[x.scenario,f(x.temp),s(x.wind),x.condition]))+'<p>These are independent simulations for one day. They do not predict actual conditions.</p>'
 $('why').innerHTML='<h2>What the weather agent adds</h2><p>For a field team comparing locations, the agent converts UTC to local time, translates weather codes and combines wind and temperature into a single report.</p><p>For example, switching from Fair to Windy shows why temperature alone can miss a change in conditions.</p><div class="note">The live workflow estimates a city from an IP address. This demo replaces both API calls with mock data. No visitor location is collected by the agent.</div><p>Temperature bands in °C: cold below 10, cool 10–&lt;18, comfortable 18–&lt;26, warm 26–&lt;32 and hot from 32. Raw reports and CSV use metric units.</p>'
 $('all').innerHTML=table(['Local time','Temp','Wind','Condition','Band'],series.map(x=>[label(x),f(x.temp),s(x.wind),x.condition,x.category]))
}
start()
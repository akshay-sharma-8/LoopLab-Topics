'use strict';
const $=id=>document.getElementById(id);
const icon=name=>'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">'+icons[name]+'</svg>';
document.querySelectorAll('[data-i]').forEach(el=>el.outerHTML=icon(el.dataset.i));
document.querySelectorAll('button[title]').forEach(el=>el.setAttribute('aria-label',el.title));
const esc=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const fmt=v=>typeof v==="string"?JSON.stringify(v):JSON.stringify(v).replaceAll(',',', ');
const read=(k,d)=>{try{return JSON.parse(localStorage.getItem('looplab:'+k))??d}catch{return d}};
let toastTimer;
function toast(t){clearTimeout(toastTimer);$('toast').textContent=t;$('toast').hidden=false;toastTimer=setTimeout(()=>$('toast').hidden=true,2700)}
function save(k,v){try{localStorage.setItem('looplab:'+k,JSON.stringify(v));return true}catch{toast('Browser storage full or unavailable. Copy your code before closing.');return false}}
let problems,token,editor,id=read('problem',0),lang=read('lang','java'),p,tests,idx=0,loading=false,busy=false,output=null,tab='cases',side='desc',serial=0;
let historyLog=read('history',[]),stars=read('stars',[]),solved=read('solved',[]),prefs=read('prefs',{size:15,spaces:4,wrap:true});
const key=()=>id+'-'+lang;
function theme(light){document.body.classList.toggle('light',light);$('theme').innerHTML=icon(light?'Moon':'Sun');save('light',light)}
theme(read('light',false));
$('theme').onclick=()=>theme(!document.body.classList.contains('light'));
const nameOf=q=>({array:'nums',int:'n',str:'s'})[q.input];
const raw=(v,type)=>type==='str'?String(v):fmt(v);
const initialCase=t=>({nums:raw(t.nums,p.input),arg:String(t.arg??''),expected:t.expected,answer:raw(t.expected,p.kind)});
function startCode(){
 const j={array:'int[]',int:'int',str:'String',void:'void',bool:'boolean'};
 const py={array:'List[int]',int:'int',str:'str',void:'None',bool:'bool'};
 const arg=nameOf(p);
 if(lang==='java')return 'import java.util.*;\n\nclass Solution {\n    public '+j[p.kind]+' '+p.method+'('+j[p.input]+' '+arg+(p.param?', int '+p.param:'')+') {\n        // Write your code here\n        '+({array:'return new int[0];',int:'return 0;',str:'return "";',bool:'return false;',void:''})[p.kind]+'\n    }\n}';
 return 'from typing import List\n\nclass Solution:\n    def '+p.method+'(self, '+arg+': '+py[p.input]+(p.param?', '+p.param+': int':'')+') -> '+py[p.kind]+':\n        # Write your code here\n        pass';
}
function draft(){
 if(id===0 && lang==='java')return 'import java.util.*;\n\nclass Solution {\n    public int secondLargest(int[] nums) {\n        Arrays.sort(nums);\n        return nums[nums.length - 2];\n    }\n}';
 return startCode()
}
function settings(){
 document.documentElement.style.setProperty('--size',prefs.size+'px');
 editor.setOption('indentUnit',prefs.spaces);editor.setOption('tabSize',prefs.spaces);
 editor.setOption('lineWrapping',prefs.wrap);$('spaces').textContent='Spaces: '+prefs.spaces;
 editor.refresh()
}
function init(){
 editor=CodeMirror($('edit'),{lineNumbers:true,autoCloseBrackets:true,matchBrackets:true,styleActiveLine:true,indentWithTabs:false,
 screenReaderLabel:'Solution code',extraKeys:{'Ctrl-Enter':()=>run(false),'Cmd-Enter':()=>run(false),'Ctrl-/':'toggleComment','Cmd-/':'toggleComment',
 Tab:cm=>cm.somethingSelected()?cm.indentSelection('add'):cm.replaceSelection(' '.repeat(prefs.spaces)),'Shift-Tab':cm=>cm.indentSelection('subtract'),Esc:()=> $('run').focus()}});
 settings();
 new ResizeObserver(()=>editor.refresh()).observe($('edit'));
 editor.on('cursorActivity',()=>{let c=editor.getCursor();$('pos').textContent='Ln '+(c.line+1)+', Col '+(c.ch+1)});
 editor.on('change',()=>{if(!loading){clearTimeout(delay);delay=setTimeout(analyze,250);
 $('save').innerHTML=save(key(),editor.getValue())?icon('CheckCheck')+'Saved locally':'Unsaved';
 if(output){output=null;if(tab==='results')viewTests('cases')}
 }});
 openProblem(problems[id]?id:0);
}
function openProblem(n){
 id=n;p=problems[id];save('problem',id);save('lang',lang);
 idx=0;output=null;serial++;
 tests=read('cases'+id,p.samples.map(initialCase));
 $('prev').disabled=id===0;$('next').disabled=id===problems.length-1;
 $('lang').value=lang;
 $('langIcon').innerHTML=lang==='java'?icon('Coffee')+'Java':icon('Braces')+'Python';
 loading=true;
 editor.setOption('mode',lang==='java'?'text/x-java':'python');
 const code=read(key(),draft());editor.setValue(code);editor.clearHistory();editor.scrollTo(0,0);loading=false;
 $('save').innerHTML=read(key(),null)!==null?icon('CheckCheck')+'Saved locally':(id===0&&lang==='java'?'Previous attempt':'Starter code');
 document.title=p.title+' · LoopLab';
 renderSide('desc');viewTests(hosted?'analysis':'cases');analyze();
}
function arrayInfo(t){
 return nameOf(p)+' = '+fmt(t.nums)+(p.param?', '+p.param+' = '+t.arg:'')
}
function renderSide(which){
 side=which;const box=$('body');
 for(const t of ['desc','history'])$(t).classList.toggle('active',side===t);
 $('bookmark').classList.toggle('marked',stars.includes(id));$('bookmark').setAttribute('aria-pressed',stars.includes(id));
 box.scrollTop=0;
 if(side==='history'){
 const items=historyLog.filter(x=>x.id===id);
 box.innerHTML='<h2>'+esc(p.title)+'</h2>'+(items.length?'':'<p style="margin-top:16px">Submit a solution to see its results and code here.</p>')+items.map((x,j)=>'<details class="result"><summary><span class="'+(x.ok?'good':'bad')+'">'+esc(x.score)+'</span> · '+(x.lang==='java'?'Java':'Python')+icon('ChevronDown')+'</summary><p class="muted">'+new Date(x.date).toLocaleString()+'</p><pre>'+esc(x.code)+'</pre><button class="secondary" data-restore="'+j+'">Restore code</button></details>').join('');
 box.querySelectorAll('[data-restore]').forEach(b=>b.onclick=()=>confirmAction('Restore this submission?','This replaces the current '+items[b.dataset.restore].lang+' draft.','Restore',()=>{const x=items[b.dataset.restore];lang=x.lang;openProblem(id);editor.setValue(x.code)}));return
 }
 const details=[
 ['The largest value is 40. The next distinct value is 30.','Both copies of 5 count as one value, so the answer is 3.'],
 ['The same array now reads from right to left.','A single element stays in place.'],
 ['The values run from 1 through 6, with 3 missing.','The first value in the range is missing.'],
 ['The non-zero values stay in their original order.','Both zeroes move behind 1.'],
 ['The values at indices 0 and 1 add up to 9.','The values at indices 1 and 2 add up to 6.'],
 ['The last three elements move to the front.','Four shifts on three elements equal one right shift.'],
 ['The segment [4, -1, 2, 1] has a sum of 6.','A subarray must contain at least one value.'],
 ['The number 2 occurs four times in seven positions.','Two of the three elements are 3.'],
 ['All zeroes come first, followed by ones and twos.','Each value appears exactly once.'],
 ['The first output is 2 × 3 × 4 = 24.','Only the product excluding the zero can be non-zero.']
 ][id];
 const insight=['Aim for O(n) time and O(1) extra space.','Use O(1) extra space.','Use O(n) time and O(1) extra space.','Keep the order of non-zero values.','Do not use the same index twice.','Use O(1) extra space.','The answer fits a signed 32-bit integer.','Aim for O(1) extra space.','Try a single pass.','All output values fit signed 32-bit integers.'][id];
 const text=esc(p.text).replace(/\b(nums|target|n|k|s)\b/g,'<code>$1</code>').replace('second-largest distinct','<strong>second-largest distinct</strong>');
 box.innerHTML='<h1>'+(id+1)+'. '+esc(p.title)+'</h1><div class="tags">'+difficulty(id)+'<span class="pill">'+icon('Layers')+esc(p.topic)+'</span>'+(solved.includes(id)?'<span class="pill good">Solved</span>':'')+'</div><p>'+text+'</p>'+
 p.samples.slice(0,2).map((t,j)=>'<h3>Example '+(j+1)+'</h3><div class="example"><div class="io"><span>Input</span>'+esc(arrayInfo(t))+'</div><div class="io"><span>Output</span><b>'+esc(fmt(t.expected))+'</b></div>'+
 (id===0&&j===0?'<div class="diagram">'+t.nums.map((x,k)=>'<div class="cell '+(x===t.expected?'win':'')+'"><b>'+x+'</b><em>'+k+'</em></div>').join('')+'</div>':'')+(details?'<p>'+details[j]+'</p>':'')+'</div>').join('')+
 (insight?'<h3>Constraints</h3><ul><li><code>'+[2,0,1,0,2,1,1,1,0,2][id]+' ≤ nums.length ≤ 500</code></li><li>'+insight+'</li></ul>':'<h3>Method</h3><p><code>'+p.method+'('+nameOf(p)+(p.param?', '+p.param:'')+')</code> returns '+({int:'an integer',str:'a string',array:'an integer array',bool:'a boolean'})[p.kind]+'.</p>')+
 (p.hint?'<hr><details><summary>'+icon('Lightbulb')+'Hint'+icon('ChevronDown')+'</summary><p>'+esc(p.hint)+'</p></details>':'');
}
const difficulty=n=>'<span class="pill '+problems[n].difficulty.toLowerCase()+'">'+problems[n].difficulty+'</span>';
function modal(title,content){
 $('dialog').classList.remove('wide');$('modalBody').onchange=null;
 $('dialogTitle').textContent=title;$('modalBody').innerHTML=content;
 if(!$('dialog').open)$('dialog').showModal()
}
function closeModal(){$('dialog').close()}
$('close').onclick=closeModal;
$('dialog').onclick=e=>{if(e.target===$('dialog')&&e.clientX<$('dialog').getBoundingClientRect().left)closeModal()};
function confirmAction(title,message,verb,fn){
 modal(title,'<p>'+message+'</p><div class="group" style="justify-content:flex-end"><button id="cancel">Cancel</button><button class="primary" id="accept">'+verb+'</button></div>');
 $('cancel').onclick=closeModal;$('accept').onclick=()=>{closeModal();fn()}
}
$('list').onclick=$('profile').onclick=list;
$('settings').onclick=()=>{
 modal('Editor settings','<label class="prefrow">Font size<select class="pref" id="fs">'+[13,14,15,16,17,18,20,22].map(x=>'<option value="'+x+'">'+x+' px</option>').join('')+'</select></label><label class="prefrow">Indent size<select class="pref" id="indent"><option value="2">2 spaces</option><option value="4">4 spaces</option></select></label><label class="prefrow">Wrap long lines<input type="checkbox" id="wrap" style="width:auto"></label><hr><p>Ctrl / ⌘ + Enter runs your tests. Ctrl / ⌘ + / toggles comments. Esc leaves the editor.</p><p>Code runs on your computer with your permissions. Use only code you trust.</p><button id="zero" class="secondary">Reset stopwatch</button>');
 $('fs').value=prefs.size;$('indent').value=prefs.spaces;$('wrap').checked=prefs.wrap;
 $('zero').onclick=()=>{stamp=null;seconds=0;tick();closeModal()};
 $('modalBody').onchange=()=>{if(!$('fs'))return;prefs={size:+$('fs').value,spaces:+$('indent').value,wrap:$('wrap').checked};settings();save('prefs',prefs)}
};
$('bookmark').onclick=()=>{stars=stars.includes(id)?stars.filter(n=>n!==id):stars.concat(id);save('stars',stars);$('bookmark').classList.toggle('marked',stars.includes(id));$('bookmark').setAttribute('aria-pressed',stars.includes(id));toast(stars.includes(id)?'Bookmarked':'Bookmark removed')};
$('prev').onclick=()=>openProblem(id-1);$('next').onclick=()=>openProblem(id+1);
$('lang').onchange=e=>{lang=e.target.value;openProblem(id)};
$('desc').onclick=()=>renderSide('desc');$('history').onclick=()=>renderSide('history');
$('reset').onclick=()=>confirmAction('Reset code?','Replace this draft with the empty starter for '+esc(p.title)+'?','Reset',()=>editor.setValue(startCode()));
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(editor.getValue());toast('Code copied')}catch{editor.focus();editor.execCommand('selectAll');toast('Code selected. Press Ctrl or ⌘ + C.')}};
$('focus').onclick=()=>{$('focus').innerHTML=icon(document.querySelector('main').classList.toggle('focus')?'Minimize':'Maximize')};
function fold(flag){document.querySelector('.workspace').classList.toggle('collapsed',flag);$('fold').innerHTML=icon(flag?'ChevronUp':'ChevronDown')}
$('fold').onclick=()=>fold(!document.querySelector('.workspace').classList.contains('collapsed'));
for(const name of ['vertical','horizontal']){
 const el=$(name);
 el.onpointerdown=e=>{
 el.setPointerCapture(e.pointerId);const vert=name==='vertical';const r=el.parentElement.getBoundingClientRect();
 el.onpointermove=ev=>{
 const amount=vert?Math.min(r.width-455,Math.max(340,ev.clientX-r.left-18)):Math.max(175,Math.min(r.height-225,r.bottom-ev.clientY-6));
 el.parentElement.style.setProperty(vert?'--left':'--bottom',100*amount/(vert?r.width:r.height)+'%');
 };el.onlostpointercapture=()=>el.onpointermove=null
 };
 el.ondblclick=()=>el.parentElement.style.removeProperty(name==='vertical'?'--left':'--bottom')
}
let stamp=null,seconds=0;
function tick(){const total=Math.floor(seconds+(stamp?(Date.now()-stamp)/1000:0));$('time').textContent=String(Math.floor(total/60)).padStart(2,'0')+':'+String(total%60).padStart(2,'0');$('clock').classList.toggle('good',!!stamp)}
$('clock').onclick=()=>{if(stamp){seconds+=(Date.now()-stamp)/1000;stamp=null}else stamp=Date.now();tick()};
setInterval(tick,1000);
async function api(data){
 const res=await fetch('/api/run',{method:'POST',headers:{'Content-Type':'application/json','X-LoopLab':token},body:JSON.stringify(data)});
 const out=await res.json();
 if(out.error)throw Error(out.error);
 return out
}
function parse(t){
 const nums=typed(t.nums,p.input);
 let arg=null;
 if(p.param){if(!/^-?\d+$/.test(t.arg.trim()))throw Error('Enter an integer for '+p.param+'.');arg=Number(t.arg)}
 const info={nums,arg};
 if(p.custom){
   const sample=p.samples.find(s=>fmt(s.nums)===fmt(nums));
   info.expected=sample?sample.expected:typed(t.answer??'',p.kind);
 }
 return info
}
let wait;
function updateExpected(){
 const t=tests[idx],el=$('expect'),n=id,input=t.nums+'|'+t.arg;
 clearTimeout(wait);
 if(p.custom){
  let match;
  try{match=p.samples.find(s=>fmt(s.nums)===fmt(typed(t.nums,p.input)))}catch{}
  $('answer').readOnly=!!match;
  if(match)$('answer').value=t.answer=raw(match.expected,p.kind);
  return
 }
 if(t.expected!==undefined){el.textContent=fmt(t.expected);return}
 el.textContent='…';
 wait=setTimeout(async()=>{
 try{
 const data=await api({action:'check',id:n,test:parse(t)});
 if(t.nums+'|'+t.arg!==input)return;
 t.expected=data.expected;el.className='';el.textContent=fmt(t.expected)
 }catch(e){el.textContent=e.message;el.className='bad'}
 },240)
}
function viewTests(which){
 tab=which;fold(false);
 for(const t of ['analysis','cases','results'])$(t).classList.toggle('active',t===tab);
 const box=$('test');box.scrollTop=0;
 if(tab==='analysis'){analyze();return}
 if(tab==='results'&&hosted){box.innerHTML='<div class="setup"><b>Run LoopLab on your computer</b><div class="getLocal"><a class="download" href="https://github.com/akshay-sharma-8/LoopLab-Local/archive/refs/heads/main.zip">Download ZIP</a><a href="https://github.com/akshay-sharma-8/LoopLab-Local" target="_blank" rel="noopener">View on GitHub ↗</a></div><p>Extract the ZIP. With Python 3.9+ installed, open <code>Start.bat</code> on Windows or run <code>python3 server.py</code> in the extracted folder on macOS or Linux. Java exercises also need JDK 17+.</p><p>Export your draft and paste it into the local editor. Only run code you trust.</p></div>';return}
 if(tab==='results'){showResults();return}
 const t=tests[idx];
 box.innerHTML='<div class="casebar">'+tests.map((x,n)=>'<button class="'+(idx===n?'selected':'')+'" data-case="'+n+'">Case '+(n+1)+'</button>').join('')+'<button class="add" id="add" title="Add test case" aria-label="Add test case">'+icon('Plus')+'</button>'+(idx>=p.samples.length?'<button id="remove" class="end" aria-label="Delete test case" title="Delete case">'+icon('Trash2')+'</button>':'<button id="restoreCase" class="end" aria-label="Restore example" title="Restore example">'+icon('RotateCcw')+'</button>')+'</div>'+
 '<div class="fields '+(p.param?'two':'')+'"><label class="field">'+nameOf(p)+' =<input id="nums" autocomplete="off" spellcheck="false" maxlength="7000" placeholder="'+example(p.input)+'" value="'+esc(t.nums)+'"></label>'+
 (p.param?'<label class="field">'+p.param+' =<input id="arg" autocomplete="off" maxlength="12" value="'+esc(t.arg)+'"></label>':'')+'</div>'+(p.custom?'<label class="field answer">Expected output<input id="answer" value="'+esc(t.answer??'')+'" placeholder="'+example(p.kind)+'"></label>':'<div class="expected">Expected output <code id="expect"></code></div>');
 box.querySelectorAll('[data-case]').forEach(b=>b.onclick=()=>{idx=+b.dataset.case;viewTests('cases')});
 const storeCases=()=>{save('cases'+id,tests);output=null};
 $('add').onclick=()=>{if(tests.length>=15)return toast('Up to 15 cases per problem');tests.push({nums:'',arg:p.param?String(p.samples[0].arg):''});idx=tests.length-1;storeCases();viewTests('cases');$('nums').focus()};
 if($('remove'))$('remove').onclick=()=>{tests.splice(idx,1);idx--;storeCases();viewTests('cases')};
 if($('restoreCase'))$('restoreCase').onclick=()=>{const s=p.samples[idx];tests[idx]=initialCase(s);storeCases();viewTests('cases')};
 for(const f of ['nums','arg','answer'])if($(f))$(f).oninput=e=>{t[f]=e.target.value;delete t.expected;storeCases();updateExpected()};
 updateExpected()
}
function showResults(){
 const box=$('test');
 if(!output){box.innerHTML='<p class="muted">'+(busy?'Running your code…':'Run your cases or submit to check the full suite.')+'</p>';return}
 if(output.error){box.innerHTML='<h2 class="bad">Could not run</h2><pre>'+esc(output.error)+'</pre>';return}
 const {rows,elapsed,console:logs,submit}=output;
 const passed=rows.filter(r=>r.passed).length,ok=passed===rows.length,first=ok?0:rows.findIndex(r=>!r.passed);
 box.innerHTML='<div class="row"><strong class="'+(ok?'good':'bad')+'">'+(ok?(submit?'Accepted':'All passed'):'Check your code')+' · '+passed+'/'+rows.length+'</strong><span class="muted">'+elapsed+' ms total</span></div>'+
 rows.map((r,j)=>'<details class="result" '+(j===first?'open':'')+'><summary class="'+(r.passed?'good':'bad')+'">'+icon(r.passed?'CircleCheck':'CircleX')+'Case '+(j+1)+'<small>'+(r.passed?'Passed':'Failed')+'</small>'+icon('ChevronDown')+'</summary><pre>'+esc(arrayInfo(r))+'\nExpected   '+esc(fmt(r.expected))+'\nActual     '+esc(r.error||fmt(r.actual))+'</pre></details>').join('')+
 (logs?'<h3>Console</h3><pre>'+esc(logs)+'</pre>':'');
}
async function run(submit){
 if(busy||!editor)return;
 if(hosted)return $('submit').click();
 let cases=[];
 if(!submit)for(const [n,t] of tests.entries()){
 try{cases.push(parse(t))}catch(e){idx=n;viewTests('cases');toast('Case '+(n+1)+' · '+e.message);return}
 }
 const seq=++serial,code=editor.getValue(),before=JSON.stringify(cases),n=id,l=lang;
 busy=true;output=null;$('run').disabled=$('submit').disabled=true;
 const btn=submit?$('submit'):$('run'),label=btn.innerHTML;btn.textContent=submit?'Checking…':'Running…';viewTests('results');
 let data;
 try{data=await api({action:submit?'submit':'run',id,code,lang,cases});data.submit=submit}
 catch(e){data={error:e.message}}
 finally{busy=false;btn.innerHTML=label;$('run').disabled=$('submit').disabled=false}
 if(submit){
 const ok=!!data.rows&&data.rows.every(r=>r.passed);
 const score=data.rows?data.rows.filter(r=>r.passed).length+'/'+data.rows.length+' passed':'Run error';
 historyLog.unshift({id:n,lang:l,code,date:Date.now(),ok,score});historyLog=historyLog.slice(0,40);save('history',historyLog);
 if(ok&&!solved.includes(n)){solved.push(n);save('solved',solved)}
 if(n===id){const offset=$('body').scrollTop;renderSide(side);$('body').scrollTop=offset}
 }
 if(seq!==serial)return;
 let dirty=editor.getValue()!==code;
 if(!submit){try{dirty=dirty||JSON.stringify(tests.map(parse))!==before}catch{dirty=true}}
 output=dirty?{error:'Draft or cases changed. Run again for current results.'}:data;
 if(tab==='results')showResults()
}
$('cases').onclick=()=>viewTests('cases');$('results').onclick=()=>viewTests('results');
$('run').onclick=()=>run(false);$('submit').onclick=()=>run(true);
const hosted=!['localhost','127.0.0.1'].includes(location.hostname);
let delay;
function analyze(){
 const src=editor.getValue();
 const result=estimate(src,lang,p.method);
 $('metric').textContent=result.time||'Estimate';
 if(tab!=='analysis')return;
 const {time,degree,log,reason}=result;
 const curve=n=>Math.pow(n,degree)*(log?Math.log2(n):1);
 const points=time?Array.from({length:80},(_,i)=>[i*3,78-70*curve(i+1)/curve(80)].join(',')).join(' '):'';
 const chart=time?'<div class="growth"><svg viewBox="0 0 240 86" role="img" aria-label="Relative work as input grows from 1 to 80"><defs><linearGradient id="fill" x2="0" y2="1"><stop stop-color="currentColor" stop-opacity=".38"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/></linearGradient></defs><path d="M0 8H240M0 43H240M0 78H240" stroke="currentColor" opacity=".18" stroke-dasharray="3 4"/><polygon points="0,82 '+points+' 237,82" fill="url(#fill)"/><polyline fill="none" stroke="currentColor" stroke-width="2.5" points="'+points+'"/><circle cx="237" cy="8" r="3" fill="currentColor"/></svg><div>Input size <span>1 → 80</span></div></div>':'';
 const tip=id===0&&/nums\s*\[\s*nums.length\s*-\s*2\s*\]/.test(src)?'<aside><b>Edge case</b> Try [5, 5, 3, 2]. The second distinct value is 3. Track two distinct maxima in one pass.</aside>':'';
 $('test').innerHTML='<div class="report"><div><small>ESTIMATED TIME</small><strong>'+(time||'Unknown')+'</strong><p>'+reason+'</p></div>'+chart+'</div>'+tip+'<div class="caveat">Pattern estimate only · n is input size. Loop bounds, library calls and recursion can change the result.</div>';
}
function notes(){
 modal('My notes','<p></p><textarea id="memo" rows="8" placeholder="Record your approach, edge cases or a better solution…"></textarea><small id="noteState">Private to this browser · Saved per problem</small>');
 $('modalBody').querySelector('p').textContent=p.title;
 const key='notes-'+p.method;
 $('memo').value=read(key,'');
 $('memo').oninput=()=>{$('noteState').textContent=save(key,$('memo').value)?'Saved in this browser':'Unable to save'};
 $('memo').focus();
}
$('analysis').onclick=$('metric').onclick=()=>viewTests('analysis');
$('notes').onclick=notes;
if(hosted){
 document.body.classList.add('online');
 $('run').innerHTML=icon('FileText')+'Export';
 $('submit').innerHTML=icon('CodeXml')+'Analyze';
 for(const name of ['run','submit']){
  const button=$(name);
  button.title=name==='run'?'Download solution file':'Estimate time complexity (Ctrl or Cmd + Enter)';
  button.setAttribute('aria-label',button.title);
 }
 $('run').onclick=()=>{
  const link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob([editor.getValue()],{type:'text/plain'}));
  link.download=lang==='java'?'Solution.java':'solution.py';
  link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);
 };
 $('submit').onclick=()=>{viewTests('analysis');$('test').scrollIntoView({block:'nearest'})};
 $('results').innerHTML=icon('SquareTerminal')+'Local setup';
}

fetch('/api/session').then(r=>r.json()).then(data=>{sync(data);init()}).catch(e=>{$('body').innerHTML='<p>Open LoopLab through the local Python server. Refresh if the server was restarted.</p><pre>'+esc(e.message)+'</pre>'});

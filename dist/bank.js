'use strict';
let packs=[],savingQuestions=false;
function sync(data){
 if(data.token)token=data.token;
 problems=data.problems;packs=data.packs;
 $('next').disabled=id>=problems.length-1;
}
async function refreshBank(){
 try{const response=await fetch('/api/session');sync(await response.json());return true}
 catch{toast('Could not refresh. Check the local server.');return false}
}
function typed(s,kind){
 if(kind==='str')return s;
 let v;
 try{v=JSON.parse(s)}catch{throw Error('Enter a valid value like '+example(kind)+'.')}
 if(kind==='int'&&!Number.isInteger(v)||kind==='array'&&(!Array.isArray(v)||!v.every(Number.isInteger))||kind==='bool'&&typeof v!=='boolean')
 throw Error('Expected '+example(kind)+'.');
 return v
}
function example(kind){return {int:'42',array:'[1, 2, 3]',str:'Text without quotes',bool:'true or false'}[kind]}
function topics(){return [...new Set(problems.map(q=>q.topic))]}
function pick(n){closeModal();openProblem(n);document.querySelector('main').classList.remove('focus');$('focus').innerHTML=icon('Maximize')}
async function list(){
 await refreshBank();
 modal('Problems','<div class="row library-row"><span class="muted">'+solved.filter(i=>problems[i]).length+' of '+problems.length+' solved</span><button class="secondary" id="toTerminal">'+icon('SquareTerminal')+'Add questions</button></div><div class="filters"><input type="search" placeholder="Find a problem…" id="query" aria-label="Find a problem"><select aria-label="Topic" class="pref" id="topicFilter"><option value="">All topics</option>'+topics().map(v=>'<option>'+esc(v)+'</option>').join('')+'</select></div><div id="groups"></div>');
 $('dialog').classList.add('wide');$('dialog').scrollTop=0;
 function draw(){
  const term=$('query').value.toLowerCase().trim(),filter=$('topicFilter').value;
  $('groups').innerHTML=topics().map(t=>{
   if(filter&&t!==filter)return '';
   const ns=problems.map((q,n)=>n).filter(n=>problems[n].topic===t&&(problems[n].title+' '+t+' '+(n+1)).toLowerCase().includes(term));
   return ns.length?'<h3 class="topicHeading">'+esc(t)+' <small>'+ns.filter(n=>solved.includes(n)).length+' / '+ns.length+'</small></h3>'+ns.map(n=>'<button class="choice '+(n===id?'selected':'')+'" data-num="'+n+'"><span class="'+(solved.includes(n)?'good':'muted')+'">'+icon(solved.includes(n)?'CircleCheck':'CircleDashed')+'</span><span class="ptitle">'+(n+1)+'. '+esc(problems[n].title)+'</span>'+(stars.includes(n)?icon('Bookmark'):'')+difficulty(n)+'</button>').join(''):''
  }).join('')||'<p>No matching problems.</p>';
  $('groups').querySelectorAll('button').forEach(b=>b.onclick=()=>pick(+b.dataset.num));
 }
 $('topicFilter').onchange=$('query').oninput=draw;
 $('toTerminal').onclick=terminal;draw()
}
async function addQuestions(data){
 if(savingQuestions)return;
 savingQuestions=true;
 const notice=$('notice');notice.className='muted';notice.textContent='Saving…';
 try{
  const result=await api(data);sync(result);
  if(result.added.length){
   if(notice.isConnected&&$('dialog').open)pick(result.added[0]);
   toast(result.added.length+' added to Problems'+(result.skipped?' · '+result.skipped+' duplicates skipped':''));
  }else{notice.textContent='Already in Problems. No duplicates added.'}
 }catch(e){notice.textContent=e.message;notice.className='bad'}
 finally{savingQuestions=false}
}
async function terminal(){
 await refreshBank();
 const left=packs.reduce((n,x)=>n+x.size-x.added,0);
 modal('Question terminal','<div class="command"><span>'+icon('Terminal')+'</span><input id="cmd" aria-label="Question command" placeholder="add strings" autocomplete="off" spellcheck="false"><button class="primary" id="go">Run</button></div>'+
 '<div class="muted examples">Commands <code>list</code> <code>add strings</code> <code>add all</code> <code>new</code></div>'+
 '<div class="row packHead"><h3>Topic packs</h3><button id="all" class="secondary" '+(!left?'disabled':'')+'>'+(left?'Add all '+left:'All added')+'</button></div>'+
 '<div class="packGrid">'+packs.map((x,j)=>'<div class="pack"><div class="row"><strong>'+esc(x.topic)+'</strong><button data-key="'+x.key+'" class="'+(x.added===x.size?'done':'plusBtn')+'" aria-label="'+(x.added===x.size?'Open ':'Add ')+esc(x.topic)+'">'+(x.added===x.size?icon('Check')+'Open':icon('Plus')+'Add '+(x.size-x.added))+'</button></div><div class="muted">'+x.titles.map(esc).join(' · ')+'</div></div>').join('')+'</div>'+
 '<div id="notice" role="status"></div><div class="row manage"><button class="secondary" id="import">'+icon('Upload')+'Import JSON</button><button id="newProblem" class="primary">'+icon('Plus')+'New question</button></div><input id="file" hidden type="file" accept=".json,application/json">');
 $('dialog').classList.add('wide');$('dialog').scrollTop=0;
 const add=topic=>addQuestions({action:'install',topic});
 $('all').onclick=()=>add('all');
 $('modalBody').querySelectorAll('[data-key]').forEach(b=>b.onclick=()=>{
  const x=packs.find(item=>item.key===b.dataset.key);
  if(x.added===x.size)pick(problems.findIndex(q=>q.pack===x.key));else add(x.key)
 });
 $('newProblem').onclick=newQuestion;
 $('import').onclick=()=>$('file').click();
 $('file').onchange=async e=>{
  const f=e.target.files[0];if(!f)return;
  const notice=$('notice');
  try{
   if(f.size>180000)throw Error('Choose a JSON file under 180 KB.');
   const spec=JSON.parse(await f.text());
   await addQuestions({action:'create',spec})
  }catch(err){notice.textContent=err.message;notice.className='bad'}
  e.target.value=''
 };
 $('go').onclick=()=>{
  const cmd=$('cmd').value.trim().toLowerCase().replace(/^python3?\s+questions\.py\s+/,'');
  if(cmd==='list')return list();
  if(cmd==='new')return newQuestion();
  if(cmd==='import')return $('file').click();
  if(cmd.startsWith('add '))return add(cmd.slice(4).trim());
  $('notice').textContent='Use list, new, import or add followed by a topic name.'; $('notice').className='bad'
 };
 $('cmd').onkeydown=e=>{if(e.key==='Enter')$('go').click()};
 if(innerWidth>650)$('cmd').focus()
}
function newQuestion(){
 const types='<option value="array">Integer array</option><option value="int">Integer</option><option value="str">String</option>';
 modal('New question','<div class="questionForm"><label>Question title<input id="qtitle" maxlength="85" placeholder="Count even numbers"></label>'+
 '<div class="pair"><label>Topic<input list="topics" id="qtopic" maxlength="36" placeholder="Choose or type a topic" value="'+esc(p.topic)+'"><datalist id="topics">'+topics().map(t=>'<option value="'+esc(t)+'"></option>').join('')+'</datalist></label>'+
 '<label>Difficulty<select class="pref" id="qlevel"><option>Easy</option><option>Medium</option><option>Hard</option></select></label></div>'+
 '<label>Description<textarea rows="3" maxlength="2500" id="qdesc" placeholder="What should solve return?"></textarea></label>'+
 '<label>Hint (optional)<input id="qhint" maxlength="500"></label>'+
 '<div class="pair"><label>Input type<select class="pref" id="qin">'+types+'</select></label><label>Return type<select class="pref" id="qout">'+types+'<option value="bool">Boolean</option></select></label></div>'+
 '<div class="row"><strong>Test cases</strong><button class="secondary" id="more">'+icon('Plus')+'Test</button></div>'+
 '<div class="muted">The first three tests are examples. Submit checks all saved tests.</div><div id="qtests"></div>'+
 '<div id="notice" role="status"></div><div class="row"><button id="back">Cancel</button><button class="primary" id="create">Save &amp; open</button></div></div>');
 $('dialog').classList.add('wide');$('dialog').scrollTop=0;$('qout').value='int';
 const placeholders=()=>{
  $('qtests').querySelectorAll('.qrow').forEach((row,j)=>{
   const fields=row.querySelectorAll('input');
   fields[0].placeholder=example($('qin').value);fields[1].placeholder=example($('qout').value);
   row.querySelector('button').disabled=$('qtests').children.length===1
  });
  $('more').disabled=$('qtests').children.length>=15
 };
 $('qin').onchange=$('qout').onchange=placeholders;
 $('more').onclick=()=>{
  const row=document.createElement('div');row.className='qrow';
  row.innerHTML='<label>Input<input maxlength="7000"></label><label>Expected<input maxlength="7000"></label><button aria-label="Remove test">'+icon('Trash2')+'</button>';
  row.querySelector('button').onclick=()=>{row.remove();placeholders()};
  $('qtests').appendChild(row);placeholders()
 };
 $('more').click();$('back').onclick=terminal;
 $('create').onclick=()=>{
  try{
   const spec={title:$('qtitle').value,topic:$('qtopic').value,difficulty:$('qlevel').value,description:$('qdesc').value,hint:$('qhint').value,input:$('qin').value,output:$('qout').value};
   if(!spec.title.trim()||!spec.topic.trim()||!spec.description.trim())throw Error('Enter a title, topic and description.');
   spec.tests=Array.from($('qtests').children,(row,j)=>{
    const [x,y]=row.querySelectorAll('input');
    try{return {input:typed(x.value,spec.input),expected:typed(y.value,spec.output)}}
    catch(err){throw Error('Test '+(j+1)+' · '+err.message)}
   });
   addQuestions({action:'create',spec})
  }catch(e){$('notice').textContent=e.message;$('notice').className='bad'}
 };$('qtitle').focus()
}
document.getElementById('terminal').onclick=terminal;

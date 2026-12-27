'use strict';
// Pattern estimates only. Never evaluate the draft.
function estimate(source, language, method) {
 const py=language==='python';
 let code=source.replace(py? /"""[\s\S]*?"""|'''[\s\S]*?'''|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|#[^\n]*/g : /"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\/\*[\s\S]*?\*\/|\/\/[^\n]*/g,' ');
 const unknown=reason=>({reason});
 if(!py)code=code.replace(/for\s*\(([^{}]*?)\)/g,(_,header)=>'for('+header.replaceAll(';',',')+')').replaceAll(';',';\n');
 if(!code.trim() || /\bpass\b/.test(code) || /Write your code here/.test(source)&&/return (0|false|""|new int\[0\]);/.test(code)&&!/(for|while|sort)\b/.test(code))return unknown('Start writing your solution to see its estimated growth.');
 if(method && code.split(method).length>2)return unknown('Possible recursion. The number and size of recursive calls determine growth.');
 let depth=0, peak=0, sorting=0, scans=0;
 const stack=[];
 const sort=/\b(?:sorted|sort|parallelSort)\s*\(/;
 const scan=/\b(?:sum|any|all|reversed|count|indexOf|copyOf|reverse|toArray|split)\s*\(|\[\s*:\s*\]/;
 let pending=0;
 for(const part of code.split(py?/\n/:/([{}])|\n/)){
  if(!part?.trim())continue;
  if(py){
   const indent=part.replace(/\t/g,'    ').search(/\S/);
   while(stack.length&&stack.at(-1)>=indent)stack.pop();
   depth=stack.length;
  }else{
   if(part==='}'){depth-=stack.pop()||0;pending=0;continue}
   if(part==='{'){stack.push(pending);depth+=pending;pending=0;continue}
  }
  const loops=(part.match(/\b(?:for|while)\b/g)||[]).length;
  const level=depth+pending+loops;
  peak=Math.max(peak,level);
  if(sort.test(part))sorting=Math.max(sorting,level+1);
  if(scan.test(part)||/\b(?:min|max)\s*\(\s*(nums|s)\s*\)/.test(part))scans=Math.max(scans,level+1);
  if(py&&loops&&/:\s*$/.test(part))stack.push(part.search(/\S/));
  if(!py)pending=part.trim().endsWith(';')?0:pending+loops;
 }
 const halving=peak===1&&(code.match(/\b(?:for|while)\b/g)||[]).length===1&&/\bwhile\b/.test(code)&&(/(?:(?:\/\/=?|\/=)\s*2|>>=\s*1)\b/.test(code)||/\bmid\b/.test(code)&&/\/\s*2/.test(code));
 const nestedScan=peak&&/\b(?:sum|min|max|any|all)\s*\(\s*(?:nums|s)\s*\)/.test(code);
 const degree=Math.max(halving?0:peak,sorting,peak&&!nestedScan?0:scans);
 const log=sorting>0&&sorting===degree||!degree&&halving;
 if(!degree&&!log&&!/\breturn\s+[-\w.\[\] +*]+;?\s*(?:}|$)/m.test(code))return unknown('No reliable pattern found. Helper calls or library operations may hide work.');
 const power=degree===0?'':degree===1?'n':degree===2?'n²':degree===3?'n³':'n^'+degree;
 const time='O('+([power,log?'log n':''].filter(Boolean).join(' ')||'1')+')';
 const reason=sorting&&log?(sorting===1?'Sorting dominates this draft. A comparison sort typically takes n log n work.':'Sorting inside a loop repeats the sort for each iteration.'):
 halving&&!degree?'The loop appears to shrink its search range by half.':
 peak>1?'Detected '+peak+' nested loops. This assumes each traverses the input.':
 nestedScan?'An input scan appears inside a loop.':peak?'A loop scans the input. Separate passes add their costs.':scans?'A library operation appears to scan the input.':'Only fixed work detected. Check for hidden work in helper calls.';
 return {time,reason,degree,log};
}
if(typeof module!=='undefined')module.exports=estimate;

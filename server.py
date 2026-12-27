#!/usr/bin/env python3
"""Single-user, loopback-only practice server. Only run code you trust."""
import argparse, json, os, re, secrets, shutil, signal, subprocess, sys, tempfile, threading, time, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from mimetypes import guess_type
import base64,sqlite3
from problems import problems, expected, case, check, integer
from questions import catalog,status,manage,library,install
from packs import check_value,build_case,INDEX
ROOT=Path(__file__).resolve().parent / "dist"
TOKEN=secrets.token_hex(24)
LOCK=threading.BoundedSemaphore(2)
JAVA=shutil.which('java')
def pack(x):
    return json.dumps(x,separators=(',',':'),allow_nan=False)

def java_source(p,src,tests,marker):
    imports=[]
    def take(m):
        imports.append(m.group())
        return ''
    src=re.sub(r'(?m)^[ \t]*import\s+(?:static\s+)?[\w.*]+\s*;',take,src)
    src=re.sub(r'\bpublic\s+class\s+Solution\b','class Solution',src)
    calls=[]
    methods=[]
    for j,t in enumerate(tests):
        nums=pack(t['nums'])
        if p.get('input','array')=='array':
            decl='int[] nums=new int[]{'+nums[1:-1]+'}; '
        elif p['input']=='int': decl='int nums='+nums+'; '
        else: decl='String nums='+nums+'; ' 
        arg='' if t['arg'] is None else ','+str(t['arg'])
        call='new Solution().'+p['method']+'(nums'+arg+')'
        if p['kind']=='void': stmt=call+'; String ans = java.util.Arrays.toString(nums);'
        elif p['kind']=='array': stmt='int[] value = '+call+'; String ans = java.util.Arrays.toString(value);'
        elif p['kind']=='bool': stmt='boolean value = '+call+'; String ans = Boolean.toString(value);'
        elif p['kind']=='str': stmt='String value = '+call+'; String ans = java.util.Base64.getEncoder().encodeToString(value.getBytes(java.nio.charset.StandardCharsets.UTF_8));'
        else: stmt='int value = '+call+'; String ans = Integer.toString(value);'
        calls.append('test'+str(j)+'();')
        methods.append('static void test'+str(j)+'(){ try { '+decl+stmt+
            ' System.out.println("'+marker+'"+ans); } catch(Throwable e){ System.out.println("'+marker+'!" + e); } }')
    return '\n'.join(imports)+'\nclass Main { public static void main(String[] args) throws Exception { Judge.run(); } }\n'+src+'\nclass Judge { static void run(){\n'+'\n'.join(calls)+'\n}\n'+'\n'.join(methods)+'\n}\n'

def python_source(p,src,tests,marker):
    args=[(t['nums'],t['arg']) for t in tests]
    return f'''import json, traceback, sys
ns={{"__name__":"solution"}}
exec(compile({src!r},"Solution.py","exec"),ns)
for nums,arg in {args!r}:
    try:
        result=ns["Solution"]().{p["method"]}(nums{",arg" if p["param"] else ""})
        print("{marker}"+json.dumps({"nums" if p["kind"]=="void" else "result"},allow_nan=False),flush=True)
    except Exception as exc:
        print("{marker}!"+type(exc).__name__+": "+str(exc),flush=True)
'''

def run_program(lang,src,i,tests,p):
    mark='__lab_'+secrets.token_hex(8)+'__'
    if lang=='java' and not JAVA: raise ValueError('Install a JDK (Java 17 or newer), then restart LoopLab.')
    with tempfile.TemporaryDirectory(prefix='looplab-') as d:
        if lang=='java':
            Path(d,'Main.java').write_text(java_source(p,src,tests,mark),encoding='utf8')
            cmd=[JAVA,'-XX:TieredStopAtLevel=1','-XX:ActiveProcessorCount=2','-XX:+UseSerialGC','-Xmx256m','-Dfile.encoding=UTF-8','Main.java']
        else:
            Path(d,'runner.py').write_text(python_source(p,src,tests,mark),encoding='utf8')
            cmd=[sys.executable,'-I','-B','runner.py']
        start=time.monotonic()
        env={k:v for k,v in os.environ.items() if k in ('PATH','LANG','LC_ALL','JAVA_HOME','TMPDIR','SYSTEMROOT','SystemRoot','WINDIR','TEMP','TMP')}
        with tempfile.TemporaryFile() as log:
            proc=subprocess.Popen(cmd,cwd=d,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            try:
                while proc.poll() is None:
                    if time.monotonic()-start>(20 if lang=='java' else 5):
                        raise ValueError("Time limit exceeded. Check for infinite loops or slow operations.")
                    if os.fstat(log.fileno()).st_size>262144:
                        raise ValueError("Output limit exceeded. Reduce your print statements.")
                    time.sleep(.015)
            finally:
                if os.name=='posix':
                    try: os.killpg(proc.pid,signal.SIGKILL)
                    except ProcessLookupError: pass
                elif proc.poll() is None: proc.kill()
                proc.wait()
            log.seek(0)
            raw=log.read(262145).decode('utf8','replace')
            check(len(raw)<=262144,"Output limit exceeded.")
        ms=round((time.monotonic()-start)*1000)
        chunks=raw.split(mark)
        check(len(chunks)==len(tests)+1 and proc.returncode==0,raw[:4000] or "No result. Keep the Solution class and method signature.")
        console=chunks[0]
        rows=[]
        for t,chunk in zip(tests,chunks[1:]):
            line,_,rest=chunk.partition('\n')
            line=line.strip()
            console+=rest
            err=None
            actual=None
            if line.startswith('!'): err=line[1:][:600]
            else:
                try:
                    if lang=='java' and p['kind']=='str':actual=base64.b64decode(line,validate=True).decode('utf8')
                    else:actual=json.loads(line,parse_constant=lambda x:None)

                except ValueError: err="Could not read the returned value."
            if p['kind']=='str':passed=type(actual) is str and actual==t['expected']
            elif p['kind']=='bool':passed=type(actual) is bool and actual==t['expected']
            elif p['kind']=='int':
                passed=integer(actual) and actual==t['expected']
            else:
                passed=isinstance(actual,list) and all(map(integer,actual)) and (actual==t['expected'] or (i==4 and actual[::-1]==t['expected']))
            rows.append(dict(t,actual=actual,passed=passed,error=err))
        return dict(rows=rows,elapsed=ms,console=console[:4000])

def process(data, *, hosted=False):
    if hosted or os.getenv('LOOPLAB_PUBLIC') or os.getenv('RENDER') or os.getenv('VERCEL'):
        if data.get('action') != 'check':
            return dict(error='Run LoopLab locally to execute code or change the question library.')
    if data.get('action') in ('install','create'):return manage(data)
    i=data.get('id')
    all_items=problems+library()
    check(type(i) is int and 0<=i<len(all_items),'Unknown problem.')
    p=all_items[i]
    def validate(t):
        check(isinstance(t,dict),'Invalid case.')
        nums=t.get('nums')
        arg=t.get('arg') if p['param'] else None
        if p.get('custom'):
            check_value(p['input'],nums)
            y=next((row['expected'] for row in p['samples']+p['extra'] if row['nums']==nums),t.get('expected'))
            return dict(nums=nums,arg=None,expected=check_value(p['kind'],y))
        if p.get('pack'):return build_case(INDEX[p['method']],nums,arg)
        return dict(nums=nums,arg=arg,expected=expected(i,nums,arg))
    if data.get('action')=='check': return validate(data.get('test'))
    lang=data.get('lang')
    src=data.get('code')
    check(lang in ('java','python') and isinstance(src,str) and 0<len(src)<=40000,'Enter up to 40,000 characters of Java or Python.')
    if data.get('action')=='submit':
        tests=p['samples']+p['extra']
        if i<len(problems):tests=[case(i,x) for x in tests]
    else:
        cases=data.get('cases')
        check(isinstance(cases,list) and 1<=len(cases)<=15,'Use 1–15 cases.')
        tests=[validate(t) for t in cases]
    return run_program(lang,src,i,tests,p)

class Handler(BaseHTTPRequestHandler):
    def respond(self,body,mime='application/json',status=200):
        if not isinstance(body,bytes): body=pack(body).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)
    def host_ok(self):
        if os.environ.get('LOOPLAB_PUBLIC'):
            return bool(self.headers.get('Host'))
        return self.headers.get('Host') in ['127.0.0.1:'+str(self.server.server_port),'localhost:'+str(self.server.server_port)]
    def do_GET(self):
        if not self.host_ok(): return self.respond({},status=403)
        route=urlsplit(self.path).path
        if route=='/api/session': return self.respond(dict(token=TOKEN,**status()))
        file=(ROOT/(route[1:] or 'index.html')).resolve()
        if ROOT not in file.parents or not file.is_file(): return self.respond({},status=404)
        self.respond(file.read_bytes(),guess_type(file.name)[0] or 'application/octet-stream')
    def do_POST(self):
        origin='http://'+self.headers.get('Host','')
        public=bool(os.environ.get('LOOPLAB_PUBLIC'))
        if (not self.host_ok() or self.path!='/api/run' or (not public and self.headers.get('Origin')!=origin)
            or self.headers.get('X-LoopLab')!=TOKEN or self.headers.get_content_type()!='application/json'):
            return self.respond(dict(error="Session expired. Refresh this page."),status=403)
        if not LOCK.acquire(False): return self.respond(dict(error='Runner busy. Try again shortly.'),status=429)
        try:
            length=int(self.headers.get('Content-Length',0))
            check(0<length<=200000,'Request too large.')
            data=json.loads(self.rfile.read(length))
            check(isinstance(data,dict),'Invalid request.')
            out=process(data)
        except (ValueError,TypeError,RecursionError,OSError,OverflowError,sqlite3.Error) as exc: out=dict(error=str(exc)[:4000])
        finally: LOCK.release()
        self.respond(out)
    def log_message(self,*args): pass

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--port',default=8765,type=int)
    cli.add_argument('--no-browser',action='store_true')
    cli.add_argument('--add',metavar='TOPIC',help='Install a topic pack or all packs before opening LoopLab')
    options=cli.parse_args()
    if options.add:
        try:
            res=install(options.add)
            print(f"Added {len(res['added'])} questions. Skipped {res['skipped']} duplicates.")
        except ValueError as e:cli.error(str(e))
    public=bool(os.environ.get('LOOPLAB_PUBLIC') or os.environ.get('RENDER'))
    if public: os.environ['LOOPLAB_PUBLIC']='1'
    port=int(os.environ.get('PORT',options.port))
    try: httpd=ThreadingHTTPServer(('0.0.0.0' if public else '127.0.0.1',port),Handler)
    except OSError as e: sys.exit(f"{e}. Try python3 server.py --port 8787")
    home=f'http://127.0.0.1:{httpd.server_port}'
    print(f"LoopLab  •  {home}\nPersonal use only. Run trusted code. Press Ctrl+C to stop.",flush=True)
    if not options.no_browser: webbrowser.open(home)
    try: httpd.serve_forever()
    except KeyboardInterrupt: pass
    finally: httpd.server_close()

#!/usr/bin/env python3
"""Manage LoopLab problems from Terminal. Run python3 questions.py --help."""
import argparse,json,os,sqlite3,sys,uuid
from contextlib import closing
from pathlib import Path
from packs import PACKS,INDEX,check_value,packed
from problems import check,catalog as base_catalog

DB=Path(os.getenv('LOOPLAB_HOME',('/tmp/looplab' if os.getenv('VERCEL') or os.getenv('LOOPLAB_PUBLIC') else str(Path.home()/'.looplab'))))/'questions.db'

def connect():
    DB.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    db=sqlite3.connect(str(DB),timeout=8)
    db.execute('CREATE TABLE IF NOT EXISTS library (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, data TEXT NOT NULL)')
    return db

def library():
    with closing(connect()) as db:
        rows=[json.loads(v) for v, in db.execute('SELECT data FROM library ORDER BY id')]
    return [packed(INDEX[x['method']]) if x.get('pack') else x for x in rows]

def catalog():
    orig=[dict(p,topic='Arrays',input='array',difficulty='Easy' if i<5 else 'Medium') for i,p in enumerate(base_catalog())]
    return orig+[{k:v for k,v in x.items() if k!='extra'} for x in library()]

def status():
    items=catalog()
    loaded={p['method'] for p in items if p.get('pack')}
    packs=[dict(key=k,topic=v['topic'],size=len(v['items']),added=sum(p['method'] in loaded for p in v['items']),
                titles=[p['title'] for p in v['items']]) for k,v in PACKS.items()]
    return dict(problems=items,packs=packs)

def clean(spec):
    check(isinstance(spec,dict),'Each question must be a JSON object.')
    def field(k,limit):
        val=spec.get(k)
        check(isinstance(val,str) and 0<len(val.strip())<=limit,f'Enter {k} (1–{limit} characters).')
        return val.strip()
    inp=spec.get('input','array')
    kind=spec.get('output','int')
    difficulty=spec.get('difficulty','Easy')
    check(inp in ('array','str','int') and kind in ('array','int','bool','str'),'Unsupported input or output type.')
    check(difficulty in ('Easy','Medium','Hard'),'Choose Easy, Medium or Hard.')
    tests=spec.get('tests')
    check(isinstance(tests,list) and 1<=len(tests)<=15,'Supply 1–15 tests per question.')
    rows=[]
    for j,t in enumerate(tests):
        check(isinstance(t,dict) and 'input' in t and 'expected' in t,f'Test {j+1} needs input and expected.')
        x=check_value(inp,t['input'])
        y=check_value(kind,t['expected'])
        check(all(u['nums']!=x for u in rows),'Use a different input for each test.')
        rows.append(dict(nums=x,arg=None,expected=y))
    return dict(uid=uuid.uuid4().hex,title=field('title',85),topic=field('topic',36),text=field('description',2500),
        hint=field('hint',500) if spec.get('hint') else '',input=inp,kind=kind,difficulty=difficulty,
        samples=rows[:3],extra=rows[3:],method='solve',param=None,custom=True)

def identity(title):
    return ' '.join(title.casefold().split())

def insert(entries):
    base=base_catalog()
    reserved={identity(x['title']) for x in base}
    builtin={identity(p['title']) for p in INDEX.values()}
    ids=[]
    with closing(connect()) as db, db:
        db.execute('BEGIN IMMEDIATE')
        for p in entries:
            key=identity(p['title'])
            if p.get('custom'):
                check(key not in reserved|builtin,'This title belongs to a built-in problem. Choose another title.')
            cur=db.execute('INSERT OR IGNORE INTO library(name,data) VALUES (?,?)',(key,json.dumps(p)))
            if cur.rowcount:ids.append(len(base)+cur.lastrowid-1)
    return dict(added=ids,skipped=len(entries)-len(ids))

def install(key):
    check(isinstance(key,str),'Choose a topic.')
    key=key.lower().strip()
    selected=[v for k,v in PACKS.items() if key in ('all',k,v['topic'].lower())]
    check(selected,'Unknown topic. Use list to see available topics.')
    return insert([dict(pack=p['pack'],method=p['method'],title=p['title']) for v in selected for p in v['items']])

def add_custom(spec):
    items=spec if isinstance(spec,list) else [spec]
    check(1<=len(items)<=50,'Import 1–50 questions per batch.')
    return insert([clean(item) for item in items])

def manage(data):
    if data.get('action')=='install': result=install(data.get('topic'))
    elif data.get('action')=='create':result=add_custom(data.get('spec'))
    else:raise ValueError('Unknown library command.')
    return dict(status(),**result)

def prompt():
    spec={k:input(label+' > ').strip() for k,label in [('topic','Topic'),('title','Title'),('description','Question'),('hint','Hint (optional)')]}
    spec['input']=input('Input type (array, int, str) [array] > ').strip() or 'array'
    spec['output']=input('Output type (array, int, str, bool) [int] > ').strip() or 'int'
    spec['difficulty']=input('Easy, Medium or Hard [Easy] > ').strip() or 'Easy'
    spec['tests']=[]
    def parse(s,k):return s if k=='str' else json.loads(s)
    while len(spec['tests'])<15:
        x=parse(input('Input > '),spec['input'])
        y=parse(input('Expected output > '),spec['output'])
        spec['tests'].append(dict(input=x,expected=y))
        if input('Add another test? [y/N] > ').strip().lower()!='y':break
    return spec

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest='cmd')
    sub.add_parser('list',help='View current topics and available packs')
    sub.add_parser('add',help='Install a topic pack or all').add_argument('topic',nargs='+')
    sub.add_parser('new',help='Write a question interactively')
    sub.add_parser('import',help='Load a JSON question or list').add_argument('file')
    args=cli.parse_args()
    try:
        if args.cmd in (None,'list'):
            state=status()
            print(f"{len(state['problems'])} questions in {DB}")
            for v in state['packs']:print(f"{v['topic']:18} {v['added']}/{v['size']}    python3 questions.py add {v['key']}")
            print('python3 questions.py add all   |   python3 questions.py new   |   python3 questions.py import examples.json')
        else:
            if args.cmd=='add':res=install(' '.join(args.topic))
            elif args.cmd=='new':res=add_custom(prompt())
            else:res=add_custom(json.loads(Path(args.file).read_text(encoding='utf8')))
            print(f"Added {len(res['added'])}. Skipped {res['skipped']} duplicates. Open Problems in LoopLab.")
    except (ValueError,EOFError,OSError,sqlite3.Error) as e:sys.exit(str(e))

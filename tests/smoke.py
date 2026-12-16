import subprocess,sys,json,tempfile
from pathlib import Path
base=Path(__file__).resolve().parents[1]
actor='lead' if (base/'scripts/view.py').exists() else 'reader'
big=actor=='lead'
scope='service' if big else 'team'
num=0
def ok(cond,n):
    global num
    if not cond: raise AssertionError(n)
    num+=1
def call(*args,fail=False,script='brain.py'):
    p=subprocess.run([sys.executable,'-B',str(base/'scripts'/script),*map(str,args)],capture_output=True,encoding='utf8')
    ok(p.returncode==(2 if fail else 0),str(args)+' '+p.stderr)
    return json.loads(p.stdout) if p.stdout and not fail else None
with tempfile.TemporaryDirectory() as td:
    tmp=Path(td).resolve()
    root=tmp/'demo'
    def ask(who=actor,query='首次回复',*tail,fail=False):
        return call('search',root,query,'--actor',who,*tail,fail=fail)
    call('init',root,'--demo')
    call('init',root,'--demo',fail=True)
    res=ask()
    ok(len(res['results'])==(3 if big else 1),'当前条数')
    ok(bool(res['differences'])==big,'口径差异')
    ok(any('4 个' in x['answer'] for x in res['results']),'团队口径')
    refs=ask(actor,'首次回复','--reference')
    ok(len(refs['results'])==(5 if big else 2),'参考资料过滤')
    ok(not ask(actor,'旧工单')['results'],'过期资料')
    h=call('audit',root,'--actor','curator')
    ok(len(h['issues'])==1,'过期检查')
    ok(len(call('history',root,'reply','--actor',actor)['timeline'])==2,'修订历史')
    ok(any('8 个' in x['answer'] for x in ask(actor,'首次回复','--on','2026-11-01')['results']),'按日回溯')
    ask('former',fail=True);ask('unlisted',fail=True)
    (root/'.local/private/note.md').write_text('隐藏内容示意',encoding='utf8')
    ok(not ask(actor,'隐藏内容示意')['results'],'排除本地草稿')
    if big:
        ok([r['space'] for r in ask('staff')['results']]==['common'],'普通员工')
        ok([r['space'] for r in ask('guest')['results']]==['launch'],'项目访客')
        ok(not ask('lead','报价复核')['results'],'隔离另一部门')
        ok(len(ask('rep','报价复核')['results'])==1,'部门可读')
        ask('staff','首次回复','--space','service',fail=True)
        call(root,tmp/'staff.md','--actor','staff',script='view.py')
        t=(tmp/'staff.md').read_text(encoding='utf8')
        ok('C-01' in t and 'S-02' not in t and 'P-01' not in t,'模拟员工阅读页')
        call(root,tmp/'former.md','--actor','former',script='view.py',fail=True)
        ok(not (tmp/'former.md').exists(),'撤权无导出')
        loc=root/'repositories/service'
    else:loc=root/'shared'
    entry=base/'examples/change.json'
    def stage(src,who='editor',fail=False):
        return call('stage',root,src,'--space',scope,'--actor',who,fail=fail)
    stage(entry,'staff' if big else 'reader',fail=True)
    a=stage(entry)['pending']
    ok(not ask(actor,'调整为 3 个')['results'],'候选隔离')
    obj=json.loads(entry.read_text(encoding='utf8'))
    obj['body']='另一份修订'
    alt=tmp/'alt.json'
    alt.write_text(json.dumps(obj),encoding='utf8')
    b=stage(alt)['pending']
    def confirm(code,by='curator',fail=False):
        return call('accept',root,code,'--actor',by,'--receipt','mock','--checked',fail=fail)
    confirm(a,'editor',fail=True)
    confirm(a);confirm(b,fail=True)
    ok(len(ask(actor,'调整为 3 个')['results'])==1,'本地修订')
    ok(len(call('history',root,'reply','--actor',actor)['timeline'])==3,'历史保留')
    ok('调整为 3 个' in (loc/'knowledge/30-metrics/reply.md').read_text(encoding='utf8'),'实体页')
    call('index',root,'--actor','curator')
    obj.update(state='retired',base=3,summary='演练撤回')
    alt.write_text(json.dumps(obj),encoding='utf8')
    confirm(stage(alt)['pending'])
    ok(not ask(actor,'首次回复','--space',scope)['results'],'撤回后无回退误用')
    empty=tmp/'blank'
    call('init',empty)
    ok(not call('search',empty,'首次回复','--actor',actor)['results'],'空库无虚构内容')
    if big:call(empty,tmp/'not-demo.md','--actor','staff',script='view.py',fail=True)
    print('PASS',num,'local checks')

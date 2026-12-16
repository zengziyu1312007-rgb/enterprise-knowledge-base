"""Local knowledge pilot. Named actors simulate policy; this is not an identity service."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sys
import uuid

MODE='enterprise'
ORG=MODE=='enterprise'
BASE=Path(__file__).resolve().parents[1]
CATS={'direction':'10-direction','method':'20-methods','metric':'30-metrics','issue':'40-limits','people':'50-roles','project':'60-projects','decision':'70-decisions','meeting':'80-meetings','asset':'90-assets'}
LEVEL={'company':0,'team':1,'department':1,'project':2,'reference':3}
FIELDS=set('id topic title category summary body source locator author owner verified effective due coverage basis state base'.split())
def check(value,msg):
    if not value: raise ValueError(msg)
def ident(v):
    check(isinstance(v,str) and re.fullmatch(r'[a-z][a-z0-9-]{0,47}',v),'请使用英文小写短代号')
    return v
def plain(v):
    return isinstance(v,str) and v.strip() and '\x00' not in v and len(v)<=30000 and v not in ('待填','未核')
def canonical(obj):
    return json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
def read(p):
    check(not p.is_symlink() and p.is_file() and p.stat().st_size<1_000_000,'缺少可读的普通文件')
    return json.loads(p.read_text(encoding='utf-8-sig'))
def path(root,*parts):
    f=root.joinpath(*parts)
    check(f.absolute()==f.resolve() and root.resolve() in f.resolve().parents,'不使用链接或目录外的路径')
    return f
def write(f,s,new=False):
    f.parent.mkdir(exist_ok=True,parents=True)
    if new:
        with f.open('x',encoding='utf8') as fp:fp.write(s)
    else:
        temp=f.with_name('.'+uuid.uuid4().hex+'.tmp')
        with temp.open('x',encoding='utf8') as fp:fp.write(s)
        temp.replace(f)
def cfgcheck(c):
    check(c['mode']==MODE and c['spaces'] and (ORG or list(c['spaces'])==['team']),'工作区类型或资料空间有误')
    for key,v in c['spaces'].items():
        ident(key)
        check(v['level'] in (('company','department','project','reference') if ORG else ('team',)) and plain(v['owner']),'资料范围或负责人有误')
    if ORG:check(sum(v['level']=='company' for v in c['spaces'].values())==1,'需且仅需一个公司级共享范围')
    for who,rights in c['actors'].items():
        ident(who)
        for k,r in rights.items():check(k in c['spaces'] and r in ('read','edit','review'),'账号范围或角色有误')
    return c
def validate(r):
    check(set(r)==FIELDS,'字段不匹配，请对照 assets/record.json')
    ident(r['id']);ident(r['topic'])
    check(r['category'] in CATS and r['state'] in ('current','retired'),'类型或状态无效')
    check(type(r['base']) is int and r['base']>=0,'base 须为非负整数')
    for k in FIELDS-{'base'}:
        check(plain(r[k]),'缺少字段 '+k)
        if k!='body':check('\n' not in r[k] and '\r' not in r[k] and len(r[k])<=600,'单行字段过长 '+k)
    for k in ('verified','effective','due'):
        check(date.fromisoformat(r[k]).isoformat()==r[k],'日期格式使用 YYYY-MM-DD')
    check(r['due']>=max(r['verified'],r['effective']),'复核截止日不合理')
    check(not re.search(r'(?i)Bearer\s+\S+|password\s*[:=]|-----BEGIN .{0,20}PRIVATE KEY|https?://[^/\s]+:[^/\s]+@',canonical(r)),'疑似敏感内容')
    return r
def folder(root,space):
    return path(root,'repositories',ident(space)) if ORG else path(root,'shared')
def perms(c,who,space=None,minimum='read'):
    rs=c['actors'].get(who,{})
    order={'read':1,'edit':2,'review':3}
    keys=[k for k,v in rs.items() if order[v]>=order[minimum] and (space is None or k==space)]
    check(keys,'当前模拟身份无此操作范围')
    return keys
def history(loc,k):
    d=path(loc,'records',ident(k))
    rows=[]
    if d.is_dir():
        for p in sorted(d.glob('*.json')):
            v=read(path(d,p.name))
            r=validate(v['record'])
            check(r['id']==k and r['base']==len(rows) and p.stem==str(len(rows)+1).zfill(6),'条目历史断号或冲突')
            check(not rows or (r['effective']>=rows[-1]['record']['effective'] and r['category']==rows[0]['record']['category'] and r['topic']==rows[0]['record']['topic']),'生效时间倒退或条目归属漂移')
            check(plain(v['reviewer']) and plain(v['receipt']),'缺少确认记录')
            rows.append(v)
    return rows
def keys(loc):
    return [ident(p.name) for p in sorted(path(loc,'records').iterdir()) if p.is_dir()]
def active(rows,on):
    match=[v for v in rows if v['record']['effective']<=on]
    return match[-1] if match else None
def label(v,on,level):
    if not v:return '未生效'
    r=v['record']
    if r['state']=='retired':return '已撤回'
    if r['due']<on:return '待复核'
    if r['category']=='meeting' or level=='reference':return '仅供参考'
    return '当前适用'
def compile_pages(loc,level,on):
    index=['# 当前资料索引','',f'本地生成于核对日 {on}。修改先提候选，生成页面不能代替正式来源。','']
    for k in keys(loc):
        rows=history(loc,k)
        if not rows:continue
        cur=active(rows,on);latest=rows[-1]['record']
        r=cur['record'] if cur else latest
        status=label(cur,on,level)
        file=CATS[r['category']]+'/'+k+'.md'
        index.append(f"- [{r['title']}]({file}) · {status} · {r['owner']} · {r['verified']}")
        page=[f"# {r['title']}",'',f"状态　{status}　｜　维护角色　{r['owner']}　｜　核验　{r['verified']}",'','## 当前结论','']
        if status in ('当前适用','仅供参考'):
            page += [r['summary'],'',r['body'],'',f"范围　{r['coverage']}　｜　口径　{r['basis']}",'',f"原文　{r['source']} · {r['locator']}　｜　作者　{r['author']}　｜　复核截止　{r['due']}"]
        else:page += ['本条暂不作为当前结论，先核对历史及现行依据。']
        page+=['','## 版本与原始依据','']
        for v in reversed(rows):
            u=v['record']
            page.append(f"- v{u['base']+1} · {u['effective']} · {u['state']} · {u['summary']} · {u['source']} / {u['locator']} · {v['reviewer']} / {v['receipt']}")
        write(path(loc,'knowledge',file),'\n'.join(page)+'\n')
    write(path(loc,'knowledge','99-index.md'),'\n'.join(index)+'\n')
def store(loc,r,by,receipt,on,level):
    ident(by)
    check(plain(receipt) and len(receipt)<120 and '\n' not in receipt,'只填核准记录的简短代号')
    rows=history(loc,r['id'])
    check(len(rows)==r['base'],'基准已变动，先复核新版再提交')
    if rows:
        prev=rows[-1]['record']
        check(r['topic']==prev['topic'] and r['category']==prev['category'] and r['effective']>=prev['effective'],'不能变更主题、类型或倒填生效日')
    check(r['verified']<=on,'核验日期不能晚于当前核对日')
    write(path(loc,'records',r['id'],str(r['base']+1).zfill(6)+'.json'),canonical({'record':r,'reviewer':by,'receipt':receipt}),True)
    compile_pages(loc,level,on)
def stage(root,c,a,on):
    perms(c,a.actor,a.space,'edit')
    r=validate(read(a.input))
    loc=folder(root,a.space)
    check(len(history(loc,r['id']))==r['base'],'请先核实当前版本')
    item={'space':a.space,'actor':a.actor,'record':r}
    raw=canonical(item)
    code='p'+hashlib.sha256(raw.encode()).hexdigest()[:20]
    write(path(root,'.local','pending',code+'.json'),raw,True)
    return {'pending':code,'scope':a.space,'action':'仅存本地候选，不参与查询，确认前逐项核对原文、权限与版本'}
def accept(root,c,a,on):
    code=ident(a.code)
    f=path(root,'.local','pending',code+'.json')
    item=read(f)
    check('p'+hashlib.sha256(canonical(item).encode()).hexdigest()[:20]==code,'候选已变化，重新提报')
    s=item['space']
    perms(c,a.actor,s,'review');perms(c,item['actor'],s,'edit')
    r=validate(item['record'])
    check(a.checked,'需有真实的本地复核依据，演练仅可用模拟回执')
    store(folder(root,s),r,a.actor,a.receipt,on,c['spaces'][s]['level'])
    f.rename(path(root,'.local','processed',code+'.json'))
    return {'result':'本机试点记录已更新，未上传','id':r['id'],'revision':r['base']+1,'space':s}
def init(root,a):
    check(not root.exists(),'目标已存在，不能覆盖')
    c=cfgcheck(read(a.config or BASE/'assets/layout.json'))
    c['demo']=a.demo
    on='2026-12-16' if a.demo else date.today().isoformat()
    root.mkdir(parents=True,exist_ok=False)
    write(path(root,'control','layout.json'),canonical(c),True)
    for d in ('pending','processed','private','outputs'): path(root,'.local',d).mkdir(parents=True)
    write(path(root,'.gitignore'),'.local/\n.env*\n*.key\n.DS_Store\n'+('control/\nrepositories/\nbuilder/\nclients/\n' if ORG else 'control/\n'),True)
    write(path(root,'AGENTS.md'),(BASE/'assets/AGENTS.template').read_text(encoding='utf8'),True)
    write(path(root,'README.md'),(BASE/'assets/workspace.md').read_text(encoding='utf8'),True)
    for key,v in c['spaces'].items():
        loc=folder(root,key)
        for d in ['records','skills','projects','meetings','decisions','assets']+['knowledge/'+x for x in CATS.values()]:
            path(loc,d).mkdir(parents=True)
        write(path(loc,'knowledge','00-route.md'),(BASE/'assets/map.md').read_text(encoding='utf8'),True)
        write(path(loc,'README.md'),f"# {key}\n\n维护角色　{v['owner']}\n\n[资料导航](knowledge/00-route.md) · [已核对的条目](knowledge/99-index.md)\n\n只存获准进入此范围的文字。实际权限由组织自己的资料系统管理。\n",True)
        compile_pages(loc,v['level'],on)
    if ORG:
        for n in ('clients','builder','control'):
            write(path(root,n,'README.md'),(BASE/'assets'/(n+'.md')).read_text(encoding='utf8'),True)
    if a.demo:
        for s,r in read(BASE/'examples/seed.json'):
            store(folder(root,s),validate(r),'curator','mock-'+r['id'],on,c['spaces'][s]['level'])
    return {'mode':MODE,'scopes':len(c['spaces']),'sample':a.demo,'on':on,'status':'仅本地工作区，未创建线上权限或服务'}
def run():
    cli=argparse.ArgumentParser(description=__doc__)
    subs=cli.add_subparsers(dest='cmd',required=True)
    for cmd in ('init','search','history','audit','index','stage','accept'):
        p=subs.add_parser(cmd)
        p.add_argument('root',type=Path)
        if cmd=='init':
            options=p.add_mutually_exclusive_group()
            options.add_argument('--config',type=Path);options.add_argument('--demo',action='store_true')
            continue
        p.add_argument('--actor',required=True)
        if cmd in ('search','history','audit','index','stage'):p.add_argument('--space',required=(cmd=='stage'))
        if cmd=='search':
            p.add_argument('query');p.add_argument('--on');p.add_argument('--reference',action='store_true')
        if cmd=='history':p.add_argument('topic')
        if cmd=='stage':p.add_argument('input',type=Path)
        if cmd=='accept':
            p.add_argument('code');p.add_argument('--receipt',required=True);p.add_argument('--checked',action='store_true')
    a=cli.parse_args()
    root=a.root.expanduser().resolve()
    check(not a.root.expanduser().is_symlink(),'不使用链接目录')
    if a.cmd=='init':return init(root,a)
    c=cfgcheck(read(path(root,'control','layout.json')))
    on='2026-12-16' if c['demo'] else date.today().isoformat()
    if a.cmd=='search' and a.on:
        check(date.fromisoformat(a.on).isoformat()==a.on and a.on<=on,'只能回查当日或过去的日期')
        on=a.on
    if a.cmd=='stage':return stage(root,c,a,on)
    if a.cmd=='accept':return accept(root,c,a,on)
    spaces=perms(c,a.actor,a.space,'edit' if a.cmd=='index' else 'read')
    hits=[];issues=[];groups={};summary={}
    for s in spaces:
        loc=folder(root,s);level=c['spaces'][s]['level']
        if a.cmd=='index':
            compile_pages(loc,level,on);continue
        count=0
        for k in keys(loc):
            rows=history(loc,k)
            if not rows:continue
            if a.cmd=='history':
                for v in rows:
                    r=v['record']
                    if r['topic']==a.topic or r['id']==a.topic:
                        hits.append({'space':s,'revision':r['base']+1,**v})
                continue
            cur=active(rows,on)
            status=label(cur,on,level)
            if not cur or status not in ('当前适用','仅供参考'):
                if a.cmd=='audit':issues.append({'space':s,'id':k,'issue':status})
                continue
            r=cur['record']
            if status=='当前适用':count+=1
            if a.cmd=='search':
                if status=='仅供参考' and not a.reference:continue
                words=[x.casefold() for x in a.query.split() if x.strip()]
                check(words,'请输入关键词')
                raw='\n'.join([r[k] for k in ('id','topic','title','summary','body','source','locator','basis','coverage')]).casefold()
                if not all(x in raw for x in words):continue
            hit={'space':s,'level':level,'id':k,'topic':r['topic'],'revision':r['base']+1,'status':status,
                 'title':r['title'],'answer':r['summary'],'scope':r['coverage'],'basis':r['basis'],
                 'source':r['source'],'locator':r['locator'],'author':r['author'],'owner':r['owner'],
                 'effective':r['effective'],'checked':r['verified'],'review_by':r['due'],
                 'file':f"records/{k}/{r['base']+1:06}.json"}
            hits.append(hit)
            if status=='当前适用':groups.setdefault(r['topic'],[]).append(hit)
        summary[s]=count
    if a.cmd=='index': return {'rebuilt':spaces,'on':on}
    if a.cmd=='history':return {'timeline':sorted(hits,key=lambda h:h['record']['effective']),'note':'按生效日列历史版本，不等于当时的文件快照'}
    differences=[]
    for k,rows in groups.items():
        if len({(x['answer'],x['scope'],x['basis']) for x in rows})>1:
            differences.append({'topic':k,'check':'并列范围、时点与口径，人工核对后再选','records':[x['space']+'/'+x['id'] for x in rows]})
    if a.cmd=='audit':return {'on':on,'active_count':summary,'issues':issues,'differences':differences,'empty':[s for s,n in summary.items() if n==0]}
    hits.sort(key=lambda h:(h['status']!='当前适用',LEVEL[h['level']],h['title']))
    return {'basis':'本地已收录资料，未联网刷新','on':on,'results':hits,'differences':differences,
            'next':'核对原文和适用范围，参考项不能当决议' if hits else '当前可读的已核实材料未命中，不能断言业务不存在'}
if __name__=='__main__':
    try:print(canonical(run()),end='')
    except (OSError,ValueError,KeyError,TypeError,AttributeError,IndexError) as e:
        print('未完成 '+str(e),file=sys.stderr)
        sys.exit(2)

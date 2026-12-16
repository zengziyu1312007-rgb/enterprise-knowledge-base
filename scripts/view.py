"""仅生成虚构样本的分角色阅读视图。真实组织须由授权服务做访问控制。"""
import argparse
from pathlib import Path
from brain import read,path,cfgcheck,perms,folder,keys,history,active,label,write,check
def render(root,who,target):
    conf=cfgcheck(read(path(root,'control','layout.json')))
    check(conf['demo'] is True,'只支持已标明的演练环境')
    permitted=perms(conf,who)
    check(not target.exists() and target.suffix=='.md','请指定一个尚不存在的 Markdown 文件')
    output=['# 演练阅读页','','本地测试专用。此页按当前模拟范围生成，不能证明真实身份或授权。','']
    for space in permitted:
        loc=folder(root,space)
        level=conf['spaces'][space]['level']
        for k in keys(loc):
            row=active(history(loc,k),'2026-12-16')
            if label(row,'2026-12-16',level)!='当前适用': continue
            r=row['record']
            output += [f"## {r['title']} · {space}",'',r['summary'],'',r['coverage']+'。'+r['basis']+'。','',r['source']+' / '+r['locator']+' / '+r['verified'],'']
    write(target,'\n'.join(output),True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path);p.add_argument('output',type=Path);p.add_argument('--actor',required=True)
    a=p.parse_args()
    try:
        check(not a.root.is_symlink(),'请使用实际工作区')
        render(a.root.resolve(),a.actor,a.output)
    except (OSError,KeyError,TypeError,ValueError,AttributeError) as e:
        print('未生成 '+str(e));exit(2)

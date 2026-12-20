"""Maintain an explicit student entry and a separate version registry.

Only CURRENT.md and project-state.json are managed pointers. Never edit artifacts.
Old state snapshots are append-only; evidence status/frontmatter is not rewritten.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath

LIFECYCLES={'CURRENT','HISTORICAL','SUPERSEDED','VOID','DRAFT','PENDING_REVIEW'}
PHASE_STATES={'未开始','进行中','已完成','受阻'}
OWNER='pe-thesis-project-handoff-v1'


def inside(root,name):
    p=PurePosixPath(name)
    if (not name or p.is_absolute() or '..' in p.parts or '\\' in name
            or ':' in name or p.as_posix()!=name):raise ValueError('unsafe project path')
    full=root/name
    if full.is_symlink() or not full.resolve().is_relative_to(root.resolve()):
        raise ValueError('project path escapes root')
    return full


def load(root):
    root=Path(root)
    state_file=inside(root,'project-state.json')
    entry_file=inside(root,'CURRENT.md')
    if not state_file.exists():
        if entry_file.exists():raise ValueError('unmanaged CURRENT.md: do not overwrite')
        return dict(managed_by=OWNER,revision=0,current=None,versions={})
    state=json.loads(state_file.read_text(encoding='utf-8'))
    if state.get('managed_by')!=OWNER:raise ValueError('unmanaged state file')
    return state


def render(state):
    cur=state['current']; info=state['versions'][cur]
    def items(values):return '\n'.join('- '+v for v in values) if values else '暂无已记录事项。'
    return f'''---
doc_id: "PROJECT-ENTRY"
status: "IN_REVIEW"
verified_level: "PENDING"
claim_loc: ["project-state.json"]
checked_by: "{OWNER}"
---
# {state['project']}

- 当前阶段：{state['phase']}
- 阶段状态：{state['phase_status']}
- 当前成果：[{cur}]({cur})
- 当前版本：{info['version']}（{info['version_state']}；不代表证据已全部确认）
- 更新时间：{state['updated_at']}

## 本阶段完成

{items(state['completed'])}

## 已确认

{items(state['confirmed'])}

## 待处理 PENDING

{items(state['pending'])}

## 受阻 BLOCKED

{items(state['blocked'])}

## 现在只做这一步

{state['next_action']}

## 历史与证据

详细资料：[审计入口]({state['audit_entry']})。旧版不删除，当前/被替代/作废/待审标识见[版本登记](project-state.json)。
'''


def update(root, request):
    root=Path(root).resolve()
    for key in ['project','phase','phase_status','artifact','version','next_action','audit_entry']:
        if not isinstance(request.get(key),str) or not request[key].strip():raise ValueError('missing '+key)
    if request['phase_status'] not in PHASE_STATES:raise ValueError('invalid phase state')
    action=request['next_action'].strip()
    if '\n' in action or len(action)>180:raise ValueError('one concise next action required')
    for key in ['completed','confirmed','pending','blocked']:
        if not isinstance(request.get(key),list) or not all(isinstance(v,str) for v in request[key]):
            raise ValueError('explicit list required: '+key)
    # Resolve the output directory before any write, not just input artifacts.
    audit=inside(root,'audit')
    artifact=inside(root,request['artifact'])
    if not artifact.is_file() or not inside(root,request['audit_entry']).is_file():
        raise ValueError('artifact/audit entry absent')
    if request['artifact'] in {'CURRENT.md','project-state.json'} or request['artifact'].startswith('audit/state-'):
        raise ValueError('artifact cannot be a managed pointer')
    state=load(root)
    current=state['current']
    if request.get('expected_current')!=current:raise ValueError('current pointer changed or not confirmed')
    for name, record in state['versions'].items():
        if hashlib.sha256(inside(root,name).read_bytes()).hexdigest()!=record['sha256']:
            raise ValueError('historical artifact changed; resolve explicitly')
    name=request['artifact']
    if name in state['versions']:raise ValueError('version already registered; choose new artifact')
    if current:
        if state['versions'][current]['version_state']!='CURRENT':raise ValueError('invalid current pointer')
        state['versions'][current]['version_state']='SUPERSEDED'
    for void in request.get('void',[]):
        if void==name or void not in state['versions']:raise ValueError('unknown/current void target')
        state['versions'][void]['version_state']='VOID'
    state['versions'][name]=dict(version=request['version'],version_state='CURRENT',
        review_state='PENDING_REVIEW',supersedes=current,
        sha256=hashlib.sha256(artifact.read_bytes()).hexdigest())
    state.update({k:request[k] for k in ['project','phase','phase_status','completed','confirmed','pending','blocked','next_action','audit_entry']})
    state.update(current=name,revision=state['revision']+1,updated_at=datetime.now(timezone.utc).isoformat())
    snapshot=inside(root,f'audit/state-{state["revision"]:04d}.json')
    audit.mkdir(exist_ok=True)
    payload=json.dumps(state,ensure_ascii=False,indent=2)+'\n'
    with snapshot.open('x',encoding='utf-8') as f:f.write(payload)
    # State is authoritative; each replacement is atomic. Never touches user artifacts.
    for filename, data in [('project-state.json',payload),('CURRENT.md',render(state))]:
        temp=root/(filename+'.new')
        with temp.open('x',encoding='utf-8') as f:f.write(data)
        os.replace(temp,root/filename)
    return state


def current_artifact(root):
    root=Path(root).resolve();state=load(root)
    name=state.get('current')
    if not name or state['versions'][name]['version_state']!='CURRENT':raise ValueError('no usable current artifact')
    p=inside(root,name)
    if hashlib.sha256(p.read_bytes()).hexdigest()!=state['versions'][name]['sha256']:
        raise ValueError('current artifact changed')
    return p


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project_directory');parser.add_argument('--request');parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    try:
        if args.request:
            if not args.apply:raise ValueError('pointer updates require --apply')
            update(args.project_directory,json.loads(Path(args.request).read_text(encoding='utf-8')))
        print(str(current_artifact(args.project_directory)))
    except (OSError,ValueError,KeyError,TypeError) as e:
        parser.exit(1,str(e)+'\n')


if __name__=='__main__':main()

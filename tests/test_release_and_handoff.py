"""All fixtures are synthetic; remote identity responses are transport simulations."""
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import subprocess
from unittest.mock import patch
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import release_tools as release
import project_handoff as handoff


def directory_link(link, target):
    """Exercise a real directory link; Windows junctions need no symlink privilege."""
    if os.name=='nt':
        subprocess.run(['cmd','/c','mklink','/J',str(link),str(target)],check=True,
                       stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    else:
        link.symlink_to(target,target_is_directory=True)


def package(root):
    data={'VERSION':b'1.0.1\n','SKILL.md':b'synthetic skill fixture\n','LICENSE':b'synthetic license fixture\n'}
    for name,value in data.items():(root/name).write_bytes(value)
    m=dict(schema_version=1,version='1.0.1',source_commit='a'*40,tag=None,
           built_at='2000-01-01T00:00:00Z',excluded=release.EXCLUDED,
           files=[dict(path=n,bytes=len(d),sha256=release.digest(d)) for n,d in data.items()])
    (root/'MANIFEST.json').write_text(json.dumps(m),encoding='utf-8')
    return m


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.m=package(self.root)
    def tearDown(self):self.temp.cleanup()
    def test_normal_directory_never_certifies_local_claim(self):
        r=release.verify(self.root)
        self.assertEqual(r['local_status'],'MATCHED')
        self.assertEqual(r['release_identity'],'PENDING')
        self.assertEqual(len(r['matched']),3)
    def test_modified_file(self):
        (self.root/'SKILL.md').write_text('changed',encoding='utf-8')
        self.assertEqual(release.verify(self.root)['modified'],['SKILL.md'])
    def test_missing_file(self):
        (self.root/'LICENSE').unlink()
        self.assertEqual(release.verify(self.root)['missing'],['LICENSE'])
    def test_extra_file(self):
        (self.root/'private.txt').write_text('synthetic',encoding='utf-8')
        self.assertEqual(release.verify(self.root)['extra'],['private.txt'])
    def test_offline_transport(self):
        def offline(*args):raise OSError('simulated offline')
        r=release.verify(self.root,online=True,remote=offline)
        self.assertEqual(r['local_status'],'MATCHED')
        self.assertEqual(r['release_identity'],'PENDING')
        self.assertIn('远程发行身份尚未验证',r['message'])
    def test_traversal_manifest_rejected(self):
        self.m['files'][0]['path']='../outside'
        (self.root/'MANIFEST.json').write_text(json.dumps(self.m),encoding='utf-8')
        self.assertEqual(release.verify(self.root)['local_status'],'PENDING')
    def test_duplicate_manifest_path_rejected(self):
        self.m['files'].append(self.m['files'][0])
        (self.root/'MANIFEST.json').write_text(json.dumps(self.m),encoding='utf-8')
        self.assertEqual(release.verify(self.root)['local_status'],'PENDING')
    def test_manifest_version_cannot_override_authority(self):
        self.m['version']='9.9.9'
        (self.root/'MANIFEST.json').write_text(json.dumps(self.m),encoding='utf-8')
        self.assertNotEqual(release.verify(self.root)['local_status'],'MATCHED')
    def test_sync_fresh_and_replace_keeps_backup(self):
        with tempfile.TemporaryDirectory() as t:
            target=Path(t)/'install'; backup=Path(t)/'backup'
            release.sync(self.root,target)
            original=(target/'SKILL.md').read_bytes()
            (target/'SKILL.md').write_text('old synthetic install',encoding='utf-8')
            with self.assertRaises(ValueError):release.sync(self.root,target)
            r=release.sync(self.root,target,backup,True)
            self.assertEqual(r['local_status'],'MATCHED')
            self.assertEqual((backup/'SKILL.md').read_text(),'old synthetic install')
            self.assertEqual((target/'SKILL.md').read_bytes(),original)
    def test_unknown_install_data_blocks_sync_without_deletion(self):
        with tempfile.TemporaryDirectory() as t:
            target=Path(t)/'install';release.sync(self.root,target)
            (target/'user.txt').write_text('synthetic user material',encoding='utf-8')
            with self.assertRaises(ValueError):release.sync(self.root,target,Path(t)/'backup',True)
            self.assertTrue((target/'user.txt').exists())
    def test_clone_metadata_is_explicitly_excluded_and_preserved(self):
        with tempfile.TemporaryDirectory() as t:
            target=Path(t)/'install';release.sync(self.root,target)
            (target/'.git').mkdir();(target/'.git/HEAD').write_text('synthetic metadata',encoding='utf-8')
            r=release.sync(self.root,target,Path(t)/'backup',True)
            self.assertEqual(r['local_status'],'MATCHED')
            self.assertEqual(r['excluded_metadata'],['.git'])
            self.assertEqual((target/'.git/HEAD').read_text(),'synthetic metadata')
            self.assertTrue((Path(t)/'backup/.git/HEAD').exists())
    def test_package_git_metadata_never_overwrites_target_or_enters_fresh_install(self):
        (self.root/'.git').mkdir()
        (self.root/'.git/HEAD').write_text('candidate metadata',encoding='utf-8')
        with tempfile.TemporaryDirectory() as t:
            fresh=Path(t)/'fresh';release.sync(self.root,fresh)
            self.assertFalse((fresh/'.git').exists())
            target=Path(t)/'existing';release.sync(self.root,target)
            (target/'.git').mkdir();head=target/'.git/HEAD';head.write_text('original metadata',encoding='utf-8')
            release.sync(self.root,target,Path(t)/'backup',True)
            self.assertEqual(head.read_text(),'original metadata')
    def test_online_cli_pending_is_nonzero_but_explicit_local_verify_succeeds(self):
        script=Path(release.__file__)
        local=subprocess.run([sys.executable,'-X','utf8',str(script),'verify',str(self.root)],capture_output=True,text=True,encoding='utf-8')
        pending=subprocess.run([sys.executable,'-X','utf8',str(script),'verify',str(self.root),'--online',
            '--repository','synthetic/fixture','--tag','v1.0.1','--asset','fixture.zip'],capture_output=True,text=True,encoding='utf-8')
        self.assertEqual(local.returncode,0)
        self.assertEqual(json.loads(pending.stdout)['release_identity'],'PENDING')
        self.assertEqual(pending.returncode,2)
    def test_remote_chain_simulation_including_asset_content(self):
        self.m['tag']='v1.0.1'
        (self.root/'MANIFEST.json').write_text(json.dumps(self.m),encoding='utf-8')
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,'w') as z:
            for p in self.root.iterdir():z.writestr(p.name,p.read_bytes())
        blob=buf.getvalue()
        def get(url):
            if '/commits/' in url:return {'sha':'a'*40}
            if '/git/ref/tags/' in url:return {'object':{'type':'commit','sha':'a'*40}}
            return dict(tag_name='v1.0.1',published_at='2000-01-01',draft=False,
                assets=[dict(name='candidate.zip',digest='sha256:'+release.digest(blob),
                    browser_download_url='https://github.com/synthetic/fixture/releases/download/v1.0.1/candidate.zip')])
        def remote(m,r,*args):
            return release.remote_identity(m,r,'synthetic/fixture','v1.0.1','candidate.zip',get,lambda u:blob)
        r=release.verify(self.root,True,remote=remote)
        self.assertEqual(r['release_identity'],'RELEASE_IDENTITY_VERIFIED')
        # A transport simulation exercises the branch; it is NOT a real release certification.
        (self.root/'SKILL.md').write_bytes(b'changed')
        self.assertEqual(release.verify(self.root,True,remote=remote)['release_identity'],'PENDING')
    def test_remote_tag_claim_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            release.remote_identity(self.m,self.root,'synthetic/fixture','v1.0.1','x')


class BuildTests(unittest.TestCase):
    def test_clean_commit_archive_excludes_user_formats_and_rejects_dirty_tree(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/'repo';root.mkdir();repo=root
            def git(*args):return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.STDOUT)
            git('init');git('config','user.name','Synthetic Test');git('config','user.email','synthetic@example.invalid')
            for n,d in [('VERSION','1.0.1\n'),('SKILL.md','synthetic\n'),('LICENSE','synthetic\n')]:
                (root/n).write_text(d,encoding='utf-8')
            (root/'docs').mkdir();(root/'docs/user.pdf').write_bytes(b'synthetic excluded file')
            git('add','.');git('commit','-m','synthetic fixture')
            dest=Path(t)/'candidate'
            r=release.build(root,dest)
            self.assertEqual(r['source_commit'],git('rev-parse','HEAD').decode().strip())
            self.assertFalse((dest/'docs/user.pdf').exists())
            self.assertEqual(release.verify(dest)['local_status'],'MATCHED')
            with zipfile.ZipFile(str(dest)+'.zip') as z:self.assertIn('SKILL.md',z.namelist())
            (root/'SKILL.md').write_text('dirty',encoding='utf-8')
            with self.assertRaises(ValueError):release.build(root,Path(t)/'dirty-candidate')


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        for name in ['v01.md','v02.md','audit.md']:(self.root/name).write_text('synthetic '+name,encoding='utf-8')
        self.req=dict(project='合成单校研究',phase='文献准备',phase_status='进行中',
            artifact='v01.md',version='v01',completed=['整理一轮资料'],confirmed=['研究学段'],
            pending=['工具版本'],blocked=['正式调查许可未核'],next_action='请核对新提供PDF的封面题名。',
            audit_entry='audit.md',expected_current=None)
    def tearDown(self):self.temp.cleanup()
    def test_v01_to_v02_preserves_history_and_changes_pointer(self):
        original=(self.root/'v01.md').read_bytes()
        handoff.update(self.root,self.req)
        self.req.update(artifact='v02.md',version='v02',expected_current='v01.md')
        s=handoff.update(self.root,self.req)
        self.assertEqual(handoff.current_artifact(self.root).name,'v02.md')
        self.assertEqual((self.root/'v01.md').read_bytes(),original)
        self.assertEqual(s['versions']['v01.md']['version_state'],'SUPERSEDED')
        self.assertEqual(s['versions']['v02.md']['review_state'],'PENDING_REVIEW')
        self.assertTrue((self.root/'audit/state-0001.json').exists())
        self.assertIn('[v02.md](v02.md)',(self.root/'CURRENT.md').read_text(encoding='utf-8'))
    def test_void_old_version_and_refuse_void_current_pointer(self):
        handoff.update(self.root,self.req)
        self.req.update(artifact='v02.md',version='v02',expected_current='v01.md',void=['v01.md'])
        s=handoff.update(self.root,self.req)
        self.assertEqual(s['versions']['v01.md']['version_state'],'VOID')
        s['current']='v01.md'
        (self.root/'project-state.json').write_text(json.dumps(s),encoding='utf-8')
        with self.assertRaises(ValueError):handoff.current_artifact(self.root)
    def test_stale_request_cannot_replace_current(self):
        handoff.update(self.root,self.req)
        self.req.update(artifact='v02.md',version='v02')
        with self.assertRaises(ValueError):handoff.update(self.root,self.req)
        self.assertEqual(handoff.current_artifact(self.root).name,'v01.md')
    def test_changed_old_artifact_blocks_transition(self):
        handoff.update(self.root,self.req)
        (self.root/'v01.md').write_text('modified',encoding='utf-8')
        self.req.update(artifact='v02.md',version='v02',expected_current='v01.md')
        with self.assertRaises(ValueError):handoff.update(self.root,self.req)
    def test_unknown_state_and_missing_action_not_inferred(self):
        self.req['phase_status']='unknown'
        with self.assertRaises(ValueError):handoff.update(self.root,self.req)
        self.req['phase_status']='进行中';self.req['next_action']=''
        with self.assertRaises(ValueError):handoff.update(self.root,self.req)
    def test_existing_student_entry_not_overwritten(self):
        (self.root/'CURRENT.md').write_text('student original',encoding='utf-8')
        with self.assertRaises(ValueError):handoff.update(self.root,self.req)
        self.assertEqual((self.root/'CURRENT.md').read_text(),'student original')
    def test_path_escape_and_managed_artifact_rejected(self):
        self.req['artifact']='../elsewhere.md'
        with self.assertRaises(ValueError):handoff.update(self.root,self.req)
    def test_student_entry_contains_concrete_action_and_boundaries(self):
        handoff.update(self.root,self.req)
        text=(self.root/'CURRENT.md').read_text(encoding='utf-8')
        self.assertIn(self.req['next_action'],text)
        self.assertIn('PENDING',text);self.assertIn('BLOCKED',text)
        self.assertNotIn('Literature ID',text)
    def test_external_audit_directory_link_rejected_before_any_write(self):
        with tempfile.TemporaryDirectory() as t:
            outside=Path(t);directory_link(self.root/'audit',outside)
            with self.assertRaises(ValueError):handoff.update(self.root,self.req)
            self.assertEqual(list(outside.iterdir()),[])
            self.assertFalse((self.root/'project-state.json').exists())
            self.assertFalse((self.root/'CURRENT.md').exists())


if __name__=='__main__':unittest.main()

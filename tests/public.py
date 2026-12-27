"""Public smoke tests: never dispatch CI or fetch a browser."""
import argparse, collections, hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--candidate-root',type=Path,required=True); a=p.parse_args()
root=a.candidate_root.resolve(); tool=root/'tools/webgpu.py'
corpus=Path(__file__).resolve().parents[1]/'fixtures/routes.txt'
def check(test,ok):
    if not ok: raise RuntimeError(test)
def command(*args):
    r=subprocess.run([sys.executable,str(tool),*args,'--json'],capture_output=True,text=True,timeout=8)
    return r.returncode,json.loads(r.stdout)
with tempfile.TemporaryDirectory(prefix='WebGPU 独立 测试 ') as folder:
    os.chdir(folder); evidence=Path('输入 回执');evidence.mkdir()
    scores=collections.Counter(); n=0
    for row in corpus.read_text(encoding='utf-8').splitlines():
        if not row or row.startswith('#'): continue
        target,q=row.split('|',1);rc,out=command('route',q)
        check(q,rc==0 and out['intent']==target and out['readFirst']=='references/00_expert_entry/hard_rules.md')
        scores[target]+=1;n+=1
    check('corpus shape',len(scores)==8 and min(scores.values())>=10)
    check('no match',command('route','zz_unknown_zz')[0]==3)
    rc,out=command('route','黑屏且帧率下降');check('both signals',rc==0 and out['signals']==['D01','W15'])
    check('generated index',command('audit')[0]==0)
    c,s,env='1'*40,'2'*40,'lab-A'
    raw=b'triangle:synthetic-for-verifier-only\n'; artifact=evidence/'result.txt';artifact.write_bytes(raw)
    base={'scope':'synthetic verifier controls','runId':'PUBLIC-01','candidate':c,'suiteCommit':s,'environment':env,'cases':[{'id':'case1','artifact':'result.txt','environment':env,'sha256':hashlib.sha256(raw).hexdigest()}]}
    def run(data,expected,detail=''):
        (evidence/'receipt.json').write_text(json.dumps(data),encoding='utf-8')
        rc,reply=command('verify','--evidence-dir',str(evidence),'--candidate',c,'--suite',s,'--environment',env)
        check(str((expected,reply)),rc==expected and (not detail or detail in str(reply)))
    run(base,0);run(dict(base,candidate='3'*40),1,'candidate mismatch')
    artifact.unlink();run(base,1,'invalid artifact');artifact.write_bytes(b'mutated');run(base,1,'digest mismatch');artifact.write_bytes(raw)
    run(dict(base,cases=base['cases']*2),1,'duplicate case')
    run(dict(base,cases=[dict(base['cases'][0],environment='lab-B')]),1,'mixed environment')
    print(json.dumps({'publicRoutes':dict(scores),'correct':n,'hardRuleLinks':n,'mixedSignals':'PASS','unknown':'NO_MATCH','index':'PASS','receiptControls':{'valid':1,'rejected':5},'runtime':sys.version.split()[0],'hardware':'NOT_RUN'}))

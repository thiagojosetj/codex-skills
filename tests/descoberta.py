import subprocess, json, os, threading
from pathlib import Path
p=subprocess.Popen(['codex.exe', 'app-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding='utf8')
timer=threading.Timer(20,p.kill)
timer.start()
def send(method,params,i=None):
    req=dict(method=method,params=params)
    if i is not None: req['id']=i
    print(json.dumps(req),file=p.stdin,flush=True)
    if i is None:return
    for line in p.stdout:
        obj=json.loads(line)
        if obj.get('id')==i:
            if 'error' in obj:raise ValueError(obj['error'])
            return obj['result']
    raise TimeoutError(method)
try:
    send('initialize',{'clientInfo':{'name':'skills_test','version':'1.0'}},1)
    send('initialized',{})
    data=send('skills/list',{'cwds':[os.getcwd()],'forceReload':True},2)['data']
    root = Path(__file__).resolve().parents[1] / 'skills'
    expected = {path.parent.name: path for path in root.glob('*/SKILL.md')}
    if not expected or not data:
        raise RuntimeError('Sem fontes ou resposta de descoberta')
    for item in data:
        for name, path in expected.items():
            matches = [s for s in item['skills'] if s['name'] == name]
            if len(matches) != 1 or not matches[0]['enabled']:
                raise RuntimeError(f'{name} ausente, duplicada ou desabilitada')
            skill = matches[0]
            if not path.samefile(skill['path']):
                raise RuntimeError(f'{name} usa outra fonte')
            if (skill.get('policy') or {}).get('allowImplicitInvocation') is False:
                raise RuntimeError(f'{name} sem seleção automática')
            print('OK', name)
finally:
    timer.cancel()
    p.terminate()
    p.wait(timeout=5)

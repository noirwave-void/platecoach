"""Owner-authorized local secret vault. Never emits plaintext credentials."""
import getpass
import json
import os
from pathlib import Path
import secrets
import subprocess

NAMES=('PLATECOACH_ADMIN_PASSWORD','PLATECOACH_NUTRITION_PASSWORD',
       'PLATECOACH_RECOMMENDATION_PASSWORD','PLATECOACH_PREFERENCE_PASSWORD')

def vault():
    path=Path(os.environ['LOCALAPPDATA'])/'PlateCoach/secrets/credentials.env'
    path.parent.mkdir(parents=True,exist_ok=True)
    identity=subprocess.check_output(['whoami'],text=True).strip()
    for target in (path.parent,):
        subprocess.run(['icacls',str(target),'/inheritance:r','/grant:r',identity+':(OI)(CI)F'],check=True,capture_output=True)
    values={}
    if path.exists():
        for line in path.read_text().splitlines():
            if '=' in line:
                key,value=line.split('=',1);values[key]=value
    for key in NAMES:values.setdefault(key,secrets.token_urlsafe(36))
    path.write_text(''.join(key+'='+value+'\n' for key,value in values.items()),encoding='utf-8')
    subprocess.run(['icacls',str(path),'/inheritance:r','/grant:r',identity+':F'],check=True,capture_output=True)
    return path,values

if __name__=='__main__':
    path,_=vault()
    print('Named credentials saved with current-user-only filesystem access. No secret values emitted.')

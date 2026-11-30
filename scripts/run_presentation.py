"""One-command isolated synthetic presentation. No Supabase credentials needed."""
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import urllib.request

ROOT=Path(__file__).resolve().parents[1]


def main():
    for port in (8010,5173):
        with socket.socket() as probe:
            try:probe.bind(('127.0.0.1',port))
            except OSError:raise SystemExit(f'Port {port} is already occupied. Stop the existing local demo first; no process was terminated.')
    env={k:v for k,v in os.environ.items() if not k.startswith(('PLATECOACH_','SUPABASE_','PG')) and k!='DATABASE_URL'}
    env.update(PLATECOACH_DEMO='1',VITE_PRESENTATION_MODE='1',
               PLATECOACH_PROXY_TARGET='http://127.0.0.1:8010',PYTHONUTF8='1',
               VITE_SUPABASE_URL='',VITE_SUPABASE_PUBLISHABLE_KEY='')
    commands=[([sys.executable,'-m','uvicorn','platecoach_api.presentation:create_demo_app','--factory',
                '--app-dir','backend/src','--host','127.0.0.1','--port','8010'],ROOT),
              ([shutil.which('npm.cmd') or shutil.which('npm'),'run','dev','--','--port','5173','--strictPort'],ROOT/'frontend')]
    processes=[]
    try:
        print('Preparing the local USDA catalogue and numerical runtime...',flush=True)
        for command,cwd in commands[:1]:
            flags={'creationflags':subprocess.CREATE_NEW_PROCESS_GROUP} if os.name=='nt' else {}
            processes.append(subprocess.Popen(command,cwd=cwd,env=env,**flags))
        for _ in range(360):
            if any(p.poll() is not None for p in processes):raise SystemExit('Presentation startup failed; see local server output above.')
            try:
                with urllib.request.urlopen('http://127.0.0.1:8010/health/live',timeout=1) as response:
                    if response.status==200:break
            except OSError:time.sleep(.25)
        else:raise SystemExit('Local backend did not become ready.')
        command,cwd=commands[1]
        flags={'creationflags':subprocess.CREATE_NEW_PROCESS_GROUP} if os.name=='nt' else {}
        processes.append(subprocess.Popen(command,cwd=cwd,env=env,**flags))
        print('\nPlateCoach presentation: http://127.0.0.1:5173\nSynthetic session only. USDA nutrition, real individual ML, durable local SQLite. Ctrl+C stops both servers.\n',flush=True)
        while all(p.poll() is None for p in processes):time.sleep(.5)
    except KeyboardInterrupt:pass
    finally:
        import signal
        for p in reversed(processes):
            if p.poll() is not None:continue
            try:p.send_signal(signal.CTRL_BREAK_EVENT) if os.name=='nt' else p.terminate()
            except OSError:pass
            try:p.wait(timeout=15)
            except subprocess.TimeoutExpired:
                if os.name=='nt':subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                else:p.kill()


if __name__=='__main__':main()

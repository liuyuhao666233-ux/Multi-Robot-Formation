@echo off
cd /d "%~dp0"
echo Keep this window open. Ubuntu u2204 and its desktop session must be running.
start "" /b powershell -NoProfile -Command "for($i=0;$i -lt 35;$i++){try{if((Invoke-WebRequest -UseBasicParsing http://127.0.0.1:18761/ -TimeoutSec 1).StatusCode -eq 200){Start-Process http://127.0.0.1:18761/;break}}catch{};Start-Sleep 1}"
ssh -tt -o ExitOnForwardFailure=yes -o ServerAliveInterval=5 -L 127.0.0.1:18761:127.0.0.1:18761 u2204 "cd ~/pad11 && bash run.sh --gui"
echo Simulation ended. If already running, open http://127.0.0.1:18761/
pause

$ErrorActionPreference='Stop'
Set-Location D:\lab\formation_control\pad11
node check.cjs
if($LASTEXITCODE){throw 'input regression'}
ssh -T u2204 'cd ~/pad11; python3 -m py_compile car.py; cat $(cat current)/state1'
if($LASTEXITCODE){throw 'ssh unavailable'}

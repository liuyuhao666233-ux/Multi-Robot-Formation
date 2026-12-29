@echo off
ssh -T u2204 "cd ~/pad11 && bash stop.sh"
timeout /t 4 /nobreak

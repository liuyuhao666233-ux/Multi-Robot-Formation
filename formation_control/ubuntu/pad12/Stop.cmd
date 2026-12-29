@echo off
ssh -T u2204 "cd ~/pad12 && bash stop.sh"
timeout /t 4 /nobreak

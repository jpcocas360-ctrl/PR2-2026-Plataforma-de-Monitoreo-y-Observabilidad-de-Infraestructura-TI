@echo off
title ByteCraft Monitor TI - Tunel Seguro SSH
set /p SERVER_USER="Usuario SSH (Enter para nathan_server): "
if "%SERVER_USER%"=="" set SERVER_USER=nathan_server
set /p SERVER_IP="IP del Servidor Central (Enter para 192.168.66.129): "
if "%SERVER_IP%"=="" set SERVER_IP=192.168.66.129

echo Conectando a %SERVER_USER%@%SERVER_IP%...
echo Portal Web disponible en: http://localhost:8080
ssh -N -L 3000:127.0.0.1:3000 -L 9090:127.0.0.1:9090 -L 9093:127.0.0.1:9093 -L 8080:127.0.0.1:8080 %SERVER_USER%@%SERVER_IP%
pause

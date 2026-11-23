@echo off
title EXIT_0 - React/Vite Frontend
set "PATH=C:\Program Files\Microsoft Visual Studio\18\Insiders\MSBuild\Microsoft\VisualStudio\NodeJs;%PATH%"
cd /d "%~dp0frontend"
echo ========================================================
echo  EXIT_0 Karar Destek Sistemi - Frontend Baslatiliyor...
echo  Tarayici Adresi: http://localhost:5173
echo ========================================================
npm run dev
pause

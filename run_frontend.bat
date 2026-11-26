@echo off
title EXIT_0 - React/Vite Frontend
cd /d "%~dp0frontend"
echo ========================================================
echo  EXIT_0 Karar Destek Sistemi - Frontend Baslatiliyor...
echo  Tarayici Adresi: http://localhost:5173
echo ========================================================
call npm run dev
pause

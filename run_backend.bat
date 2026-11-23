@echo off
title EXIT_0 - FastAPI Backend Server
cd /d "%~dp0backend"
echo ========================================================
echo  EXIT_0 Karar Destek Sistemi - Backend Baslatiliyor...
echo  Adres: http://localhost:8000
echo  Swagger API Dokumantasyonu: http://localhost:8000/docs
echo ========================================================
python -m uvicorn app.main:app --reload --port 8000
pause

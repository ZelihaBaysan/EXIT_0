@echo off
title EXIT_0 - Test Suite
cd /d "%~dp0backend"
echo ========================================================
echo  EXIT_0 Karar Destek Sistemi - Testler Calistiriliyor...
echo ========================================================
python -m pytest
echo.
pause

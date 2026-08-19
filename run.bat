@echo off
title RPA Tracker - Procesador de Solicitudes
echo ========================================
echo   RPA Tracker - Procesador de Solicitudes
echo ========================================
echo.
echo Presiona Ctrl+C para detener el bot.
echo.

:loop
echo [%date% %time%] Ejecutando bot...
pdm run python -m rpa_tracker.main
echo.
echo [%date% %time%] Esperando 60 segundos para la proxima ejecucion...
echo (Presiona cualquier tecla para pausar/reanudar)
timeout /t 60 /nobreak >nul
goto loop
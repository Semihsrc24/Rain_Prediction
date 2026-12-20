@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
set "OMP_NUM_THREADS=2"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
    if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
        "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" -m venv .venv
    ) else (
        py -3.12 -m venv .venv
    )
)
if not exist "%PY%" goto error
if not exist ".venv\raincast-21.ready" (
    echo Gerekli kutuphaneler yalnizca RainCast21 klasorunde kuruluyor...
    "%PY%" -m pip install --only-binary=:all: -r requirements.txt
    if errorlevel 1 goto error
    echo ready >".venv\raincast-21.ready"
)
"%PY%" app.py
if errorlevel 1 goto error
exit /b 0
:error
echo RainCast acilamadi. Python 3.12 ve kurulum icin internet baglantisini kontrol edin.
pause
exit /b 1

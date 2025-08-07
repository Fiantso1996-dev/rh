@echo off
REM Chemin vers l'interpréteur Python de votre environnement virtuel
set PYTHON_PATH="C:\Users\Fiantso\AppData\Local\Programs\Python\Python313\python.exe"

REM Chemin vers le dossier de votre projet Django (où se trouve manage.py)
set PROJECT_PATH="C:\Users\Fiantso\Desktop\rh_fonctinnonel\manage.py"

cd /d %PROJECT_PATH%
call %PYTHON_PATH% manage.py runserver 192.168.0.34:8000
PAUSE
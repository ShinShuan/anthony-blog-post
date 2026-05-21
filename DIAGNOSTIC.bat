@echo off
title Diagnostic du Blog Anthony
echo.
echo ================================================
echo   DIAGNOSTIC DU BLOG ANTHONY
echo ================================================
echo.

REM Aller dans le répertoire du script
cd /d "%~dp0"
echo [INFO] Repertoire de travail : %cd%
echo.

REM 1. Verifier Python
echo [ETAPE 1] Verification de Python...
where python >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python introuvable dans le PATH
    echo.
    echo SOLUTION :
    echo  1. Telechargez Python depuis https://python.org/downloads/windows/
    echo  2. Lors de l'installation, COCHEZ absolument : "Add Python to PATH"
    echo  3. Redemarrez cet outil de diagnostic
    echo.
    pause
    exit /b 1
)
python --version
echo [OK] Python trouve
echo.

REM 2. Verifier la presence des fichiers essentiels
echo [ETAPE 2] Verification des fichiers du projet...
if not exist "app.py" (
    echo [ERREUR] Fichier app.py MANQUANT !
    echo.
    echo Ce fichier doit etre present dans ce dossier.
    echo Contenu actuel du dossier :
    dir /b
    echo.
    pause
    exit /b 1
)
echo [OK] app.py trouve

if not exist "requirements.txt" (
    echo [ATTENTION] Fichier requirements.txt manquant (sera cree automatiquement)
    echo Flask==2.3.2 > requirements.txt
    echo gunicorn==20.1.0 >> requirements.txt
    echo Markdown==3.4.3 >> requirements.txt
)
echo [OK] requirements.txt present

if not exist "posts" (
    echo [INFO] Dossier posts manquant (creation...)
    mkdir posts
    echo # Premier article de test > posts\test.md
    echo. >> posts\test.md
    echo Ceci est un article de test pour verifier que le blog fonctionne. >> posts\test.md
)
echo [OK] dossier posts present

REM 3. Verifier les dependances Python
echo.
echo [ETAPE 3] Verification des dependances Python...
echo Tentative d'importation de Flask et Markdown...
python -c "
import sys
try:
    import flask
    print('[OK] Flask version:', flask.__version__)
except ImportError as e:
    print('[ERREUR] Flask manquant:', e)
    sys.exit(1)

try:
    import markdown
    print('[OK] Markdown version:', markdown.__version__)
except ImportError as e:
    print('[ERREUR] Markdown manquant:', e)
    sys.exit(1)
"
if errorlevel 1 (
    echo.
    echo [ERREUR] Dependances manquantes - Installation en cours...
    pip install --quiet flask markdown
    if errorlevel 1 (
        echo [ERREUR CRITIQUE] Impossible d'installer les dependances !
        echo.
        echo Essayez manuellement :
        echo   pip install flask markdown
        echo.
        pause
        exit /b 1
    )
    echo [OK] Dependances installees avec succes
)

REM 4. Test de l'application Flask
echo.
echo [ETAPE 4] Test de l'application Flask...
echo Verification de la syntaxe de app.py...
python -m py_compile app.py >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Erreur de syntaxe dans app.py !
    echo.
    python -m py_compile app.py
    echo.
    pause
    exit /b 1
)
echo [OK] Syntaxe de app.py correcte

echo.
echo [ETAPE 5] Test de demarrage du serveur (5 secondes)...
echo.
echo Le serveur va demarrer sur le port 5000 pendant 5 secondes seulement
echo pour verifier qu'il fonctionne correctement.
echo.
echo Ouvrez votre navigateur et allez sur : http://localhost:5000
echo Si vous voyez le tableau de bord, tout fonctionne !
echo.
echo Le serveur s'arrettera automatiquement dans 5 secondes...
echo.
echo ================================================
echo.

REM Lancer le serveur en arriere-plan pendant 5 secondes puis le tuer
start "" /b python app.py
set SERVER_PID=%!
timeout /t 5 >nul
taskkill /f /im python.exe >nul 2>&1

echo [INFO] Test termine.
echo.
echo Si vous avez vu le tableau de bord dans votre navigateur pendant ces 5 secondes,
echo alors l'application fonctionne correctement.
echo.
echo Pour utiliser le blog normalement :
echo   Double-cliquez sur START_BLOG.bat
echo   Ou executez dans une invite de commande :
echo      python app.py
echo.
pause
@echo off
cd /d "%~dp0"
title Blog Anthony - Demarrage
echo.
echo ================================================
echo   DEMARRAGE DU BLOG ANTHONY
echo ================================================
echo.

REM Verifier que app.py existe
if not exist "app.py" (
    echo [ERREUR FATALE] Fichier app.py introuvable !
    echo.
    echo Ce script doit être placé dans le meme dossier que :
    echo   - app.py
    echo   - le dossier posts/
    echo   - requirements.txt
    echo.
    echo Dossier actuel : %cd%
    echo.
    pause
    exit /b 1
)

REM Verifier le dossier posts
if not exist "posts" (
    echo [INFO] Creation du dossier posts...
    mkdir posts
)

REM Compter les articles Markdown
set /a nb_articles=0
for %%f in (posts\*.md) do set /a nb_articles+=1
echo [INFO] %nb_articles% article(s) Markdown detecte(s)

REM Verifier l'installation de Python
where python >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python non trouve dans le PATH
    echo.
    echo 1. Installez Python depuis https://www.python.org/downloads/
    echo 2. Lors de l'installation, COCHEZ la case "Add Python to PATH"
    echo 3. Redemarrez ce script apres installation
    echo.
    pause
    exit /b 1
)

REM Verifier la version de Python
python --version

REM Verifier les dependances essentielles
echo.
echo [VERIFICATION] Dependances Python...
python -c "import sys; import flask; import markdown; print('OK: Flask et Markdown disponibles')" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installation des dependances requises...
    echo.
    pip install --quiet flask markdown
    if errorlevel 1 (
        echo [ERREUR] Echec de l'installation des dependances !
        echo.
        echo Essayez manuellement dans une invite de commande :
        echo   pip install flask markdown
        echo.
        pause
        exit /b 1
    )
    echo [OK] Dependances installees avec succes
)

REM Afficher les instructions
echo.
echo ================================================
echo   INFORMATIONS DE CONNEXION
echo ================================================
echo.
echo Serveur demarrage...
echo Tableau de bord : http://localhost:5000
echo.
echo NOTE : Le serveur fonctionne en mode debug
echo        Modifiez les articles dans le dossier posts/
echo        puis rafraichissez la page pour voir les changements
echo.
echo Pour ARRETER le serveur : Retournez dans cette fenetre
echo        et appuyez sur Ctrl+C
echo.
echo ================================================
echo.

REM Lancer l'application Flask
python app.py

REM Cette ligne ne sera atteinte que si le serveur s'arrete
echo.
echo [INFO] Serveur arrete.
echo.
pause
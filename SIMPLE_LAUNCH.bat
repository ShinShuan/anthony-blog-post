@echo off
title Blog Anthony - Lancement Simple
echo.
echo ================================================
echo   BLOG ANTHONY - LANCEMENT SIMPLE
echo ================================================
echo.

REM Vérifier le répertoire actuel
if not exist app.py (
    echo [ERREUR] Fichier app.py introuvable !
    echo.
    echo Veuillez placer ce fichier dans le meme dossier que app.py
    echo.
    pause
    exit /b 1
)

REM Vérifier le dossier posts
if not exist posts (
    echo [INFO] Creation du dossier posts...
    mkdir posts
)

REM Compter les articles existants
set /a count=0
for %%f in (posts\*.md) do set /a count+=1
echo [INFO] %count% article(s) trouve(s) dans le dossier posts

REM Vérifier Python
where python >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python introuvable dans le PATH !
    echo.
    echo Installez Python depuis https://python.org
    echo Puis ajoutez-le au PATH lors de l'installation
    echo.
    pause
    exit /b 1
)

REM Vérifier les dépendances
python -c "import flask, markdown" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Installation des dependances requises...
    pip install flask markdown >nul
    if errorlevel 1 (
        echo [ERREUR] Echec de l'installation des dependances !
        echo.
        echo Essayez manuellement : pip install flask markdown
        echo.
        pause
        exit /b 1
    )
    echo [OK] Dependances installees avec succes
)

REM Lancer l'application
echo.
echo [INFO] Demarrage du serveur Flask...
echo [INFO] Tableau de bord disponible sur : http://localhost:5000
echo [INFO] Appuyez sur Ctrl+C pour arreter le serveur
echo.
echo ================================================

python app.py

echo.
echo [INFO] Serveur arrete.
pause
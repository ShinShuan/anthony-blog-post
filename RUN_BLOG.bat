@echo off
echo ==================================================
echo Lancement du blog Anthony
echo ==================================================
echo.

REM Vérifier que nous sommes dans le bon répertoire
if not exist app.py (
    echo ERREUR : Le fichier app.py est introuvable dans le répertoire actuel
    echo Veuillez exécuter ce script depuis le répertoire du projet
    pause
    exit /b 1
)

REM Vérifier l'existence du dossier posts
if not exist posts (
    echo Création du dossier posts...
    mkdir posts
)

REM Installer les dépendances si nécessaire
if not exist venv (
    echo Création de l'environnement virtuel...
    python -m venv venv
)

echo Activation de l'environnement virtuel...
call venv\Scripts\activate

echo Installation des dépendances...
pip install -r requirements.txt

echo.
echo Démarrage du serveur Flask...
echo Tableau de bord disponible sur : http://localhost:5000
echo Appuyez sur Ctrl+C pour arrêter le serveur
echo.
echo ==================================================

REM Lancer l'application Flask
python app.py

echo.
echo Serveur arrêté.
pause
#!/usr/bin/env python3
"""
Script de lancement du blog Anthony avec ouverture automatique du navigateur
"""

import subprocess
import webbrowser
import time
import threading
import sys
import os

def open_browser():
    """Ouvre le navigateur après un délai pour laisser le temps au serveur de démarrer"""
    time.sleep(3)  # Attendre 3 secondes pour que le serveur démarre
    try:
        webbrowser.open('http://localhost:5000')
        print("Navigateur ouvert sur http://localhost:5000")
    except Exception as e:
        print(f"Impossible d'ouvrir le navigateur automatiquement : {e}")
        print("Veuillez ouvrir manuellement votre navigateur sur http://localhost:5000")

def main():
    print("=" * 50)
    print("Lancement du blog Anthony")
    print("=" * 50)
    print("Démarrage du serveur Flask...")
    
    # Vérifier que nous sommes dans le bon répertoire
    if not os.path.exists('app.py'):
        print("ERREUR : Le fichier app.py est introuvable dans le répertoire actuel")
        print("Veuillez exécuter ce script depuis le répertoire du projet")
        input("Appuyez sur Entrée pour quitter...")
        return 1
    
    # Démarrer l'ouverture du navigateur dans un thread séparé
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    try:
        # Importer et exécuter l'application Flask
        from app import app
        print("Serveur démarré ! Appuyez sur Ctrl+C pour arrêter")
        app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
    except KeyboardInterrupt:
        print("\nArrêt du serveur...")
    except Exception as e:
        print(f"ERREUR lors du démarrage du serveur : {e}")
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
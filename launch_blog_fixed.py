#!/usr/bin/env python3
"""
Script de lancement du blog Anthony avec ouverture automatique du navigateur
Version corrigée pour garder le terminal ouvert
"""

import webbrowser
import time
import threading
import sys
import os
import traceback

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
    
    # Vérifier que nous sommes dans le bon répertoire
    if not os.path.exists('app.py'):
        print("ERREUR : Le fichier app.py est introuvable dans le répertoire actuel")
        print("Veuillez exécuter ce script depuis le répertoire du projet")
        input("Appuyez sur Entrée pour quitter...")
        return 1
    
    # Vérifier l'existence du dossier posts
    if not os.path.exists('posts'):
        print("Création du dossier posts...")
        os.makedirs('posts')
    
    # Démarrer l'ouverture du navigateur dans un thread séparé
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    try:
        # Importer et exécuter l'application Flask
        print("Importation de l'application...")
        from app import app
        print("Serveur démarré !")
        print("Tableau de bord disponible sur : http://localhost:5000")
        print("Appuyez sur Ctrl+C pour arrêter le serveur")
        print("-" * 50)
        
        # Démarrer le serveur sans use_reloader pour éviter les problèmes
        app.run(host='0.0.0.0', port=5000, debug=False)
        
    except ImportError as e:
        print(f"ERREUR d'importation : {e}")
        print("Vérifiez que toutes les dépendances sont installées :")
        print("  pip install -r requirements.txt")
        traceback.print_exc()
        input("Appuyez sur Entrée pour quitter...")
        return 1
    except Exception as e:
        print(f"ERREUR lors du démarrage du serveur : {e}")
        traceback.print_exc()
        input("Appuyez sur Entrée pour quitter...")
        return 1
    
    # Cette ligne ne sera atteinte que si le serveur s'arrête normalement
    print("\nServeur arrêté.")
    return 0

if __name__ == '__main__':
    try:
        result = main()
        sys.exit(result)
    except KeyboardInterrupt:
        print("\nArrêt demandé par l'utilisateur.")
        sys.exit(0)
    except Exception as e:
        print(f"ERREUR inattendue : {e}")
        traceback.print_exc()
        input("Appuyez sur Entrée pour quitter...")
        sys.exit(1)
#!/usr/bin/env python3
"""
Script simple pour tester l'application Flask
"""

import sys
import os

def main():
    print("Test de l'application Flask...")
    
    # Vérifier les fichiers nécessaires
    if not os.path.exists('app.py'):
        print("ERREUR : app.py introuvable")
        return 1
    
    if not os.path.exists('posts'):
        print("INFO : Création du dossier posts")
        os.makedirs('posts')
    
    # Vérifier qu'il y a des articles
    md_files = [f for f in os.listdir('posts') if f.endswith('.md')]
    print(f"INFO : {len(md_files)} articles trouvés dans le dossier posts")
    
    # Essayer d'importer l'application
    try:
        print("Importation de l'application...")
        from app import app
        print("SUCCÈS : Application importée correctamente")
        
        # Tester la fonction get_posts
        from app import get_posts
        posts = get_posts()
        print(f"INFO : {len(posts)} articles récupérés par get_posts()")
        
        for i, post in enumerate(posts):
            print(f"  Article {i+1}: {post['title']}")
        
        print("\nL'application semble fonctionner correctement.")
        print("Pour lancer le serveur, utilisez :")
        print("  python app.py")
        print("Puis ouvrez votre navigateur sur : http://localhost:5000")
        
        return 0
        
    except Exception as e:
        print(f"ERREUR lors de l'importation : {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())
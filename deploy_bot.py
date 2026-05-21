#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de déploiement pour le bot SEO/GEO Anthony
Ce script automatise le déploiement du bot sur un VPS
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path

def run_command(command, cwd=None):
    """Exécute une commande et retourne le résultat"""
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            check=True, 
            capture_output=True, 
            text=True,
            cwd=cwd
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Erreur lors de l'exécution de la commande : {command}")
        print(f"Message d'erreur : {e.stderr}")
        return None

def check_root():
    """Vérifie si le script est exécuté avec des privilèges root"""
    return os.geteuid() == 0

def create_bot_directory(project_dir):
    """Crée le répertoire du bot"""
    bot_dir = project_dir / "blog-bot"
    if not bot_dir.exists():
        print("Création du répertoire du bot...")
        bot_dir.mkdir(parents=True)
        return bot_dir
    else:
        print(f"Le répertoire du bot existe déjà : {bot_dir}")
        return bot_dir

def copy_bot_files(source_dir, bot_dir):
    """Copie les fichiers du bot vers le répertoire d'installation"""
    files_to_copy = ["bot.py", ".env.example"]
    
    for file_name in files_to_copy:
        source_file = source_dir / file_name
        dest_file = bot_dir / file_name
        
        if source_file.exists():
            print(f"Copie de {file_name}...")
            # Lire le contenu source et l'écrire en destination
            with open(source_file, 'r', encoding='utf-8') as f_src:
                content = f_src.read()
            with open(dest_file, 'w', encoding='utf-8') as f_dest:
                f_dest.write(content)
        else:
            print(f"Attention : Le fichier source {source_file} n'existe pas")

def install_dependencies(bot_dir):
    """Installe les dépendances Python nécessaires"""
    print("Installation des dépendances Python...")
    # Utiliser pip3 directement (à adapter selon l'environnement)
    run_command("pip3 install requests python-dotenv", cwd=bot_dir)
    return True

def create_env_file(bot_dir):
    """Crée le fichier .env à partir de l'exemple"""
    env_example = bot_dir / ".env.example"
    env_file = bot_dir / ".env"
    
    if env_example.exists() and not env_file.exists():
        print("Création du fichier .env à partir de l'exemple...")
        import shutil
        shutil.copy(env_example, env_file)
        print(f"Fichier .env créé à {env_file}")
        print("IMPORTANT : Éditez ce fichier pour ajouter vos vraies clés API et identifiants")
        return True
    elif env_file.exists():
        print("Le fichier .env existe déjà")
        return True
    else:
        print("Erreur : Impossible de créer le fichier .env")
        return False

def setup_cron_job(bot_dir):
    """Configure une tâche cron pour exécuter le bot chaque lundi à 09h00"""
    cron_line = f"0 9 * * 1 /usr/bin/python3 {bot_dir}/bot.py >> {bot_dir}/bot.log 2>&1"
    
    print("Configuration de la tâche cron...")
    try:
        # Récupérer la crontab actuelle
        current_cron = run_command("crontab -l")
        if current_cron is None:
            current_cron = ""
        
        # Ajouter notre ligne si elle n'existe pas déjà
        if cron_line not in current_cron:
            new_cron = current_cron + "\n" + cron_line if current_cron else cron_line
            # Écrire la nouvelle crontab
            process = subprocess.Popen(['crontab', '-'], stdin=subprocess.PIPE, text=True)
            process.communicate(input=new_cron)
            print("Tâche cron configurée avec succès")
            return True
        else:
            print("La tâche cron existe déjà")
            return True
    except Exception as e:
        print(f"Erreur lors de la configuration de la tâche cron : {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Script de déploiement pour le bot SEO/GEO Anthony")
    parser.add_argument("--project-dir", help="Répertoire du projet", default=".")
    parser.add_argument("--setup-cron", action="store_true", help="Configurer la tâche cron d'automatisation")
    parser.add_argument("--skip-deps", action="store_true", help="Ignorer l'installation des dépendances")
    
    args = parser.parse_args()
    
    project_dir = Path(args.project_dir).resolve()
    print(f"Déploiement du bot Anthony dans {project_dir}")
    
    # Vérifier que nous sommes dans le bon répertoire
    if not (project_dir / "bot.py").exists():
        print("Erreur : Le fichier bot.py n'existe pas dans le répertoire spécifié")
        print("Assurez-vous d'être dans le répertoire contenant les fichiers du bot")
        return 1
    
    # Créer le répertoire du bot (simulation - en réalité, cela se ferait sur le VPS)
    bot_dir = create_bot_directory(project_dir)
    
    # Copier les fichiers
    copy_bot_files(project_dir, bot_dir)
    
    # Installer les dépendances
    if not args.skip_deps:
        if not install_dependencies(bot_dir):
            print("Erreur lors de l'installation des dépendances")
            return 1
    
    # Créer le fichier .env
    if not create_env_file(bot_dir):
        print("Erreur lors de la création du fichier .env")
        return 1
    
    # Configurer la tâche cron si demandé
    if args.setup_cron:
        if not setup_cron_job(bot_dir):
            print("Attention : Échec de la configuration de la tâche cron")
    
    print("\nDéploiement du bot terminé !")
    print("\nProchaines étapes :")
    print("1. Éditez le fichier .env avec vos véritables identifiants :")
    print(f"   nano {bot_dir}/.env")
    print("2. Testez le bot :")
    print(f"   cd {bot_dir}")
    print("   python3 bot.py")
    print("3. Si vous avez configuré la tâche cron, elle s'exécutera chaque lundi à 09h00")
    print("4. Sinon, vous pouvez exécuter manuellement le bot quand vous le souhaitez")
    print("\nPour voir les logs :")
    print(f"   tail -f {bot_dir}/bot.log")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
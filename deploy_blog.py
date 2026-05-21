#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de déploiement pour le blog Anthony
Ce script automatise le déploiement d'un blog simple utilisant Flask sur un VPS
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

def create_virtualenv(project_dir):
    """Crée un environnement virtuel Python"""
    venv_path = project_dir / "venv"
    if not venv_path.exists():
        print("Création de l'environnement virtuel...")
        run_command(f"{sys.executable} -m venv {venv_path}", cwd=project_dir)
        return True
    else:
        print("L'environnement virtuel existe déjà.")
        return False

def install_dependencies(project_dir):
    """Installe les dépendances Python"""
    venv_pip = project_dir / "venv" / "bin" / "pip"
    if not venv_pip.exists():
        # Windows path
        venv_pip = project_dir / "venv" / "Scripts" / "pip.exe"
    
    requirements_file = project_dir / "requirements.txt"
    if requirements_file.exists():
        print("Installation des dépendances...")
        run_command(f"{venv_pip} install -r {requirements_file}", cwd=project_dir)
        return True
    else:
        print("Fichier requirements.txt non trouvé.")
        return False

def create_systemd_service(project_dir, username):
    """Crée le fichier de service systemd"""
    service_content = f"""[Unit]
Description=Gunicorn instance to serve mon_blog
After=network.target

[Service]
User={username}
Group=www-data
WorkingDirectory={project_dir}
Environment="PATH={project_dir}/venv/bin"
ExecStart={project_dir}/venv/bin/gunicorn --workers 3 --bind unix:{project_dir}/mon_blog.sock -m 007 app:app

[Install]
WantedBy=multi-user.target
"""
    
    service_path = Path("/etc/systemd/system/mon_blog.service")
    try:
        with open(service_path, 'w') as f:
            f.write(service_content)
        print(f"Service systemd créé à {service_path}")
        return True
    except PermissionError:
        print("Erreur : Privilèges root requis pour créer le service systemd")
        return False
    except Exception as e:
        print(f"Erreur lors de la création du service systemd : {e}")
        return False

def create_nginx_config(project_dir, domain, username):
    """Crée la configuration Nginx"""
    nginx_content = f"""server {{
    listen 80;
    server_name {domain} www.{domain};

    location {{
        include proxy_params;
        proxy_pass http://unix:{project_dir}/mon_blog.sock;
    }}
}}
"""
    
    nginx_path = Path(f"/etc/nginx/sites-available/{domain}")
    try:
        with open(nginx_path, 'w') as f:
            f.write(nginx_content)
        print(f"Configuration Nginx créée à {nginx_path}")
        
        # Activer le site
        enabled_path = Path(f"/etc/nginx/sites-enabled/{domain}")
        if not enabled_path.exists():
            enabled_path.symlink_to(nginx_path)
            print(f"Site Nginx activé : {domain}")
        
        return True
    except PermissionError:
        print("Erreur : Privilèges root requis pour créer la configuration Nginx")
        return False
    except Exception as e:
        print(f"Erreur lors de la création de la configuration Nginx : {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Script de déploiement pour le blog Anthony")
    parser.add_argument("--domain", help="Nom de domaine pour le blog (ex: example.com)")
    parser.add_argument("--username", help="Nom d'utilisateur système", default=os.getenv("USER"))
    parser.add_argument("--project-dir", help="Répertoire du projet", default=".")
    parser.add_argument("--skip-nginx", action="store_true", help="Ignorer la configuration Nginx")
    parser.add_argument("--skip-systemd", action="store_true", help="Ignorer la création du service systemd")
    
    args = parser.parse_args()
    
    project_dir = Path(args.project_dir).resolve()
    username = args.username
    
    print(f"Déploiement du blog Anthony dans {project_dir}")
    print(f"Utilisateur système : {username}")
    
    # Vérifier que nous sommes dans le bon répertoire
    if not (project_dir / "app.py").exists():
        print("Erreur : Le fichier app.py n'existe pas dans le répertoire spécifié")
        print("Assurez-vous d'être dans le répertoire contenant les fichiers du blog")
        return 1
    
    # Créer l'environnement virtuel
    create_virtualenv(project_dir)
    
    # Installer les dépendances
    if not install_dependencies(project_dir):
        print("Erreur lors de l'installation des dépendances")
        return 1
    
    # Créer le service systemd (si demandé et si root)
    if not args.skip_systemd:
        if check_root():
            if not create_systemd_service(project_dir, username):
                print("Attention : Échec de la création du service systemd")
        else:
            print("Attention : Privilèges root requis pour créer le service systemd")
            print("Vous devrez le créer manuellement plus tard")
    
    # Créer la configuration Nginx (si demandé et si root)
    if not args.skip_nginx and args.domain:
        if check_root():
            if not create_nginx_config(project_dir, domain=args.domain, username=username):
                print("Attention : Échec de la création de la configuration Nginx")
        else:
            print("Attention : Privilèges root requis pour créer la configuration Nginx")
            print("Vous devrez le configurer manuellement plus tard")
    
    print("\nDéploiement initial terminé !")
    print("\nProchaines étapes :")
    print("1. Éditez le fichier blog_post.md avec votre contenu")
    print("2. Si vous avez des privilèges root :")
    print("   sudo systemctl daemon-reload")
    print("   sudo systemctl start mon_blog")
    print("   sudo systemctl enable mon_blog")
    print("   sudo nginx -t && sudo systemctl restart nginx")
    print("3. Si vous n'avez pas de privilèges root, vous devrez configurer manuellement:")
    print("   - Le service systemd")
    print("   - La configuration Nginx")
    print("\nPour tester localement :")
    print("   source venv/bin/activate")
    print("   python app.py")
    print("   Puis ouvrez http://localhost:5000 dans votre navigateur")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
#!/usr/bin/env python3
"""
Script de déploiement pour le VPS Anthony
Exécutez ce script SUR votre VPS après avoir pushé sur GitHub.
Ne contient aucun secret — vous devrez remplir le .env manuellement.
"""

import subprocess
import sys
import os

def run(cmd, cwd=None):
    print(f"  $ {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    ok = result.returncode == 0
    if not ok:
        for line in result.stderr.strip().split("\n")[-3:]:
            print(f"  ⚠ {line}")
    return ok

def main():
    print("=" * 60)
    print("  DÉPLOIEMENT ANTHONY BLOG SUR VPS")
    print("=" * 60)

    workdir = "/opt/anthony-blog"
    os.chdir("/opt")

    # 1. Clone/pull
    if os.path.exists(workdir):
        print("\n[1/5] Mise à jour du dépôt...")
        run("git pull", cwd=workdir)
    else:
        print("\n[1/5] Clonage du dépôt...")
        run("git clone https://github.com/ShinShuan/anthony-blog-post.git anthony-blog")

    os.chdir(workdir)

    # 2. Dépendances
    print("\n[2/5] Installation des dépendances...")
    run("apt install -y python3 python3-pip python3-venv >/dev/null 2>&1")
    run("python3 -m venv venv")
    run("venv/bin/pip install -r requirements.txt requests python-dotenv")

    # 3. .env
    print("\n[3/5] Configuration du .env...")
    if not os.path.exists(".env"):
        run("cp .env.example .env")
        print("  ⚠  Éditez .env avec vos identifiants : nano .env")
        print("     OPENROUTER_API_KEY, WP_SITE, WP_USER, WP_APP_PASS, WP_HIDDEN_CAT_ID")
    else:
        print("  .env déjà présent, inchangé.")
    run("chmod 600 .env")

    # 4. Test du bot
    print("\n[4/5] Test du bot...")
    run("venv/bin/python bot.py")

    # 5. Lancement Flask
    print("\n[5/5] Lancement du blog...")
    run("nohup venv/bin/python app.py > blog.log 2>&1 &")

    print("\n" + "=" * 60)
    print("  TERMINÉ")
    print("=" * 60)

if __name__ == "__main__":
    main()
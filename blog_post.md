# Guide de déploiement d'une application web simple avec Python

## Introduction

Ce guide vous explique comment créer et déployer une application web simple utilisant Python et Flask sur votre VPS (Virtual Private Server). Cette application servira un blog statique en format Markdown.

## Prérequis

Avant de commencer, assurez-vous d'avoir :

1. Un serveur VPS avec accès root ou sudo
2. Un système d'exploitation basé sur Linux (Ubuntu/Debian recommandé)
3. Un nom de domaine pointant vers votre serveur (optionnel mais recommandé)
4. Connaissances de base en ligne de commande

## Étape 1 : Préparer votre serveur

Connectez-vous à votre serveur VPS via SSH :

```bash
ssh votre_utilisateur@votre_adresse_ip
```

Mettez à jour votre système :

```bash
sudo apt update && sudo apt upgrade -y
```

Installez les dépendances nécessaires :

```bash
sudo apt install -y python3 python3-pip python3-venv nginx git
```

## Étape 2 : Créer l'application

### Créer un répertoire pour votre projet

```bash
mkdir -p ~/mon_blog
cd ~/mon_blog
```

### Créer un environnement virtuel Python

```bash
python3 -m venv venv
source venv/bin/activate
```

### Installer les dépendances Python

```bash
pip install flask gunicorn
```

### Créer les fichiers de l'application

Créez le fichier principal de l'application `app.py` :

```python
from flask import Flask, render_template_string
import markdown
import os

app = Flask(__name__)

# Charger le contenu du blog depuis un fichier markdown
def load_blog_content():
    try:
        with open('blog_post.md', 'r', encoding='utf-8') as f:
            content = f.read()
        return markdown.markdown(content)
    except FileNotFoundError:
        return "<h1>Erreur : Fichier de blog non trouvé</h1>"

@app.route('/')
def index():
    blog_content = load_blog_content()
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Mon Blog Anthony</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }
            .container { max-width: 800px; margin: 0 auto; }
            header { border-bottom: 2px solid #eee; padding-bottom: 20px; }
            footer { margin-top: 40px; padding-top: 20px; border-top: 1px solid #eee; color: #666; }
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>Mon Blog Anthony</h1>
                <p>Un blog simple déployé avec Python</p>
            </header>
            <main>
                {{ content | safe }}
            </main>
            <footer>
                <p>&copy; 2026 Anthony Blog. Tous droits réservés.</p>
            </footer>
        </div>
    </body>
    </html>
    ''', content=blog_content)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
```

Créez également un fichier `requirements.txt` pour gérer les dépendances :

```
Flask==2.3.2
gunicorn==20.1.0
Markdown==3.4.3
```

Installez ces dépendances dans votre environnement virtuel :

```bash
pip install -r requirements.txt
```

## Étape 3 : Configurer Gunicorn

Créez un fichier de service systemd pour exécuter votre application avec Gunicorn :

```bash
sudo nano /etc/systemd/system/mon_blog.service
```

Ajoutez le contenu suivant :

```
[Unit]
Description=Gunicorn instance to serve mon_blog
After=network.target

[Service]
User=votre_utilisateur
Group=www-data
WorkingDirectory=/home/votre_utilisateur/mon_blog
Environment="PATH=/home/votre_utilisateur/mon_blog/venv/bin"
ExecStart=/home/votre_utilisateur/mon_blog/venv/bin/gunicorn --workers 3 --bind unix:mon_blog.sock -m 007 app:app

[Install]
WantedBy=multi-user.target
```

Remplacez `votre_utilisateur` par votre nom d'utilisateur réel.

Activez et démarrez le service :

```bash
sudo systemctl start mon_blog
sudo systemctl enable mon_blog
```

## Étape 4 : Configurer Nginx

Créez une configuration Nginx pour votre site :

```bash
sudo nano /etc/nginx/sites-available/mon_blog
```

Ajoutez le contenu suivant :

```
server {
    listen 80;
    server_name votre_domain.com www.votre_domain.com;

    location / {
        include proxy_params;
        proxy_pass http://unix:/home/votre_utilisateur/mon_blog/mon_blog.sock;
    }
}
```

Remplacez `votre_domain.com` par votre nom de domaine réel, ou utilisez l'adresse IP de votre serveur si vous n'avez pas de domaine.

Activez la configuration et testez Nginx :

```bash
sudo ln -s /etc/nginx/sites-available/mon_blog /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

## Étape 5 : Sécuriser votre site (optionnel mais recommandé)

Pour activer HTTPS avec Let's Encrypt :

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d votre_domain.com -d www.votre_domain.com
```

Suivez les instructions à l'écran pour obtenir et installer votre certificat SSL.

## Étape 6 : Gérer votre contenu

Pour mettre à jour votre blog, modifiez simplement le fichier `blog_post.md` dans votre répertoire de projet, puis redémarrez l'application :

```bash
cd ~/mon_blog
# Éditez votre fichier blog_post.md
sudo systemctl restart mon_blog
```

## Conclusion

Votre blog est maintenant déployé et accessible via votre navigateur à l'adresse de votre serveur VPS. Vous avez une application web fonctionnelle qui :

1. Sert votre contenu Markdown converti en HTML
2. Utilise Flask comme framework web léger
3. Est servie par Gunicorn pour de meilleures performances
4. Est proxymée par Nginx pour gérer les connexions entrantes
5. Peut être sécurisée avec HTTPS gratuitement via Let's Encrypt

Vous pouvez désormais ajouter plus de fonctionnalités à votre application selon vos besoins !

---
*Déployé avec ❤️ utilisant Python et Flask*
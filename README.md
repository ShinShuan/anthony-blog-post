# Déploiement d'un blog simple avec Python et Flask

Ce dépôt contient tout ce dont vous avez besoin pour déployer un blog simple utilisant Python, Flask et Markdown sur un VPS.

## Fichiers inclus

1. `blog_post.md` - Le contenu de votre blog en format Markdown
2. `app.py` - L'application Flask principale
3. `requirements.txt` - Les dépendances Python nécessaires
4. `deploy_blog.py` - Script d'automatisation du déploiement
5. Ce fichier `README.md`

## Guide de déploiement rapide

### Option 1 : Déploiement manuel (recommandé pour comprendre le processus)

1. **Préparer votre serveur**
   ```bash
   sudo apt update && sudo apt upgrade -y
   sudo apt install -y python3 python3-pip python3-venv nginx git
   ```

2. **Cloner ou copier les fichiers sur votre serveur**
   ```bash
   # Si vous utilisez git
   git clone [votre-repo] mon_blog
   cd mon_blog
   # Ou simplement copier les fichiers
   ```

3. **Créer l'environnement virtuel et installer les dépendances**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

4. **Tester localement**
   ```bash
   python app.py
   # Ouvrez votre navigateur sur http://localhost:5000
   ```

5. **Configurer pour la production**
   
   a) Créer le service systemd (`/etc/systemd/system/mon_blog.service`) :
   ```
   [Unit]
   Description=Gunicorn instance to serve mon_blog
   After=network.target

   [Service]
   User=votre_utilisateur
   Group=www-data
   WorkingDirectory=/home/votre_utilisateur/mon_blog
   Environment="PATH=/home/votre_utilisateur/mon_blog/venv/bin"
   ExecStart=/home/votre_utilisateur/mon_blog/venv/bin/gunicorn --workers 3 --bind unix:/home/votre_utilisateur/mon_blog/mon_blog.sock -m 007 app:app

   [Install]
   WantedBy=multi-user.target
   ```

   b) Créer la configuration Nginx (`/etc/nginx/sites-available/votre_domain.com`) :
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

   c) Activer et démarrer les services :
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl start mon_blog
   sudo systemctl enable mon_blog
   sudo ln -s /etc/nginx/sites-available/votre_domain.com /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

### Option 2 : Utiliser le script de déploiement automatisé

```bash
# Rendre le script exécutable
chmod +x deploy_blog.py

# Exécuter avec les privilèges root (pour une configuration complète)
sudo python3 deploy_blog.py --domain votre_domain.com --username votre_utilisateur

# Ou exécuter sans privilèges root (configuration partielle)
python3 deploy_blog.py --skip-nginx --skip-systemd
```

## Mettre à jour votre contenu

Pour mettre à jour votre blog, modifiez simplement le fichier `blog_post.md` puis redémarrez l'application :

```bash
# Éditez votre contenu
nano blog_post.md

# Redémarrez le service
sudo systemctl restart mon_blog
```

## Sécuriser avec HTTPS (optionnel mais recommandé)

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d votre_domain.com -d www.votre_domain.com
```

## Support

Ce blog est conçu pour être simple à déployer et à maintenir. Pour toute question ou problème, consultez les logs :

```bash
# Voir les logs de l'application
sudo journalctl -u mon_blog -f

# Voir les logs Nginx
sudo tail -f /var/log/nginx/error.log
sudo tail -f /var/log/nginx/access.log
```

---
Déployé avec ❤️ utilisant Python et Flask
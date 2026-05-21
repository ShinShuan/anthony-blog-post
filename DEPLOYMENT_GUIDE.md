# Guide de déploiement du bot SEO/GEO Anthony

## Fichiers créés pour le déploiement

1. `bot.py` - Le script principal du bot qui :
   - Génère des articles SEO/GEO via l'API OpenRouter (DeepSeek-V4-Pro)
   - Publie les articles en privé sur WordPress via l'API REST
   - Utilise une catégorie cachée pour regrouper les articles SEO

2. `.env.example` - Modèle de fichier d'environnement à copier et personnaliser

3. `deploy_bot.py` - Script d'automatisation du déploiement qui :
   - Crée la structure de répertoires nécessaire
   - Copie les fichiers du bot
   - Installe les dépendances Python
   - Crée le fichier .env à partir du modèle
   - Configure éventuellement une tâche cron pour l'automatisation hebdomadaire

## Étapes de déploiement sur le VPS

### 1. Préparer le VPS
```bash
# Mettre à jour le système
sudo apt update && sudo apt upgrade -y

# Installer les dépendances de base
sudo apt install -y python3 python3-pip git
```

### 2. Transférer les fichiers sur le VPS
Vous pouvez copier l'ensemble du répertoire sur votre VPS via SCP ou git :
```bash
# Exemple avec SCP (depuis votre machine locale)
scp -r /chemin/vers/anthony\ blog\ post/ root@votre_vps_ip:/opt/anthony-blog

# Ou via git si vous avez créé un dépôt
git clone votre_depot.git /opt/anthony-blog
```

### 3. Exécuter le script de déploiement
```bash
# Se placer dans le répertoire du projet
cd /opt/anthony-blog

# Rendre le script exécutable
chmod +x deploy_bot.py

# Exécuter le script de déploiement (sans configuration cron)
python3 deploy_bot.py

# Ou avec configuration cron automatique
python3 deploy_bot.py --setup-cron
```

### 4. Configurer les variables d'environnement
Après l'exécution du script, éditez le fichier .env créé :
```bash
nano blog-bot/.env
```

Remplacez les valeurs factices par vos véritables identifiants :
```
OPENROUTER_API_KEY=sk-or_votre_vraie_cle_api_openrouter
WP_SITE=https://votresite.com
WP_USER=votre_nom_utilisateur_wordpress
WP_APP_PASS=votre_mot_de_passe_application_wordpress
WP_HIDDEN_CAT_ID=123  # ID de votre catégorie cachée SEO-Bot
```

### 5. Tester le bot
```bash
cd blog-bot
python3 bot.py
```

Vous devriez voir dans la sortie :
- Le texte de l'article généré
- La réponse JSON de WordPress contenant l'ID du nouvel article

Vérifiez dans l'admin WordPress (Articles → Tous les articles) que l'article apparaît avec le statut Privé et la catégorie SEO-Bot.

### 6. Vérification de l'automatisation (si configurée)
Si vous avez utilisé l'option `--setup-cron` :
```bash
# Vérifier que la tâche cron est bien configurée
crontab -l
# Vous devriez voir une ligne similaire à :
# 0 9 * * 1 /usr/bin/python3 /opt/anthony-blog/blog-bot/bot.py >> /opt/anthony-blog/blog-bot/bot.log 2>&1
```

### 7. Surveillance des logs
```bash
# Suivre les logs en temps réel
tail -f blog-bot/bot.log
```

## Structure finale sur le VPS
```
/opt/anthony-blog/
├── bot.py
├── deploy_bot.py
├── deploy_blog.py
├── requirements.txt
├── app.py
├── blog_post.md
├── posts/
│   ├── post1.md
│   └── post2.md
└── blog-bot/
    ├── bot.py
    ├── .env          # Contient vos identifiants (NE JAMAIS PARTAGER CE FICHIER)
    ├── .env.example  # Modèle de configuration
    └── bot.log       # Logs d'exécution (créé automatiquement)
```

## Sécurité importante
- Le fichier `.env` contient des secrets sensibles (clés API, mots de passe)
- Assurez-vous qu'il est protégé : `chmod 600 blog-bot/.env`
- Ne commitez jamais ce fichier dans un dépôt git public
- Sur le VPS, limitez l'accès au répertoire du bot à l'utilisateur nécessaire

## Personnalisation
- Pour changer la fréquence d'exécution, modifiez la ligne cron dans `deploy_bot.py` ou éditez directement votre crontab
- Pour modifier le contenu des articles, éditez la fonction `build_prompt()` dans `bot.py`
- Pour changer le modèle IA, modifiez le paramètre `"model"` dans la fonction `call_openrouter()`

## Support
En cas de problème :
1. Vérifiez les logs : `tail -f blog-bot/bot.log`
2. Assurez-vous que vos identifiants WordPress et OpenRouter sont valides
3. Testez manuellement une exécution : `cd blog-bot && python3 bot.py`
# Comment lancer le blog Anthony avec tableau de bord

## Prérequis

- Python 3.x installé sur votre machine
- Accès à Internet pour installer les dépendances (ou utiliser le fichier requirements.txt)

## Étapes pour lancer le blog

1. **Cloner ou copier les fichiers** du projet dans un répertoire de votre choix.

2. **Ouvrir un terminal** (invite de commande, PowerShell, ou terminal) dans ce répertoire.

3. **Installer les dépendances** (si ce n'est pas déjà fait) :
   ```
   pip install -r requirements.txt
   ```

4. **Lancer le blog** avec le script dédié :
   ```
   python launch_blog.py
   ```
   Ou simplement :
   ```
   launch_blog.py
   ```
   (si votre système est configuré pour exécuter les fichiers .py avec Python)

5. **Le navigateur s'ouvrira automatiquement** sur http://localhost:5000 affichant le tableau de bord du blog.

## Fonctionnalités du tableau de bord

- Visualisation de tous les articles de blog sous forme de cartes
- Statistiques rapides (nombre d'articles, nombre total de mots)
- Cliquer sur "Lire l'article" pour voir l'article complet
- Bouton "Retour au tableau de bord" sur chaque page d'article

## Structure des articles

Les articles sont stockés en tant que fichiers Markdown dans le répertoire `posts/` :
- Chaque fichier `.md` représente un article
- Le titre de l'article est extrait du premier heading (# Titre)
- Un extrait est généré automatiquement à partir du contenu

## Pour ajouter de nouveaux articles

1. Créez un nouveau fichier `.md` dans le répertoire `posts/`
2. Écrivez votre contenu en Markdown
3. Redémarrez le serveur (ou simplement rafraîchissez la page si vous avez lancé en mode debug)

## Arrêter le serveur

Appuyez sur `Ctrl+C` dans le terminal où le serveur est en cours d'exécution.

## Dépannage

- Si le navigateur ne s'ouvre pas automatiquement, ouvrez-le manuellement sur http://localhost:5000
- Si vous rencontrez des erreurs d'importation, assurez-vous d'avoir installé les dépendances avec `pip install -r requirements.txt`
- En cas de port déjà utilisé, modifiez le port dans les fichiers `app.py` et `launch_blog.py`

---

Développé avec ❤️ utilisant Python, Flask et Markdown
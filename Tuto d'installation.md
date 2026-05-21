Tutoriel : Bot d’automatisation de blog SEO/GEO pour un carrossier de véhicules de collection

  Objectif – Générer chaque semaine un article optimisé SEO/GEO (en français) via le modèle DeepSeek‑V4‑Pro/Flash
   d’OpenRouter et le publier automatiquement en tant qu’article privé sur le site WordPress hébergé chez
  Hostinger. L’article restera invisible dans le menu public mais sera indexé par les moteurs de recherche,
  améliorant ainsi le référencement local et géolocalisé du carrossier.

  ---
  Table des matières

  1. #prérequis
  2. #openrouter
  3. #wordpress
  4. #installation
  5. #script
  6. #automatisation
  7. #verif
  8. #cout

  ---

  1. Prérequis

  Note : Le bot ne nécessite pas Claude Code ; il communique directement avec l’API OpenRouter (compatible 
  OpenAI).  

  ---

  2. Créer un compte OpenRouter et récupérer la clé API

  1. Rendez‑vous sur https://openrouter.ai et créez un compte gratuit.
  2. Dans le tableau de bord, cliquez sur API Keys → Create new key.
  3. Donnez‑lui un nom (ex. carrossier-bot) et choisissez le modèle DeepSeek‑V4‑Pro (ou DeepSeek‑V4‑Flash si vous
   voulez plus de vitesse).
  4. Copiez la clé qui ressemble à sk-or-…. Vous en aurez besoin dans le fichier .env du bot.

  ---

  3. Configuration de WordPress

  3.1 Activer le REST API

  Le REST API est activé par défaut sur les versions récentes de WordPress. Vous pouvez le tester en visiting
  https://votresite.com/wp-json/wp/v2/posts (une réponse JSON devrait apparaître).

  3.2 Créer un mot de passe d’application

  1. Connectez‑vous à l’administration WordPress (/wp-admin).
  2. Allez dans Utilisateurs → Votre profil.
  3. En bas de la page, trouvez la section Mot de passe d’application.
  4. Cliquez sur Nouveau mot de passe d’application, donnez‑lui un nom (ex. blog-bot) et cliquez sur Générer.
  5. Copiez le mot de passe généré (il ne sera affiché qu’une seule fois).
  6. Notez également votre nom d’utilisateur WordPress (ou l’adresse e‑mail associée).

  3.3 Créer une catégorie cachée pour les articles SEO

  1. Dans le tableau de bord WordPress, allez dans Articles → Catégories.
  2. Cliquez sur Ajouter une catégorie.
    - Nom : SEO-Bot (ou tout autre nom qui vous rappelle son usage).
    - Slug : seo-bot.
    - Description (optionnelle) : Articles générés automatiquement pour le SEO/GEO.

  3. Cliquez sur Ajouter une nouvelle catégorie.
  4. Ouvrez la catégorie que vous venez de créer ; l’URL dans la barre d’adresse contient tag_ID=XX. Notez cet ID
   (ex. 123). Vous l’utiliserez dans le script pour assigner l’article à cette catégorie.

  Pourquoi une catégorie cachée ? En définissant le statut de l’article sur private, il n’apparaît nulle part sur
   le site public, mais il reste accessible aux moteurs de recherche via le sitemap WordPress (qui inclut les
  articles privés tant qu’ils ne sont pas exclus explicitement). Ainsi, vous bénéficiez du jus de référencement
  sans encombrer la navigation visiteurs.

  ---

  4. Installation du bot sur le VPS Hostinger

  Connectez‑vous en SSH à votre VPS (remplacez vps_ip par l’adresse fournie par Hostinger) :

  ssh root@vps_ip

  4.1 Mettre à jour le système

  apt update && apt upgrade -y

  4.2 Installer les dépendances Python

  apt install -y python3 python3-pip git
  pip3 install --upgrade pip
  pip3 install requests python-dotenv

  4.3 Créer le répertoire du bot

  mkdir -p /opt/blog-bot
  cd /opt/blog-bot

  4.4 Cloner un petit dépôt d’exemple (facultatif)

  Vous pouvez simplement créer les fichiers à la main (voir la section suivante). Si vous préférez partir d’un
  squelette :

  git init .
  # Puis créez les fichiers .env et bot.py comme indiqué ci-dessous

  4.5 Créer le fichier d’environnement .env

  cat > .env <<EOF
  OPENROUTER_API_KEY=sk-or-votre_clé_ici
  WP_SITE=https://votresite.com          # sans slash final
  WP_USER=votrenom_utilisateur_ou_email
  WP_APP_PASS=votremot_de_passe_application
  WP_HIDDEN_CAT_ID=123                    # l'ID de la catégorie SEO-Bot
  EOF
  Sécurité : ce fichier contient des secrets. Restreignez ses droits :
  chmod 600 .env

  4.6 Créer le script Python bot.py

  Copiez‑collez le contenu de la section #script dans le fichier /opt/blog-bot/bot.py :

  cat > bot.py <<'PYEOF'
  # (Le script complet sera collé juste après cette ligne)
  PYEOF

  Rendez le script exécutable (optionnel, mais pratique) :
  chmod +x bot.py

  4.7 Test rapide d’exécution

  python3 bot.py
  Vous devriez voir dans la sortie :
  - Le texte de l’article généré (ou au moins son titre)
  - La réponse JSON de WordPress contenant l’ID du nouvel article.

  Vérifiez dans l’admin WordPress (Articles → Tous les articles) que l’article apparaît avec le statut Privé et
  la catégorie SEO-Bot.

  ---

  5. Le script Python complet

  Fichier : /opt/blog-bot/bot.pyLe script est entièrement commenté en français pour faciliter la compréhension et
   la modification.

  #!/usr/bin/env python3
  # -*- coding: utf-8 -*-

  """
  Bot d'automatisation de blog SEO/GEO pour un carrossier de véhicules de collection.
  - Génère un article en français via DeepSeek-V4-Pro (OpenRouter).
  - Publie l'article en tant qu'article privé dans WordPress (REST API).
  - Utilise une catégorie cachée pour regrouper tous les articles SEO.
  """

  import os
  import json
  import random
  import datetime
  from pathlib import Path

  import requests
  from dotenv import load_dotenv

  # ----------------------------------------------------------------------
  # Chargement des variables d'environnement depuis le fichier .env
  # ----------------------------------------------------------------------
  env_path = Path(__file__).with_name(".env")
  load_dotenv(dotenv_path=env_path)

  OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
  WP_SITE = os.getenv("WP_SITE").rstrip("/")
  WP_USER = os.getenv("WP_USER")
  WP_APP_PASS = os.getenv("WP_APP_PASS")
  WP_HIDDEN_CAT_ID = int(os.getenv("WP_HIDDEN_CAT_ID"))

  # ----------------------------------------------------------------------
  # Constantes
  # ----------------------------------------------------------------------
  OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
  WP_API_URL = f"{WP_SITE}/wp-json/wp/v2/posts"

  # ----------------------------------------------------------------------
  # Fonctions auxiliaires
  # ----------------------------------------------------------------------
  def build_prompt() -> str:
      """
      Construit le prompt à envoyer à DeepSeek.
      Le prompt demande un article SEO/GEO optimisé, en français,
      autour de la restauration de véhicules de collection.
      """
      today = datetime.date.today()
      month_year = today.strftime("%B %Y")  # ex. "May 2026"
      prompt = f"""
  Vous êtes un expert SEO/GEO spécialisé dans la restauration de véhicules de collection.
  Rédigez un article de blog en français, de 800‑1200 mots, optimisé pour le référencement local et géolocalisé 
  (GEO).
  Sujet : "Les défis uniques de la restauration des automobiles de collection des années 1950‑1970".
  Incluez :
  - Un titre accrocheur (H1) contenant le mot clé principal "restauration voiture de collection".
  - Au moins deux sous‑titres (H2/H3) avec des variantes de mots clés longue traîne.
  - Une méta‑description de 150‑160 caractères.
  - Des données structurées FAQ (JSON‑LD) en fin d'article.
  - Un appel à l'action vers la page de services du carrossier (lien fictif : /services).
  Écrivez en style professionnel mais accessible, destiné à des passionnés et propriétaires de voitures 
  anciennes.
  Date de publication envisagée : {month_year}.
  """
      # Supprimer les éventuelles lignes vides en début/fin
      return "\n".join([line.strip() for line in prompt.strip().splitlines() if line.strip()])


  def call_openrouter(prompt: str) -> str:
      """
      Envoie le prompt à l'API OpenRouter (modèle DeepSeek-V4-Pro) et renvoie le texte généré.
      """
      headers = {
          "Authorization": f"Bearer {OPENROUTER_API_KEY}",
          "Content-Type": "application/json",
      }
      data = {
          "model": "deepseek/deepseek-v4-pro",  # vous pouvez remplacer par deepseek/deepseek-v4-flash
          "messages": [
              {"role": "system", "content": "Vous êtes un assistant utile qui parle français."},
              {"role": "user", "content": prompt},
          ],
          "temperature": 0.7,
          "max_tokens": 1500,  # suffisant pour un article de ~1000 mots
      }
      response = requests.post(OPENROUTER_API_URL, headers=headers, json=data, timeout=60)
      response.raise_for_status()
      result = response.json()
      # La réponse suit le format OpenAI : choices[0].message.content
      return result["choices"][0]["message"]["content"]


  def post_to_wordpress(title: str, content_html: str) -> dict:
      """
      Publie l'article sur WordPress via le REST API.
      L'article est créé avec le statut 'private' et assigné à la catégorie cachée.
      Retourne la réponse JSON de WordPress.
      """
      payload = {
          "title": title,
          "content": content_html,
          "status": "private",
          "categories": [WP_HIDDEN_CAT_ID],
          "comment_status": "closed",
          "ping_status": "closed",
      }
      # Authentification Basic avec nom d'utilisateur + mot de passe d'application
      auth = (WP_USER, WP_APP_PASS)
      headers = {"Content-Type": "application/json"}
      response = requests.post(WP_API_URL, auth=auth, headers=headers, data=json.dumps(payload))
      response.raise_for_status()
      return response.json()


  def markdown_to_html(markdown_text: str) -> str:
      """
      Conversion très basique du Markdown en HTML.
      Pour un rendu plus complet, vous pouvez installer 'markdown' ou 'pypandoc'.
      Ici, nous ne faisons que remplacer les sauts de ligne par <br> et entourer les titres.
      """
      # Échapper les caractères HTML basiques
      import html
      escaped = html.escape(markdown_text)

      # Convertir les lignes commençant par # en titres HTML
      lines = escaped.split("\n")
      html_lines = []
      for line in lines:
          if line.startswith("### "):
              html_lines.append(f"<h3>{line[4:]}</h3>")
          elif line.startswith("## "):
              html_lines.append(f"<h2>{line[3:]}</h2>")
          elif line.startswith("# "):
              html_lines.append(f"<h1>{line[2:]}</h1>")
          else:
              html_lines.append(line)
      return "<br>".join(html_lines)


  def main():
      print("[INFO] Génération du prompt...")
      prompt = build_prompt()

      print("[INFO] Appel à OpenRouter (DeepSeek-V4-Pro)...")
      article_md = call_openrouter(prompt)
      print(f"[DEBUG] Longueur de l'article Markdown : {len(article_md)} caractères")

      print("[INFO] Conversion Markdown → HTML...")
      article_html = markdown_to_html(article_md)

      # On extrait le premier titre H1 comme titre de l'article WordPress
      # (si aucun H1 trouvé, on utilise un titre générique)
      import re
      h1_match = re.search(r"<h1>(.*?)</h1>", article_html, flags=re.IGNORECASE)
      if h1_match:
          wp_title = h1_match.group(1).strip()
      else:
          wp_title = f"Restauration de véhicules de collection – {datetime.date.today().strftime('%B %Y')}"

      print(f"[INFO] Titre choisi pour WordPress : {wp_title}")

      print("[INFO] Publication sur WordPress...")
      wp_response = post_to_wordpress(wp_title, article_html)
      print(f"[SUCCÈS] Article publié ! ID WordPress : {wp_response.get('id')}")
      print(f"[INFO] Lien de l'article (admin) : {wp_response.get('link')}")

  if __name__ == "__main__":
      try:
          main()
      except Exception as e:
          print(f"[ERREUR] {e}")
          raise

  Explications rapides du script  
  - Chargement des variables : le fichier .env contient toutes les clés secrètes.  
  - build_prompt() : crée une consigne détaillée en français pour obtenir un article optimisé SEO/GEO.  
  - call_openrouter() : envoie la requête à l’API OpenRouter (format identique à OpenAI) et récupère le texte 
  généré.  
  - markdown_to_html() : conversion très légère du Markdown en HTML (vous pouvez remplacer par 
  markdown.markdown() si vous préférez).  
  - post_to_wordpress() : utilise l’authentification Basic (nom d’utilisateur + mot de passe d’application) pour 
  créer un article avec statut private et la catégorie cachée.  
  - main() : orchestre tout le processus et affiche les logs utiles.

  ---

  6. Automatisation (cron ou systemd‑timer)

  Vous pouvez choisir l’une des deux méthodes suivantes pour exécuter le bot chaque semaine (par exemple, chaque
  lundi à 09h00).

  6.1 Méthode Cron (la plus simple)

  # Éditez la crontab de l'utilisateur root (ou de l'utilisateur qui exécute le bot)
  crontab -e

  Ajoutez la ligne suivante :

  0 9 * * 1 /usr/bin/python3 /opt/blog-bot/bot.py >> /opt/blog-bot/bot.log 2>&1

  Explication :
  - 0 9 * * 1 → à 09:00 chaque lundi (1 = lundi).
  - La sortie standard et les erreurs sont redirigées vers /opt/blog-bot/bot.log pour le suivi.

  6.2 Méthode systemd‑timer (plus robuste)

  Créez le service :

  sudo tee /etc/systemd/system/blog-bot.service > /dev/null <<'EOF'
  [Unit]
  Description=Bot de génération d'articles SEO/GEO pour WordPress
  After=network-online.target
  Wants=network-online.target

  [Service]
  Type=oneshot
  WorkingDirectory=/opt/blog-bot
  ExecStart=/usr/bin/python3 /opt/blog-bot/bot.py
  EnvironmentFile=/opt/blog-bot/.env
  StandardOutput=append:/opt/blog-bot/bot.log
  StandardError=inherit
  EOF

  Créez le timer :

  sudo tee /etc/systemd/system/blog-bot.timer > /dev/null <<'EOF'
  [Unit]
  Description=Exécuter blog-bot.service chaque lundi à 09:00

  [Timer]
  OnCalendar=Mon *-*-* 09:00:00
  Persistent=true

  [Install]
  WantedBy=timers.target
  EOF

  Activez et démarrez le timer :

  sudo systemctl daemon-reload
  sudo systemctl enable --now blog-bot.timer

  Vérifiez que le timer est actif :

  systemctl list-timers --all | grep blog-bot

  Les logs seront disponibles dans /opt/blog-bot/bot.log (ou via journalctl -u blog-bot.service).

  ---

  7. Vérification et dépannage

  ---

  8. Coût estimé

  Le coût de l’IA est négligeable (< 1 cent par article). La dépense principale reste le VPS, qui peut être
  partagé avec d’autres services si besoin.

  ---
  🎉 Vous êtes prêt !

  1. Suivez les étapes d’#installation pour déployer le bot sur votre VPS Hostinger.
  2. Testez une exécution manuelle avec python3 bot.py et vérifiez la création d’un article privé dans WordPress.

  3. Mettez en place l’automatisation (cron ou systemd‑timer) selon votre préférence.
  4. Laissez le bot tourner ; chaque semaine, un nouvel article SEO/GEO enrichira la présence en ligne de votre
  carrossier sans effort manuel.

  Bon référencement et bonne restauration !
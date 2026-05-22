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
        "model": "z-ai/glm-4.5-air:free",
        "messages": [
            {"role": "system", "content": "Vous êtes un assistant utile qui parle français."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
        "max_tokens": 4096,  # suffisant pour un article de ~1000 mots
    }
    response = requests.post(OPENROUTER_API_URL, headers=headers, json=data, timeout=120)
    response.raise_for_status()
    result = response.json()
    # Certains modèles (comme GLM) mettent le contenu dans "reasoning" plutôt que "content"
    msg = result["choices"][0]["message"]
    return msg.get("content") or msg.get("reasoning") or ""


def post_to_wordpress(title: str, content_html: str) -> dict:
    """
    Publie l'article sur WordPress via le REST API.
    L'article est créé avec le statut 'private' et assigné à la catégorie cachée.
    Retourne la réponse JSON de WordPress.
    """
    payload = {
        "title": title,
        "content": content_html,
        "status": "publish",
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

    print("[INFO] Conversion Markdown en HTML...")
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
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Bot SEO/GEO pour le blog Flask d'Anthony (carrossier véhicules de collection).
- Génère un article en français via OpenRouter (model: z-ai/glm-4.5-air:free).
- Sauvegarde l'article en Markdown dans le dossier posts/
  pour qu'il soit servi par le blog Flask.
"""

import os
import re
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
POSTS_DIR = os.getenv("POSTS_DIR", "posts")

# ----------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"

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


def save_article_to_posts(title: str, markdown_content: str) -> str:
    """
    Sauvegarde l'article en Markdown dans le dossier posts/.
    Le nom de fichier est généré à partir de la date et du titre.
    Retourne le chemin du fichier créé.
    """
    # Créer le dossier posts/ s'il n'existe pas
    posts_dir = Path(POSTS_DIR)
    posts_dir.mkdir(parents=True, exist_ok=True)

    # Slugifier le titre pour le nom de fichier : lowercase, espaces -> tirets, enlever accents
    slug = title.lower()
    slug = slug.replace("'", "").replace("-", "-")
    slug = re.sub(r'[^a-z0-9\- ]', '', slug)
    slug = slug.replace(' ', '-')
    slug = re.sub(r'-+', '-', slug).strip('-')
    # Limiter la longueur du slug
    slug = slug[:80]

    today = datetime.date.today()
    filename = f"{today.strftime('%Y-%m-%d')}-{slug}.md"
    filepath = posts_dir / filename

    # Ajouter la date en en-tête si pas déjà présente
    content = markdown_content
    date_header = f"Date : {today.strftime('%d %B %Y')}"
    if date_header not in content:
        content = content + f"\n\n---\n*{date_header}*\n"

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"[SUCCÈS] Article sauvegardé : {filepath}")
    return str(filepath)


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

    print("[INFO] Appel à OpenRouter...")
    article_md = call_openrouter(prompt)
    print(f"[DEBUG] Longueur de l'article : {len(article_md)} caractères")

    # Extraire le titre depuis le premier H1 (# Titre) dans le Markdown
    h1_match = re.search(r'^#\s+(.+)$', article_md, re.MULTILINE)
    if h1_match:
        title = h1_match.group(1).strip()
    else:
        title = f"Restauration de véhicules de collection – {datetime.date.today().strftime('%B %Y')}"

    print(f"[INFO] Titre : {title}")

    print(f"[INFO] Sauvegarde dans {POSTS_DIR}/...")
    filepath = save_article_to_posts(title, article_md)

    # Lien direct vers l'article sur le blog Flask
    filename = Path(filepath).name
    print(f"[INFO] Article disponible sur : http://localhost:5000/post/{filename}")
    print(f"[INFO] (ou via le sous-domaine configuré avec le même chemin)")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[ERREUR] {e}")
        raise
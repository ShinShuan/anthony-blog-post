from flask import Flask, render_template_string, request
import markdown
import os
import re
import datetime

app = Flask(__name__)

POSTS_DIR = 'posts'
SITE_URL = os.getenv('SITE_URL', 'http://localhost:5000').rstrip('/')

def get_posts():
    """Return a list of posts with metadata"""
    posts = []
    if not os.path.exists(POSTS_DIR):
        return posts
    
    for filename in os.listdir(POSTS_DIR):
        if filename.endswith('.md'):
            filepath = os.path.join(POSTS_DIR, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Extract title (first heading)
                title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
                title = title_match.group(1) if title_match else filename[:-3]
                
                # Create excerpt (first 300 chars of content without markdown)
                plain_text = re.sub(r'[#*_`\[\]()>]', '', content)
                plain_text = re.sub(r'\n+', ' ', plain_text)
                excerpt = plain_text[:300] + ('...' if len(plain_text) > 300 else '')
                
                posts.append({
                    'filename': filename,
                    'title': title,
                    'excerpt': excerpt,
                    'content': content
                })
            except Exception as e:
                print(f"Error reading {filename}: {e}")
    
    posts.sort(key=lambda x: x['filename'], reverse=True)
    return posts

def markdown_to_html(markdown_text):
    """Convert markdown to HTML"""
    return markdown.markdown(markdown_text)

def extract_date_from_filename(filename):
    """Extract date from filename like 2026-05-22-slug.md"""
    match = re.match(r'^(\d{4})-(\d{2})-(\d{2})', filename)
    if match:
        return f"{match.group(3)}/{match.group(2)}/{match.group(1)}"
    return None

@app.route('/')
def index():
    """Dashboard showing all blog posts"""
    posts = get_posts()
    
    dashboard_template = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Blog Anthony - Restauration de véhicules de collection</title>
        <meta charset="utf-8">
        <meta name="description" content="Blog sur la restauration de véhicules de collection : conseils, techniques et tendances pour voitures anciennes des années 1950 à 1970.">
        <meta name="robots" content="index, follow">
        <link rel="canonical" href="{{ site_url }}/">
        <meta property="og:title" content="Blog Anthony - Restauration de véhicules de collection">
        <meta property="og:description" content="Blog sur la restauration de véhicules de collection : conseils, techniques et tendances.">
        <meta property="og:type" content="website">
        <meta property="og:url" content="{{ site_url }}/">
        <style>
            body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; }
            header { text-align: center; margin-bottom: 30px; }
            h1 { color: #2c3e50; }
            .posts-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 20px; }
            .post-card { background: white; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden; transition: transform 0.2s; }
            .post-card:hover { transform: translateY(-5px); }
            .post-header { background: #3498db; color: white; padding: 20px; }
            .post-header h2 { margin: 0 0 10px 0; font-size: 1.5em; }
            .post-excerpt { color: #666; font-size: 0.9em; margin: 0 20px 20px 20px; }
            .post-footer { padding: 0 20px 20px 20px; text-align: right; }
            .btn { display: inline-block; background: #3498db; color: white; padding: 10px 20px; text-decoration: none; border-radius: 4px; transition: background 0.2s; }
            .btn:hover { background: #2980b9; }
            .stats { background: white; padding: 20px; border-radius: 8px; margin-bottom: 30px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .stat-item { display: inline-block; margin-right: 30px; text-align: center; }
            .stat-number { font-size: 2em; font-weight: bold; color: #3498db; display: block; }
            .stat-label { color: #7f8c8d; font-size: 0.9em; }
            footer { text-align: center; margin-top: 40px; color: #7f8c8d; font-size: 0.9em; }
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>Blog Anthony - Restauration de véhicules de collection</h1>
                <p>Conseils, techniques et tendances pour voitures anciennes des années 1950 à 1970</p>
            </header>
            
            <div class="stats">
                <div class="stat-item">
                    <span class="stat-number">{{ posts|length }}</span>
                    <span class="stat-label">Articles</span>
                </div>
                <div class="stat-item">
                    <span class="stat-number">{{ total_words }}</span>
                    <span class="stat-label">Mots totaux</span>
                </div>
            </div>
            
            <div class="posts-grid">
                {% for post in posts %}
                <div class="post-card">
                    <div class="post-header">
                        <h2>{{ post.title }}</h2>
                    </div>
                    <div class="post-excerpt">
                        {{ post.excerpt }}
                    </div>
                    <div class="post-footer">
                        <a href="{{ url_for('view_post', filename=post.filename) }}" class="btn">Lire l'article</a>
                    </div>
                </div>
                {% endfor %}
            </div>
            
            <footer>
                <p>&copy; 2026 Anthony Blog. Tous droits réservés.</p>
            </footer>
        </div>
    </body>
    </html>
    '''
    
    total_words = sum(len(post['content'].split()) for post in posts)
    
    return render_template_string(dashboard_template, posts=posts, total_words=total_words, site_url=SITE_URL)

@app.route('/post/<filename>')
def view_post(filename):
    """View a single blog post"""
    if not filename.endswith('.md') or '..' in filename or '/' in filename:
        return "Fichier non trouvé", 404
    
    filepath = os.path.join(POSTS_DIR, filename)
    if not os.path.exists(filepath):
        return "Article non trouvé", 404
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        html_content = markdown_to_html(content)
        
        title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        title = title_match.group(1) if title_match else filename[:-3]
        
        # Build post excerpt for meta description
        plain_text = re.sub(r'[#*_`\[\]()>]', '', content)
        plain_text = re.sub(r'\n+', ' ', plain_text).strip()
        meta_desc = plain_text[:300] + ('...' if len(plain_text) > 300 else '')
        
        post_url = f"{SITE_URL}/post/{filename}"
        date_str = extract_date_from_filename(filename)
        
        post_template = '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>{{ title }} - Blog Anthony Restauration</title>
            <meta charset="utf-8">
            <meta name="description" content="{{ meta_desc }}">
            <meta name="robots" content="index, follow">
            <link rel="canonical" href="{{ post_url }}">
            <meta property="og:title" content="{{ title }}">
            <meta property="og:description" content="{{ meta_desc }}">
            <meta property="og:type" content="article">
            <meta property="og:url" content="{{ post_url }}">
            <meta property="og:site_name" content="Blog Anthony">
            {% if date_str %}
            <meta property="article:published_time" content="{{ date_iso }}">
            {% endif %}
            <script type="application/ld+json">
            {
                "@context": "https://schema.org",
                "@type": "BlogPosting",
                "headline": "{{ title }}",
                "description": "{{ meta_desc }}",
                "url": "{{ post_url }}"
                {% if date_iso %}
                ,"datePublished": "{{ date_iso }}"
                {% endif %}
            }
            </script>
            <style>
                body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }
                .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; box-shadow: 0 0 20px rgba(0,0,0,0.1); margin-top: 20px; }
                header { border-bottom: 2px solid #eee; padding-bottom: 20px; margin-bottom: 30px; }
                h1 { color: #2c3e50; margin-top: 0; }
                .content { line-height: 1.6; color: #333; }
                .content h2 { color: #3498db; border-bottom: 1px solid #eee; padding-bottom: 10px; }
                .content h3 { color: #2c3e50; }
                .content ul, .content ol { padding-left: 20px; }
                .content li { margin-bottom: 10px; }
                .content p { margin-bottom: 16px; }
                .btn-back { display: inline-block; background: #95a5a6; color: white; padding: 10px 20px; text-decoration: none; border-radius: 4px; margin-bottom: 30px; }
                .btn-back:hover { background: #7f8c8d; }
                footer { text-align: center; margin-top: 40px; color: #7f8c8d; font-size: 0.9em; border-top: 1px solid #eee; padding-top: 20px; }
            </style>
        </head>
        <body>
            <a href="{{ url_for('index') }}" class="btn-back">&larr; Retour au blog</a>
            <div class="container">
                <header>
                    <h1>{{ title }}</h1>
                    {% if date_str %}
                    <p><small>Publié le {{ date_str }}</small></p>
                    {% endif %}
                </header>
                <div class="content">
                    {{ content | safe }}
                </div>
                <footer>
                    <p>&copy; 2026 Anthony Blog. Tous droits réservés.</p>
                </footer>
            </div>
        </body>
        </html>
        '''
        
        # Format ISO date for SEO metadata
        date_iso = ""
        dm = re.match(r'^(\d{4})-(\d{2})-(\d{2})', filename)
        if dm:
            date_iso = f"{dm.group(1)}-{dm.group(2)}-{dm.group(3)}"
        
        return render_template_string(post_template, title=title, content=html_content,
                                       meta_desc=meta_desc, post_url=post_url,
                                       date_str=date_str, date_iso=date_iso)
    
    except Exception as e:
        return f"Erreur lors de la lecture de l'article: {str(e)}", 500

@app.route('/sitemap.xml')
def sitemap():
    """Generate XML sitemap for search engines"""
    posts = get_posts()
    pages = []
    
    # Main page
    pages.append({
        'loc': f"{SITE_URL}/",
        'lastmod': datetime.date.today().isoformat(),
        'changefreq': 'weekly',
        'priority': '1.0'
    })
    
    # Each post
    for post in posts:
        dm = re.match(r'^(\d{4})-(\d{2})-(\d{2})', post['filename'])
        lastmod = dm.group(0) if dm else datetime.date.today().isoformat()
        pages.append({
            'loc': f"{SITE_URL}/post/{post['filename']}",
            'lastmod': lastmod,
            'changefreq': 'monthly',
            'priority': '0.8'
        })
    
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for p in pages:
        xml += f'  <url>\n    <loc>{p["loc"]}</loc>\n    <lastmod>{p["lastmod"]}</lastmod>\n    <changefreq>{p["changefreq"]}</changefreq>\n    <priority>{p["priority"]}</priority>\n  </url>\n'
    xml += '</urlset>'
    
    from flask import Response
    return Response(xml, mimetype='application/xml')

@app.route('/robots.txt')
def robots():
    """Robots.txt for search engines"""
    txt = f"""User-agent: *
Allow: /
Sitemap: {SITE_URL}/sitemap.xml
"""
    from flask import Response
    return Response(txt, mimetype='text/plain')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
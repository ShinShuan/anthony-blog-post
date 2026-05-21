from flask import Flask, render_template_string, redirect, url_for
import markdown
import os
import re

app = Flask(__name__)

POSTS_DIR = 'posts'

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
                
                # Create excerpt (first 200 chars of content without markdown)
                plain_text = re.sub(r'[#*_`]', '', content)  # Remove markdown symbols
                plain_text = re.sub(r'\n+', ' ', plain_text)  # Replace newlines with spaces
                excerpt = plain_text[:200] + ('...' if len(plain_text) > 200 else '')
                
                posts.append({
                    'filename': filename,
                    'title': title,
                    'excerpt': excerpt,
                    'content': content
                })
            except Exception as e:
                print(f"Error reading {filename}: {e}")
    
    # Sort by filename (you can modify to sort by date if you add dates)
    posts.sort(key=lambda x: x['filename'])
    return posts

def markdown_to_html(markdown_text):
    """Convert markdown to HTML"""
    return markdown.markdown(markdown_text)

@app.route('/')
def index():
    """Dashboard showing all blog posts"""
    posts = get_posts()
    
    # Dashboard template
    dashboard_template = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Tableau de bord du blog Anthony</title>
        <meta charset="utf-8">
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
                <h1>Tableau de bord du blog Anthony</h1>
                <p>Visualisez et gérez vos articles de blog</p>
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
    
    # Calculate total words across all posts
    total_words = sum(len(post['content'].split()) for post in posts)
    
    return render_template_string(dashboard_template, posts=posts, total_words=total_words)

@app.route('/post/<filename>')
def view_post(filename):
    """View a single blog post"""
    # Security: ensure filename ends with .md and doesn't contain path traversal
    if not filename.endswith('.md') or '..' in filename or '/' in filename:
        return "Fichier non trouvé", 404
    
    filepath = os.path.join(POSTS_DIR, filename)
    if not os.path.exists(filepath):
        return "Article non trouvé", 404
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        html_content = markdown_to_html(content)
        
        # Extract title for display
        title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        title = title_match.group(1) if title_match else filename[:-3]
        
        post_template = '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>{{ title }} - Blog Anthony</title>
            <meta charset="utf-8">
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
            <a href="{{ url_for('index') }}" class="btn-back">← Retour au tableau de bord</a>
            <div class="container">
                <header>
                    <h1>{{ title }}</h1>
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
        
        return render_template_string(post_template, title=title, content=html_content)
    
    except Exception as e:
        return f"Erreur lors de la lecture de l'article: {str(e)}", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
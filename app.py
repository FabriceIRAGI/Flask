from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
import os
import sqlite3
from datetime import datetime

# Initialisation de l'application Flask
app = Flask(__name__)

# Dossier où les fichiers seront stockés
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Types de fichiers autorisés
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'mp4'}

def allowed_file(filename):
    """
    Vérifie si le fichier a une extension autorisée.
    """
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def init_db():
    """
    Initialise la base de données SQLite avec une table 'media'.
    """
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS media (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            title TEXT,
            description TEXT,
            category TEXT,
            upload_date TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Initialisation de la base au démarrage
init_db()

#Sans barre de recherche
"""
@app.route('/')
def index():
    
    #Page d'accueil : affiche tous les fichiers téléversés.

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM media ORDER BY upload_date DESC')
    files = cursor.fetchall()
    conn.close()
    return render_template('index.html', files=files)
"""
#Avec barre de recherche
@app.route('/')
def index():
    """
    Page d'accueil : affiche les fichiers, avec option de filtrage par date.
    """
    search_date = request.args.get('search_date')  # Récupère la date depuis le formulaire GET

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    if search_date:
        # Filtrage des fichiers dont la date commence par la date recherchée
        cursor.execute('''
            SELECT * FROM media WHERE upload_date LIKE ?
            ORDER BY upload_date DESC
        ''', (f'{search_date}%',))
    else:
        # Affiche tous les fichiers si aucune date n'est fournie
        cursor.execute('SELECT * FROM media ORDER BY upload_date DESC')

    files = cursor.fetchall()
    conn.close()

    return render_template('index.html', files=files)


@app.route('/upload', methods=['POST'])
def upload_file():
    """
    Route de téléversement : traite le formulaire et enregistre le fichier + métadonnées.
    """
    file = request.files['file']
    title = request.form['title']
    description = request.form['description']
    category = request.form['category']
    upload_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Enregistrement dans la base de données
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO media (filename, title, description, category, upload_date)
            VALUES (?, ?, ?, ?, ?)
        ''', (filename, title, description, category, upload_date))
        conn.commit()
        conn.close()

        return redirect(url_for('index'))
    else:
        return 'Fichier non autorisé', 400
       
#Voir ce qui se trouve dans la base de données
@app.route('/debug')
def debug():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM media')
    rows = cursor.fetchall()
    conn.close()
    return {'data': rows}

if __name__ == '__main__':
    # Lancement de l'application en mode debug
    app.run(debug=True)

import sqlite3

def create_db():
    conn = sqlite3.connect("parfums.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventaire (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT,
            marque TEXT,
            type TEXT,
            prix INTEGER,
            famille TEXT,
            genre TEXT,
            quantite INTEGER,
            date_ajout DATE
        )
    ''')
    conn.commit()
    conn.close()

def ajouter_parfum(nom, marque, type_p, prix, famille, genre, quantite, date):
    conn = sqlite3.connect("parfums.db")
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO inventaire (nom, marque, type, prix, famille, genre, quantite, date_ajout)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (nom, marque, type_p, prix, famille, genre, quantite, date))
    conn.commit()
    conn.close()

def recuperer_donnees():
    conn = sqlite3.connect("parfums.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM inventaire ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows
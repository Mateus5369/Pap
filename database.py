import sqlite3


def ligar():
    conn = sqlite3.connect("inventariotech.db")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def criar_tabelas():
    conn = ligar()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS categorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE
        )
    """)
    cursor.execute(""" 
        CREATE TABLE IF NOT EXISTS utilizadores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            nome_competo TEXT
   )                      
     """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS equipamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            marca TEXT,
            modelo TEXT,
            categoria_id INTEGER,
            data_compra TEXT,
            garantia TEXT,
            FOREIGN KEY (categoria_id) REFERENCES categorias(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS manutencoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipamento_id INTEGER NOT NULL,
            data_manutencao TEXT NOT NULL,
            tipo TEXT NOT NULL,
            descricao TEXT,
            custo REAL DEFAULT 0.0,
            FOREIGN KEY (equipamento_id) REFERENCES equipamentos(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()
    

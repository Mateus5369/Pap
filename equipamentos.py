from database import ligar


def adicionar_categoria(nome):
    conn = ligar()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO categorias (nome) VALUES (?)",
        (nome,)
    )
    conn.commit()
    conn.close()


def listar_categorias():
    conn = ligar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome FROM categorias")
    resultado = cursor.fetchall()
    conn.close()
    return resultado


def adicionar_equipamento(nome, marca, modelo, categoria_id, data_compra, garantia):
    conn = ligar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO equipamentos
        (nome, marca, modelo, categoria_id, data_compra, garantia)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (nome, marca, modelo, categoria_id, data_compra, garantia))
    conn.commit()
    conn.close()


def atualizar_equipamento(equip_id, nome, marca, modelo, categoria_id, data_compra, garantia):
    conn = ligar()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE equipamentos
        SET nome = ?, marca = ?, modelo = ?, categoria_id = ?, data_compra = ?, garantia = ?
        WHERE id = ?
    """, (nome, marca, modelo, categoria_id, data_compra, garantia, equip_id))
    conn.commit()
    conn.close()


def remover_equipamento(equip_id):
    conn = ligar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM equipamentos WHERE id = ?", (equip_id,))
    conn.commit()
    conn.close()


def listar_equipamentos(termo_pesquisa=""):
    conn = ligar()
    cursor = conn.cursor()

    if termo_pesquisa:
        like = f"%{termo_pesquisa}%"
        cursor.execute("""
            SELECT equipamentos.id, equipamentos.nome,
                   equipamentos.marca, equipamentos.modelo,
                   categorias.nome, equipamentos.data_compra,
                   equipamentos.garantia
            FROM equipamentos
            LEFT JOIN categorias ON equipamentos.categoria_id = categorias.id
            WHERE equipamentos.nome LIKE ? 
               OR equipamentos.marca LIKE ? 
               OR equipamentos.modelo LIKE ?
               OR categorias.nome LIKE ?
            ORDER BY equipamentos.id DESC
        """, (like, like, like, like))
    else:
        cursor.execute("""
            SELECT equipamentos.id, equipamentos.nome,
                   equipamentos.marca, equipamentos.modelo,
                   categorias.nome, equipamentos.data_compra,
                   equipamentos.garantia
            FROM equipamentos
            LEFT JOIN categorias ON equipamentos.categoria_id = categorias.id
            ORDER BY equipamentos.id DESC
        """)

    resultado = cursor.fetchall()
    conn.close()
    return resultado


def remover_categoria(categoria_id):
    conn = ligar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM categorias WHERE id = ?", (categoria_id))
    conn.commit()
    conn.close()

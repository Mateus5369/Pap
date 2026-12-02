from database import ligar


def adicionar_manutencao(equipamento_id, data_manutencao, tipo, descricao, custo):
    conn = ligar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO manutencoes (equipamento_id, data_manutencao, tipo, descricao, custo)
        VALUES (?, ?, ?, ?, ?)
    """, (equipamento_id, data_manutencao, tipo, descricao, custo))
    conn.commit()
    conn.close()


def listar_manutencoes_por_equipamento(equipamento_id):
    conn = ligar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, data_manutencao, tipo, descricao, custo
        FROM manutencoes
        WHERE equipamento_id = ?
        ORDER BY data_manutencao DESC
    """, (equipamento_id,))
    resultado = cursor.fetchall()
    conn.close()
    return resultado


def remover_manutencao(manutencao_id):
    conn = ligar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM manutencoes WHERE id = ?", (manutencao_id,))
    conn.commit()
    conn.close()

def atualizar_manutencao(manutencao_id, data_manutencao, tipo, descricao, custo):
    conn = ligar() 
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE manutencoes
        SET data_manutencao = ?, tipo = ?, custo = ?
""", (data_manutencao, tipo, descricao, custo, manutencao_id))
    conn.commit()
    conn.close()
    

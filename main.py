import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

import database
import equipamentos

# Inicializar base de dados
database.criar_tabelas()

# Criar categorias iniciais se não existirem (incluindo Telemóvel do anteprojeto)
if len(equipamentos.listar_categorias()) == 0:
    for cat in ["Computador", "Telemóvel", "Monitor", "Periférico", "Impressora"]:
        equipamentos.adicionar_categoria(cat)

categorias = equipamentos.listar_categorias()
nomes_categorias = [c[1] for c in categorias]

# Inserir dados de exemplo na 1ª execução para a apresentação não estar vazia
if len(equipamentos.listar_equipamentos()) == 0:
    equipamentos.adicionar_equipamento("Portátil Principal", "ASUS", "ROG Strix G15", 1, "2024-09-10", "2027-09-10")
    equipamentos.adicionar_equipamento("Smartphone Pessoal", "Samsung", "Galaxy S23", 2, "2023-05-15", "2025-05-15")
    equipamentos.adicionar_equipamento("Monitor Secundário", "LG", "UltraGear 24''", 3, "2025-01-20", "2028-01-20")

# Variável de controlo para saber se estamos a editar um registo
equipamento_selecionado_id = None

# Configuração da Janela Principal
janela = tk.Tk()
janela.title("InventárioTech - Gestão de Equipamentos")
janela.geometry("1080x700")
janela.configure(bg="#f1f4f9")

# Estilizar a Tabela (Treeview)
estilo = ttk.Style()
estilo.theme_use("clam")
estilo.configure("Treeview", font=("Arial", 10), rowheight=28)
estilo.configure("Treeview.Heading", font=("Arial", 10, "bold"), background="#e2e8f0", foreground="#172b4d")

# Cabeçalho
frame_topo = tk.Frame(janela, bg="#f1f4f9")
frame_topo.pack(fill="x", padx=25, pady=(15, 5))

tk.Label(
    frame_topo,
    text="InventárioTech",
    font=("Arial", 22, "bold"),
    bg="#f1f4f9",
    fg="#172b4d"
).pack(anchor="w")

tk.Label(
    frame_topo,
    text="Sistema de Gestão de Equipamentos Tecnológicos",
    font=("Arial", 10),
    bg="#f1f4f9",
    fg="#64748b"
).pack(anchor="w")

# Área do Formulário
formulario = tk.LabelFrame(
    janela,
    text=" Dados do Equipamento ",
    font=("Arial", 11, "bold"),
    bg="white",
    fg="#172b4d",
    padx=15,
    pady=12
)
formulario.pack(fill="x", padx=25, pady=10)

# Linha 0
tk.Label(formulario, text="Nome (*):", bg="white", font=("Arial", 10)).grid(row=0, column=0, sticky="w", padx=5, pady=6)
entrada_nome = tk.Entry(formulario, width=28, font=("Arial", 10))
entrada_nome.grid(row=0, column=1, padx=5, pady=6)

tk.Label(formulario, text="Marca:", bg="white", font=("Arial", 10)).grid(row=0, column=2, sticky="w", padx=15, pady=6)
entrada_marca = tk.Entry(formulario, width=28, font=("Arial", 10))
entrada_marca.grid(row=0, column=3, padx=5, pady=6)

tk.Label(formulario, text="Modelo:", bg="white", font=("Arial", 10)).grid(row=0, column=4, sticky="w", padx=15, pady=6)
entrada_modelo = tk.Entry(formulario, width=28, font=("Arial", 10))
entrada_modelo.grid(row=0, column=5, padx=5, pady=6)

# Linha 1
tk.Label(formulario, text="Categoria (*):", bg="white", font=("Arial", 10)).grid(row=1, column=0, sticky="w", padx=5, pady=6)
caixa_categoria = ttk.Combobox(formulario, values=nomes_categorias, state="readonly", width=25, font=("Arial", 10))
caixa_categoria.grid(row=1, column=1, padx=5, pady=6)
if nomes_categorias:
    caixa_categoria.current(0)

tk.Label(formulario, text="Data Compra (AAAA-MM-DD):", bg="white", font=("Arial", 10)).grid(row=1, column=2, sticky="w", padx=15, pady=6)
entrada_data = tk.Entry(formulario, width=28, font=("Arial", 10))
entrada_data.grid(row=1, column=3, padx=5, pady=6)
entrada_data.insert(0, datetime.now().strftime("%Y-%m-%d"))

tk.Label(formulario, text="Fim Garantia (AAAA-MM-DD):", bg="white", font=("Arial", 10)).grid(row=1, column=4, sticky="w", padx=15, pady=6)
entrada_garantia = tk.Entry(formulario, width=28, font=("Arial", 10))
entrada_garantia.grid(row=1, column=5, padx=5, pady=6)


# Funções de Lógica
def verificar_estado_garantia(data_str):
    if not data_str:
        return "Sem data"
    try:
        data_fim = datetime.strptime(data_str, "%Y-%m-%d").date()
        hoje = datetime.now().date()
        return "Ativa" if data_fim >= hoje else "Expirada"
    except ValueError:
        return "Formato inválido"


def limpar_formulario():
    global equipamento_selecionado_id
    equipamento_selecionado_id = None
    entrada_nome.delete(0, tk.END)
    entrada_marca.delete(0, tk.END)
    entrada_modelo.delete(0, tk.END)
    entrada_data.delete(0, tk.END)
    entrada_data.insert(0, datetime.now().strftime("%Y-%m-%d"))
    entrada_garantia.delete(0, tk.END)
    if nomes_categorias:
        caixa_categoria.current(0)

    botao_guardar.config(text="Adicionar Equipamento", bg="#2878f0")
    botao_eliminar.config(state="disabled")
    tabela.selection_remove(tabela.selection())


def atualizar_tabela(termo=""):
    for linha in tabela.get_children():
        tabela.delete(linha)

    lista = equipamentos.listar_equipamentos(termo)
    for eq in lista:
        estado = verificar_estado_garantia(eq[6])
        valores = (eq[0], eq[1], eq[2], eq[3], eq[4], eq[5], eq[6], estado)
        tag = "expirada" if estado == "Expirada" else "ativa"
        tabela.insert("", "end", values=valores, tags=(tag,))


def obter_categoria_id(nome_cat):
    for cat in categorias:
        if cat[1] == nome_cat:
            return cat[0]
    return None


def guardar_equipamento():
    global equipamento_selecionado_id
    nome = entrada_nome.get().strip()
    marca = entrada_marca.get().strip()
    modelo = entrada_modelo.get().strip()
    categoria_nome = caixa_categoria.get()
    data_compra = entrada_data.get().strip()
    garantia = entrada_garantia.get().strip()

    if not nome or not categoria_nome:
        messagebox.showwarning("Campos obrigatórios", "Preenche pelo menos o Nome e a Categoria.")
        return

    categoria_id = obter_categoria_id(categoria_nome)

    if equipamento_selecionado_id is None:
        equipamentos.adicionar_equipamento(nome, marca, modelo, categoria_id, data_compra, garantia)
        messagebox.showinfo("Sucesso", "Equipamento registado com sucesso!")
    else:
        equipamentos.atualizar_equipamento(equipamento_selecionado_id, nome, marca, modelo, categoria_id, data_compra, garantia)
        messagebox.showinfo("Sucesso", "Equipamento atualizado com sucesso!")

    limpar_formulario()
    atualizar_tabela(entrada_pesquisa.get().strip())


def selecionar_registo(event):
    global equipamento_selecionado_id
    selecao = tabela.selection()
    if not selecao:
        return

    valores = tabela.item(selecao[0], "values")
    equipamento_selecionado_id = valores[0]

    entrada_nome.delete(0, tk.END)
    entrada_nome.insert(0, valores[1])

    entrada_marca.delete(0, tk.END)
    entrada_marca.insert(0, valores[2])

    entrada_modelo.delete(0, tk.END)
    entrada_modelo.insert(0, valores[3])

    if valores[4] in nomes_categorias:
        caixa_categoria.set(valores[4])

    entrada_data.delete(0, tk.END)
    entrada_data.insert(0, valores[5])

    entrada_garantia.delete(0, tk.END)
    entrada_garantia.insert(0, valores[6])

    botao_guardar.config(text="Guardar Alterações", bg="#16a34a")
    botao_eliminar.config(state="normal")


def eliminar_registo():
    global equipamento_selecionado_id
    if equipamento_selecionado_id is None:
        return

    confirmar = messagebox.askyesno("Confirmar remoção", "Tens a certeza que queres eliminar este equipamento?")
    if confirmar:
        equipamentos.remover_equipamento(equipamento_selecionado_id)
        limpar_formulario()
        atualizar_tabela(entrada_pesquisa.get().strip())
        messagebox.showinfo("Eliminado", "Equipamento removido do sistema.")


# Botões do Formulário
frame_botoes = tk.Frame(formulario, bg="white")
frame_botoes.grid(row=2, column=0, columnspan=6, pady=(12, 2))

botao_guardar = tk.Button(
    frame_botoes,
    text="Adicionar Equipamento",
    command=guardar_equipamento,
    bg="#2878f0",
    fg="white",
    font=("Arial", 10, "bold"),
    padx=15,
    pady=6,
    cursor="hand2"
)
botao_guardar.pack(side="left", padx=5)

botao_eliminar = tk.Button(
    frame_botoes,
    text="Eliminar Selecionado",
    command=eliminar_registo,
    bg="#dc2626",
    fg="white",´´
    font=("Arial", 10, "bold"),
    padx=15,
    pady=6,
    state="disabled",
    cursor="hand2"
)
botao_eliminar.pack(side="left", padx=5)

botao_limpar = tk.Button(
    frame_botoes,
    text="Limpar / Novo",
    command=limpar_formulario,
    bg="#64748b",
    fg="white",
    font=("Arial", 10),
    padx=12,
    pady=6,
    cursor="hand2"
)
botao_limpar.pack(side="left", padx=5)

# Barra de Pesquisa e Título da Tabela
frame_pesquisa = tk.Frame(janela, bg="#f1f4f9")
frame_pesquisa.pack(fill="x", padx=25, pady=(10, 5))

tk.Label(
    frame_pesquisa,
    text="Equipamentos Registados",
    font=("Arial", 13, "bold"),
    bg="#f1f4f9",
    fg="#172b4d"
).pack(side="left")

entrada_pesquisa = tk.Entry(frame_pesquisa, width=30, font=("Arial", 10))
entrada_pesquisa.pack(side="right", padx=(5, 0))
entrada_pesquisa.bind("<KeyRelease>", lambda e: atualizar_tabela(entrada_pesquisa.get().strip()))

tk.Label(
    frame_pesquisa,
    text="Pesquisar:",
    font=("Arial", 10),
    bg="#f1f4f9",
    fg="#475569"
).pack(side="right")

# Tabela
colunas = ("ID", "Nome", "Marca", "Modelo", "Categoria", "Data Compra", "Fim Garantia", "Garantia")
tabela = ttk.Treeview(janela, columns=colunas, show="headings", height=12)

larguras = [45, 180, 110, 130, 110, 110, 110, 100]
for col, larg in zip(colunas, larguras):
    tabela.heading(col, text=col)
    tabela.column(col, width=larg, anchor="center" if col in ("ID", "Data Compra", "Fim Garantia", "Garantia") else "w")

tabela.tag_configure("expirada", foreground="#dc2626")
tabela.tag_configure("ativa", foreground="#15803d")

tabela.bind("<<TreeviewSelect>>", selecionar_registo)
tabela.pack(fill="both", expand=True, padx=25, pady=(0, 20))

# Carregar dados iniciais
atualizar_tabela()

janela.mainloop()
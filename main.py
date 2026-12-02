import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

import database
import equipamentos
import manutencoes

# 1. Inicializar base de dados
database.criar_tabelas()


# 2. Criar categorias iniciais se não existirem
if len(equipamentos.listar_categorias()) == 0:
    for cat in ["Computador", "Telemóvel", "Monitor", "Periférico", "Impressora"]:
        equipamentos.adicionar_categoria(cat)

categorias = equipamentos.listar_categorias()
nomes_categorias = [c[1] for c in categorias]
print(nomes_categorias)

# 3. Inserir dados de exemplo na 1ª execução
if len(equipamentos.listar_equipamentos()) == 0:
    equipamentos.adicionar_equipamento("Portátil Principal", "ASUS", "ROG Strix G15", 1, "2024-09-10", "2027-09-10")
    equipamentos.adicionar_equipamento("Smartphone Pessoal", "Samsung", "Galaxy S23", 2, "2023-05-15", "2025-05-15")
    equipamentos.adicionar_equipamento("Monitor Secundário", "LG", "UltraGear 24''", 3, "2025-01-20", "2028-01-20")

# Variável de controlo (None = modo adicionar | número = modo editar)
equipamento_selecionado_id = None

# Configuração da Janela Principal
janela = tk.Tk()
janela.title("InventárioTech - Gestão de Equipamentos")
janela.geometry("1280x800")
janela.configure(bg="#f1f4f9")
janela.configure(bg="#f1f4f9")

modo_escuro = False


# Estilizar a Tabela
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
entrada_nome = tk.Entry(formulario, width=22, font=("Arial", 10))
entrada_nome.grid(row=0, column=1, padx=5, pady=6)

tk.Label(formulario, text="Marca:", bg="white", font=("Arial", 10)).grid(row=0, column=2, sticky="w", padx=12, pady=6)
entrada_marca = tk.Entry(formulario, width=22, font=("Arial", 10))
entrada_marca.grid(row=0, column=3, padx=5, pady=6)

tk.Label(formulario, text="Modelo:", bg="white", font=("Arial", 10)).grid(row=0, column=4, sticky="w", padx=12, pady=6)
entrada_modelo = tk.Entry(formulario, width=22, font=("Arial", 10))
entrada_modelo.grid(row=0, column=5, padx=5, pady=6)

# Linha 1
tk.Label(formulario, text="Categoria (*):", bg="white", font=("Arial", 10)).grid(row=1, column=0, sticky="w", padx=5, pady=6)
caixa_categoria = ttk.Combobox(formulario, values=nomes_categorias, state="readonly", width=19, font=("Arial", 10))
caixa_categoria.grid(row=1, column=1, padx=5, pady=6)
if nomes_categorias:
    caixa_categoria.current(0)

tk.Label(formulario, text="Data Compra:", bg="white", font=("Arial", 10)).grid(row=1, column=2, sticky="w", padx=12, pady=6)
entrada_data = tk.Entry(formulario, width=22, font=("Arial", 10))
entrada_data.grid(row=1, column=3, padx=5, pady=6)
entrada_data.insert(0, datetime.now().strftime("%Y-%m-%d"))

tk.Label(formulario, text="Fim Garantia:", bg="white", font=("Arial", 10)).grid(row=1, column=4, sticky="w", padx=12, pady=6)
entrada_garantia = tk.Entry(formulario, width=22, font=("Arial", 10))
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

    for item in tabela.selection():
        tabela.selection_remove(item)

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
    botao_manutencoes.config(state="disabled")
    entrada_nome.focus()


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
    botao_manutencoes.config(state="normal")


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


def abrir_janela_manutencoes():
    if equipamento_selecionado_id is None:
        messagebox.showwarning("Aviso", "Seleciona primeiro um equipamento na tabela.")
        return

    nome_equip = entrada_nome.get()
    manutencao_selecionada_id = None  # Controla se estamos a criar (None) ou a editar (ID)

    jan_manut = tk.Toplevel(janela)
    jan_manut.title(f"Histórico de Manutenções - {nome_equip}")
    jan_manut.geometry("760x520")
    jan_manut.configure(bg="#f1f4f9")
    jan_manut.grab_set()

    tk.Label(
        jan_manut,
        text=f"Manutenções: {nome_equip}",
        font=("Arial", 15, "bold"),
        bg="#f1f4f9",
        fg="#172b4d"
    ).pack(anchor="w", padx=20, pady=(15, 10))

    form_m = tk.LabelFrame(jan_manut, text=" Dados da Manutenção ", bg="white", font=("Arial", 10, "bold"), padx=10, pady=10)
    form_m.pack(fill="x", padx=20, pady=5)

    tk.Label(form_m, text="Data (AAAA-MM-DD):", bg="white").grid(row=0, column=0, padx=5, pady=5, sticky="w")
    ent_data_m = tk.Entry(form_m, width=15)
    ent_data_m.grid(row=0, column=1, padx=5, pady=5)
    ent_data_m.insert(0, datetime.now().strftime("%Y-%m-%d"))

    tk.Label(form_m, text="Tipo:", bg="white").grid(row=0, column=2, padx=5, pady=5, sticky="w")
    cb_tipo = ttk.Combobox(form_m, values=["Preventiva", "Corretiva", "Upgrade"], state="readonly", width=15)
    cb_tipo.grid(row=0, column=3, padx=5, pady=5)
    cb_tipo.current(0)

    tk.Label(form_m, text="Custo (€):", bg="white").grid(row=0, column=4, padx=5, pady=5, sticky="w")
    ent_custo = tk.Entry(form_m, width=12)
    ent_custo.grid(row=0, column=5, padx=5, pady=5)
    ent_custo.insert(0, "0.00")

    tk.Label(form_m, text="Descrição:", bg="white").grid(row=1, column=0, padx=5, pady=5, sticky="w")
    ent_desc = tk.Entry(form_m, width=65)
    ent_desc.grid(row=1, column=1, columnspan=5, padx=5, pady=5, sticky="w")

    # Funções internas da janela de manutenções
    def limpar_form_manutencao():
        nonlocal manutencao_selecionada_id
        manutencao_selecionada_id = None

        for item in tab_m.selection():
            tab_m.selection_remove(item)

        ent_data_m.delete(0, tk.END)
        ent_data_m.insert(0, datetime.now().strftime("%Y-%m-%d"))
        cb_tipo.current(0)
        ent_custo.delete(0, tk.END)
        ent_custo.insert(0, "0.00")
        ent_desc.delete(0, tk.END)

        btn_guardar_m.config(text="Registar Manutenção", bg="#2878f0")
        btn_eliminar_m.config(state="disabled")
        ent_desc.focus()

    def carregar_manutencoes():
        for item in tab_m.get_children():
            tab_m.delete(item)
        registos = manutencoes.listar_manutencoes_por_equipamento(equipamento_selecionado_id)
        for r in registos:
            tab_m.insert("", "end", values=(r[0], r[1], r[2], r[3], f"{r[4]:.2f} €"))

    def selecionar_manutencao(event):
        nonlocal manutencao_selecionada_id
        selecao = tab_m.selection()
        if not selecao:
            return

        vals = tab_m.item(selecao[0], "values")
        manutencao_selecionada_id = vals[0]

        ent_data_m.delete(0, tk.END)
        ent_data_m.insert(0, vals[1])

        cb_tipo.set(vals[2])

        ent_desc.delete(0, tk.END)
        ent_desc.insert(0, vals[3])

        # Remove o símbolo ' €' ao carregar o valor para a caixa de texto
        valor_limpo = str(vals[4]).replace("€", "").strip()
        ent_custo.delete(0, tk.END)
        ent_custo.insert(0, valor_limpo)

        btn_guardar_m.config(text="Guardar Alterações", bg="#16a34a")
        btn_eliminar_m.config(state="normal")



    
    def guardar_manutencao():
        nonlocal manutencao_selecionada_id
        data_m = ent_data_m.get().strip()
        tipo_m = cb_tipo.get()
        desc_m = ent_desc.get().strip()
        try:
            custo_m = float(ent_custo.get().replace(",", "."))
        except ValueError:
            messagebox.showwarning("Erro", "O custo deve ser um número válido (ex: 25.50).", parent=jan_manut)
            return

        if not data_m or not desc_m:
            messagebox.showwarning("Aviso", "Preenche a data e a descrição da manutenção.", parent=jan_manut)
            return

        if manutencao_selecionada_id is None:
            manutencoes.adicionar_manutencao(equipamento_selecionado_id, data_m, tipo_m, desc_m, custo_m)
            messagebox.showinfo("Sucesso", "Manutenção registada com sucesso!", parent=jan_manut)
        else:
            manutencoes.atualizar_manutencao(manutencao_selecionada_id, data_m, tipo_m, desc_m, custo_m)
            messagebox.showinfo("Sucesso", "Manutenção atualizada com sucesso!", parent=jan_manut)

        limpar_form_manutencao()
        carregar_manutencoes()

    def eliminar_manutencao():
        nonlocal manutencao_selecionada_id
        if manutencao_selecionada_id is None:
            return

        confirmar = messagebox.askyesno("Confirmar", "Queres eliminar este registo de manutenção?", parent=jan_manut)
        if confirmar:
            manutencoes.remover_manutencao(manutencao_selecionada_id)
            limpar_form_manutencao()
            carregar_manutencoes()
            messagebox.showinfo("Eliminado", "Registo de manutenção removido.", parent=jan_manut)

    # Barra de botões das manutenções
    frame_btns_m = tk.Frame(form_m, bg="white")
    frame_btns_m.grid(row=2, column=0, columnspan=6, pady=(8, 2))

    btn_guardar_m = tk.Button(
        frame_btns_m,
        text="Registar Manutenção",
        command=guardar_manutencao,
        bg="#2878f0",
        fg="white",
        font=("Arial", 9, "bold"),
        padx=12,
        pady=5,
        cursor="hand2"
    )
    btn_guardar_m.pack(side="left", padx=5)

    btn_eliminar_m = tk.Button(
        frame_btns_m,
        text="Eliminar Manutenção",
        command=eliminar_manutencao,
        bg="#dc2626",
        fg="white",
        font=("Arial", 9, "bold"),
        padx=12,
        pady=5,
        state="disabled",
        cursor="hand2"
    )
    btn_eliminar_m.pack(side="left", padx=5)

    btn_limpar_m = tk.Button(
        frame_btns_m,
        text="Limpar / Nova",
        command=limpar_form_manutencao,
        bg="#64748b",
        fg="white",
        font=("Arial", 9),
        padx=10,
        pady=5,
        cursor="hand2"
    )
    btn_limpar_m.pack(side="left", padx=5)

    # Tabela de manutenções
    cols_m = ("ID", "Data", "Tipo", "Descrição", "Custo (€)")
    tab_m = ttk.Treeview(jan_manut, columns=cols_m, show="headings", height=10)
    for col, larg in zip(cols_m, [40, 100, 100, 360, 80]):
        tab_m.heading(col, text=col)
        tab_m.column(col, width=larg, anchor="center" if col in ("ID", "Data", "Custo (€)") else "w")

    tab_m.bind("<<TreeviewSelect>>", selecionar_manutencao)
    tab_m.pack(fill="both", expand=True, padx=20, pady=10)

    carregar_manutencoes()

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
    fg="white",
    font=("Arial", 10, "bold"),
    padx=15,
    pady=6,
    state="disabled",
    cursor="hand2"
)
botao_eliminar.pack(side="left", padx=5)

botao_manutencoes = tk.Button(
    frame_botoes,
    text="Histórico Manutenções",
    command=abrir_janela_manutencoes,
    bg="#0f766e",
    fg="white",
    font=("Arial", 10, "bold"),
    padx=15,
    pady=6,
    state="disabled",
    cursor="hand2"
)
botao_manutencoes.pack(side="left", padx=5)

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


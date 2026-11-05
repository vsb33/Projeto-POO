

import os
import tkinter as tk
from tkinter import messagebox, ttk

#======================================================
# CLASSE BASE: PRODUTO
#======================================================
class Produto:
    def __init__(self, codigo, nome, preco, quantidade):
        self.__codigo = codigo
        self.__nome = nome
        self.__preco = preco
        self.__quantidade = quantidade

    # gets e sets
    def get_codigo(self):
        return self.__codigo

    def set_codigo(self, codigo):
        if str(codigo).strip() != "":
            self.__codigo = codigo

    def get_nome(self):
        return self.__nome

    def set_nome(self, nome):
        if str(nome).strip() != "":
            self.__nome = nome

    def get_preco(self):
        return self.__preco

    def set_preco(self, preco):
        if preco >= 0:
            self.__preco = preco  

    def get_quantidade(self):
        return self.__quantidade

    def set_quantidade(self, quantidade):
        if quantidade >= 0:
            self.__quantidade = quantidade

    def get_tipo(self):
        return "geral"        

    # Preparação para salvar em arquivo TXT
    def transformar_em_linha_txt(self):
        return f"{self.get_tipo()};{self.get_codigo()};{self.get_nome()};{self.get_preco()};{self.get_quantidade()}"

#======================================================
#  CLASSE DEPENDENTE: ROUPA
#======================================================
class Roupa(Produto):
    def __init__(self, codigo, nome, preco, quantidade, tamanho):
        super().__init__(codigo, nome, preco, quantidade)
        self.__tamanho = tamanho # P, M, G...

    def get_tamanho(self):
        return self.__tamanho
    
    def set_tamanho(self, tamanho):
        if str(tamanho).strip() != "":
           self.__tamanho = tamanho
    
    def get_tipo(self):
        return "roupa" 

    # Incluindo "Tamanho" ao TXT na mesma ordem do carregar_dados
    def transformar_em_linha_txt(self):
        return f"{self.get_tipo()};{self.get_codigo()};{self.get_nome()};{self.get_preco()};{self.get_quantidade()};{self.get_tamanho()}"

#========================================================
# CLASSE GERENCIADORA: SISTEMA DA LOJA
#========================================================
class SistemaLoja:
    def __init__(self):
        self.__produtos = []
        self.__nome_arquivo = "produtos.txt"
        self.carregar_dados()

    def get_produtos(self):
        return self.__produtos

    def buscar_por_codigo(self, codigo):
        for produto in self.__produtos:
            if produto.get_codigo() == codigo:
                return produto
        return None

    def adicionar_produto(self, produto):
        self.__produtos.append(produto)
        self.salvar_dados()

    def remover_produto(self, produto):
        self.__produtos.remove(produto)
        self.salvar_dados()

    def salvar_dados(self):
        try:
            with open(self.__nome_arquivo, "w", encoding="utf-8") as arquivo:
                for produto in self.__produtos:
                    arquivo.write(produto.transformar_em_linha_txt() + "\n")
        except Exception as erro:
            print(f"Erro ao salvar dados: {erro}")

    def carregar_dados(self):
        if not os.path.exists(self.__nome_arquivo):
            return

        try:
            with open(self.__nome_arquivo, "r", encoding="utf-8") as arquivo:
                linhas = arquivo.readlines()

            self.__produtos = []
            for linha in linhas:
                linha = linha.strip()
                if not linha:
                    continue

                dados = linha.split(";")
                if dados[0] == "roupa" and len(dados) == 6:
                    roupa = Roupa(
                        codigo=dados[1],
                        nome=dados[2],
                        preco=float(dados[3]),
                        quantidade=int(dados[4]),
                        tamanho=dados[5],
                    )    
                    self.__produtos.append(roupa)
        except Exception as erro:
            print(f"Erro ao carregar dados: {erro}")

# ============================================================
# INTERFACE GRÁFICA COM TKINTER
# ============================================================
class SistemaLojaGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Controle de Loja de Roupas")
        self.root.geometry("780x520")
        self.root.minsize(700, 450)

        self.sistema = SistemaLoja()

        # Estilização
        style = ttk.Style()
        style.theme_use("clam")

        # Janela Principal e Sistema de Abas (Notebook)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.aba_listar = ttk.Frame(self.notebook)
        self.aba_cadastrar = ttk.Frame(self.notebook)
        self.aba_editar = ttk.Frame(self.notebook)
        self.aba_excluir = ttk.Frame(self.notebook)

        self.notebook.add(self.aba_listar, text="📋 Listagem & Busca")
        self.notebook.add(self.aba_cadastrar, text="➕ Cadastrar")
        self.notebook.add(self.aba_editar, text="✏️ Editar")
        self.notebook.add(self.aba_excluir, text="❌ Excluir")

        # Construção de cada tela
        self._construir_aba_listar()
        self._construir_aba_cadastrar()
        self._construir_aba_editar()
        self._construir_aba_excluir()

        # Atualiza a tabela ao abrir
        self.atualizar_tabela()

    def _construir_aba_listar(self):
        frame_busca = ttk.Frame(self.aba_listar)
        frame_busca.pack(fill="x", padx=10, pady=10)

        ttk.Label(frame_busca, text="Buscar por Código:").pack(side="left", padx=5)
        self.entry_busca = ttk.Entry(frame_busca, width=15)
        self.entry_busca.pack(side="left", padx=5)

        btn_buscar = ttk.Button(frame_busca, text="🔍 Buscar", command=self.filtrar_tabela)
        btn_buscar.pack(side="left", padx=5)

        btn_reset = ttk.Button(frame_busca, text="🔄 Mostrar Todos", command=self.atualizar_tabela)
        btn_reset.pack(side="left", padx=5)

        colunas = ("codigo", "nome", "preco", "quantidade", "tamanho")
        self.tabela = ttk.Treeview(self.aba_listar, columns=colunas, show="headings")

        self.tabela.heading("codigo", text="Código")
        self.tabela.heading("nome", text="Nome / Peça")
        self.tabela.heading("preco", text="Preço (R$)")
        self.tabela.heading("quantidade", text="Estoque")
        self.tabela.heading("tamanho", text="Tamanho")

        self.tabela.column("codigo", width=100, anchor="center")
        self.tabela.column("nome", width=250, anchor="w")
        self.tabela.column("preco", width=100, anchor="center")
        self.tabela.column("quantidade", width=100, anchor="center")
        self.tabela.column("tamanho", width=100, anchor="center")

        scrollbar = ttk.Scrollbar(self.aba_listar, orient="vertical", command=self.tabela.yview)
        self.tabela.configure(yscrollcommand=scrollbar.set)

        self.tabela.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=5)
        scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=5)

    def atualizar_tabela(self):
        for row in self.tabela.get_children():
            self.tabela.delete(row)

        for p in self.sistema.get_produtos():
            if isinstance(p, Roupa):
                self.tabela.insert(
                    "",
                    "end",
                    values=(
                        p.get_codigo(),
                        p.get_nome(),
                        f"R$ {p.get_preco():.2f}",
                        p.get_quantidade(),
                        p.get_tamanho(),
                    ),
                )

    def filtrar_tabela(self):
        codigo = self.entry_busca.get().strip()
        if not codigo:
            self.atualizar_tabela()
            return

        produto = self.sistema.buscar_por_codigo(codigo)
        for row in self.tabela.get_children():
            self.tabela.delete(row)

        if produto and isinstance(produto, Roupa):
            self.tabela.insert(
                "",
                "end",
                values=(
                    produto.get_codigo(),
                    produto.get_nome(),
                    f"R$ {produto.get_preco():.2f}",
                    produto.get_quantidade(),
                    produto.get_tamanho(),
                ),
            )
        else:
            messagebox.showwarning("Busca", "Nenhum produto encontrado com esse código.")

    def _construir_aba_cadastrar(self):
        frame_form = ttk.LabelFrame(self.aba_cadastrar, text=" Informações da Roupa ")
        frame_form.pack(padx=20, pady=20, fill="both", expand=True)

        ttk.Label(frame_form, text="Código / ID:").grid(row=0, column=0, sticky="w", padx=10, pady=10)
        self.cad_codigo = ttk.Entry(frame_form, width=25)
        self.cad_codigo.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(frame_form, text="Nome / Descrição:").grid(row=1, column=0, sticky="w", padx=10, pady=10)
        self.cad_nome = ttk.Entry(frame_form, width=40)
        self.cad_nome.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(frame_form, text="Preço (R$):").grid(row=2, column=0, sticky="w", padx=10, pady=10)
        self.cad_preco = ttk.Entry(frame_form, width=25)
        self.cad_preco.grid(row=2, column=1, padx=10, pady=10)

        ttk.Label(frame_form, text="Quantidade em Estoque:").grid(row=3, column=0, sticky="w", padx=10, pady=10)
        self.cad_qtd = ttk.Entry(frame_form, width=25)
        self.cad_qtd.grid(row=3, column=1, padx=10, pady=10)

        ttk.Label(frame_form, text="Tamanho:").grid(row=4, column=0, sticky="w", padx=10, pady=10)
        self.cad_tamanho = ttk.Combobox(
            frame_form,
            values=["PP", "P", "M", "G", "GG", "XG"],
            width=22,
            state="readonly",
        )
        self.cad_tamanho.grid(row=4, column=1, padx=10, pady=10)
        self.cad_tamanho.set("M")

        btn_salvar = ttk.Button(frame_form, text="💾 Salvar Produto", command=self.executar_cadastro)
        btn_salvar.grid(row=5, column=1, sticky="e", padx=10, pady=15)

    def executar_cadastro(self):
        codigo = self.cad_codigo.get().strip()
        nome = self.cad_nome.get().strip()
        preco_str = self.cad_preco.get().strip().replace(",", ".")
        qtd_str = self.cad_qtd.get().strip()
        tamanho = self.cad_tamanho.get().strip()

        if not codigo or not nome or not preco_str or not qtd_str:
            messagebox.showerror("Erro de Validação", "Por favor, preencha todos os campos!")
            return

        if self.sistema.buscar_por_codigo(codigo) is not None:
            messagebox.showerror("Erro", "Já existe um produto cadastrado com este código!")
            return

        try:
            preco = float(preco_str)
            quantidade = int(qtd_str)
            if preco < 0 or quantidade < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro de Digitação", "Preço e Quantidade devem ser números válidos!")
            return

        nova_roupa = Roupa(codigo, nome, preco, quantidade, tamanho)
        self.sistema.adicionar_produto(nova_roupa)

        messagebox.showinfo("Sucesso", "Produto cadastrado e salvo no arquivo!")

        self.cad_codigo.delete(0, tk.END)
        self.cad_nome.delete(0, tk.END)
        self.cad_preco.delete(0, tk.END)
        self.cad_qtd.delete(0, tk.END)

        self.atualizar_tabela()

    def _construir_aba_editar(self):
        frame_busca = ttk.Frame(self.aba_editar)
        frame_busca.pack(fill="x", padx=20, pady=10)

        ttk.Label(frame_busca, text="Código do Produto a Editar:").pack(side="left", padx=5)
        self.edit_busca_codigo = ttk.Entry(frame_busca, width=15)
        self.edit_busca_codigo.pack(side="left", padx=5)

        btn_carregar = ttk.Button(frame_busca, text="📥 Carregar Dados", command=self.carregar_para_edicao)
        btn_carregar.pack(side="left", padx=5)

        self.frame_edit_form = ttk.LabelFrame(self.aba_editar, text=" Alterar Dados ")
        self.frame_edit_form.pack(padx=20, pady=10, fill="both", expand=True)

        ttk.Label(self.frame_edit_form, text="Nome:").grid(row=0, column=0, sticky="w", padx=10, pady=10)
        self.edit_nome = ttk.Entry(self.frame_edit_form, width=40)
        self.edit_nome.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(self.frame_edit_form, text="Preço (R$):").grid(row=1, column=0, sticky="w", padx=10, pady=10)
        self.edit_preco = ttk.Entry(self.frame_edit_form, width=25)
        self.edit_preco.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(self.frame_edit_form, text="Estoque:").grid(row=2, column=0, sticky="w", padx=10, pady=10)
        self.edit_qtd = ttk.Entry(self.frame_edit_form, width=25)
        self.edit_qtd.grid(row=2, column=1, padx=10, pady=10)

        ttk.Label(self.frame_edit_form, text="Tamanho:").grid(row=3, column=0, sticky="w", padx=10, pady=10)
        self.edit_tamanho = ttk.Combobox(
            self.frame_edit_form,
            values=["PP", "P", "M", "G", "GG", "XG"],
            width=22,
            state="readonly",
        )
        self.edit_tamanho.grid(row=3, column=1, padx=10, pady=10)

        btn_atualizar = ttk.Button(self.frame_edit_form, text="💾 Salvar Alterações", command=self.executar_edicao)
        btn_atualizar.grid(row=4, column=1, sticky="e", padx=10, pady=15)

        self.produto_em_edicao = None

    def carregar_para_edicao(self):
        codigo = self.edit_busca_codigo.get().strip()
        produto = self.sistema.buscar_por_codigo(codigo)

        if not produto:
            messagebox.showerror("Erro", "Produto não encontrado!")
            return

        self.produto_em_edicao = produto

        self.edit_nome.delete(0, tk.END)
        self.edit_nome.insert(0, produto.get_nome())

        self.edit_preco.delete(0, tk.END)
        self.edit_preco.insert(0, str(produto.get_preco()))

        self.edit_qtd.delete(0, tk.END)
        self.edit_qtd.insert(0, str(produto.get_quantidade()))

        if isinstance(produto, Roupa):
            self.edit_tamanho.set(produto.get_tamanho())

    def executar_edicao(self):
        if not self.produto_em_edicao:
            messagebox.showwarning("Aviso", "Carregue um produto válido primeiro usando o código.")
            return

        try:
            novo_nome = self.edit_nome.get().strip()
            novo_preco = float(self.edit_preco.get().strip().replace(",", "."))
            nova_qtd = int(self.edit_qtd.get().strip())
            novo_tamanho = self.edit_tamanho.get().strip()

            if novo_preco < 0 or nova_qtd < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Verifique os valores numéricos informados.")
            return

        self.produto_em_edicao.set_nome(novo_nome)
        self.produto_em_edicao.set_preco(novo_preco)
        self.produto_em_edicao.set_quantidade(nova_qtd)

        if isinstance(self.produto_em_edicao, Roupa):
            self.produto_em_edicao.set_tamanho(novo_tamanho)

        self.sistema.salvar_dados()
        messagebox.showinfo("Sucesso", "Produto atualizado com sucesso!")
        self.atualizar_tabela()

    def _construir_aba_excluir(self):
        frame_excluir = ttk.LabelFrame(self.aba_excluir, text=" Remover Produto do Estoque ")
        frame_excluir.pack(padx=20, pady=30, fill="both", expand=True)

        ttk.Label(frame_excluir, text="Código do Produto:").pack(pady=(20, 5))
        self.exc_codigo = ttk.Entry(frame_excluir, width=20)
        self.exc_codigo.pack(pady=5)

        self.lbl_info_excluir = ttk.Label(
            frame_excluir, text="Digite o código para visualizar os dados.", font=("Arial", 10, "italic")
        )
        self.lbl_info_excluir.pack(pady=15)

        btn_buscar_exc = ttk.Button(frame_excluir, text="🔍 Verificar", command=self.verificar_para_exclusao)
        btn_buscar_exc.pack(pady=5)

        btn_deletar = ttk.Button(frame_excluir, text="🗑️ Confirmar Exclusão", command=self.executar_exclusao)
        btn_deletar.pack(pady=15)

        self.produto_para_excluir = None

    def verificar_para_exclusao(self):
        codigo = self.exc_codigo.get().strip()
        produto = self.sistema.buscar_por_codigo(codigo)

        if not produto:
            self.lbl_info_excluir.config(text="❌ Produto não encontrado.", foreground="red")
            self.produto_para_excluir = None
            return

        self.produto_para_excluir = produto
        if isinstance(produto, Roupa):
            info = f"Produto: {produto.get_nome()} | Tamanho: {produto.get_tamanho()} | Preço: R$ {produto.get_preco():.2f}"
            self.lbl_info_excluir.config(text=info, foreground="blue")

    def executar_exclusao(self):
        if not self.produto_para_excluir:
            messagebox.showwarning("Aviso", "Verifique um código válido antes de excluir.")
            return

        resposta = messagebox.askyesno(
            "Confirmar Exclusão",
            f"Tem certeza que deseja excluir '{self.produto_para_excluir.get_nome()}'?",
        )

        if resposta:
            self.sistema.remover_produto(self.produto_para_excluir)
            messagebox.showinfo("Sucesso", "Produto removido com sucesso!")

            self.exc_codigo.delete(0, tk.END)
            self.lbl_info_excluir.config(
                text="Digite o código para visualizar os dados.", foreground="black"
            )
            self.produto_para_excluir = None

            self.atualizar_tabela()

# ============================================================
# EXECUÇÃO DA APLICAÇÃO
# ============================================================
def main():
    root = tk.Tk()
    app = SistemaLojaGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
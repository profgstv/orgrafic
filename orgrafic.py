import sys
import os
import webbrowser
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QLabel, 
                            QPushButton, QVBoxLayout, QHBoxLayout, 
                            QTableWidget, QTableWidgetItem, QFileDialog,
                            QDialog, QFormLayout, QLineEdit, QMessageBox, QInputDialog, QGroupBox)
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt


class BibliotecaGestao(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Orgrafic - Sistema de Biblioteca")
        self.setGeometry(100, 100, 800, 600)
        
        # Dados da biblioteca
        self.livros = []
        self.emprestimos = []
        self.arquivo_dados = "biblioteca.db"
        
        # Carregar dados ao iniciar
        self.carregar_dados()
        
        # Adicionar Ícone
        app_icon = QIcon('./icon.svg')
        app.setWindowIcon(app_icon)

        # Criar interface
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        layout = QVBoxLayout()
        
        # Botões
        self.btn_catalogar = QPushButton("Catalogar Livro")
        self.btn_catalogar.clicked.connect(self.catalogar_livro)
        
        self.btn_buscar = QPushButton("Buscar Livro")
        self.btn_buscar.clicked.connect(self.buscar_livro)
        
        self.btn_emprestar = QPushButton("Registrar Empréstimo")
        self.btn_emprestar.clicked.connect(self.registrar_emprestimo)
        
        self.btn_devolver = QPushButton("Devolver Livro")
        self.btn_devolver.clicked.connect(self.devolver_livro_dialog)
        
        self.btn_listar = QPushButton("Listar Livros")
        self.btn_listar.clicked.connect(self.listar_livros_dialog)

        self.btn_sobre = QPushButton("Sobre")
        self.btn_sobre.clicked.connect(self.sobre_dialog)
        
        # Área de texto para mostrar informações
        self.info_label = QLabel("Bem-vindo ao Orgrafic - Sistema de Biblioteca!")
        
        layout.addWidget(QLabel("Menu Principal:"))
        layout.addWidget(self.btn_catalogar)
        layout.addWidget(self.btn_buscar)
        layout.addWidget(self.btn_emprestar)
        layout.addWidget(self.btn_devolver)
        layout.addWidget(self.btn_listar)
        layout.addWidget(self.btn_sobre)
        layout.addWidget(self.info_label)
        
        self.central_widget.setLayout(layout)

    def carregar_dados(self):
        if os.path.exists(self.arquivo_dados):
            try:
                with open(self.arquivo_dados, mode='r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    self.livros = [dict(row) for row in reader]
            except:
                QMessageBox.warning(self, "Erro", "Falha ao carregar dados da biblioteca!")
        else:
            self.livros = []
            with open(self.arquivo_dados, mode='w', encoding='utf-8') as f:
                fieldnames = ['titulo', 'autor', 'isbn', 'disponivel']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()

    def salvar_dados(self):
        with open(self.arquivo_dados, mode='w', encoding='utf-8') as f:
            fieldnames = ['titulo', 'autor', 'isbn', 'disponivel']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for livro in self.livros:
                writer.writerow(livro)

    def catalogar_livro(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Catalogar Livro")
        dialog.setLayout(QFormLayout())
        
        inputs = {
            'titulo': QLineEdit(),
            'autor': QLineEdit(),
            'isbn': QLineEdit()
        }
        
        for label, field in inputs.items():
            if label == 'titulo':
                local_label = 'Título'
            elif label == 'autor':
                local_label = 'Autor'
            elif label == 'isbn':
                local_label = 'ISBN'
            dialog.layout().addRow(QLabel(local_label), field)
        
        botao_ok = QPushButton("OK")
        botao_ok.clicked.connect(lambda: self._salvar_unidade(dialog, inputs))
        botao_cancel = QPushButton("Cancelar")
        botao_cancel.clicked.connect(dialog.reject)
        
        dialog.layout().addRow(botao_ok, botao_cancel)
        resultado = dialog.exec_()
        
        if resultado == QDialog.Accepted:
            livro = {k: v.text() for k, v in inputs.items()}
            livro['disponivel'] = 'Sim'
            self.livros.append(livro)
            self.salvar_dados()
            self.info_label.setText(f"Livro '{livro['titulo']}' catalogado com sucesso!")

    def _salvar_unidade(self, dialog, inputs):
        titulo = inputs['titulo'].text()
        autor = inputs['autor'].text()
        isbn = inputs['isbn'].text()
        
        # Verificar duplicações
        if any(l['isbn'] == isbn for l in self.livros):
            QMessageBox.warning(dialog, "Erro", "ISBN já cadastrado!")
            return
        else:
            dialog.accept()

    def buscar_livro(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Buscar Livro")
        dialog.setLayout(QFormLayout())
        
        busca = QLineEdit()
        dialog.layout().addRow(QLabel("Nome do Livro"), busca)
        
        botao_ok = QPushButton("Buscar")
        botao_ok.clicked.connect(lambda: self.resultados_busca(busca))
        botao_cancel = QPushButton("Cancelar")
        botao_cancel.clicked.connect(dialog.reject)
        
        dialog.layout().addRow(botao_ok, botao_cancel)
        dialog.exec_()

    def resultados_busca(self, busca):
        resultados = [l for l in self.livros if l['titulo'].lower().find(busca.text().lower()) != -1]
        
        if not resultados:
            self.info_label.setText("Livro não encontrado!")
            return
        else:
            self.lista_de_livros_dialog(resultados)

    def registrar_emprestimo(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Registrar Empréstimo")
        dialog.setLayout(QFormLayout())
        
        inputs = {
            'ISBN': QLineEdit(),
            'Nome do Aluno': QLineEdit(),
            'Data de devolução': QLineEdit()
        }
        
        for label, field in inputs.items():
            dialog.layout().addRow(QLabel(label), field)
        
        botao_ok = QPushButton("OK")
        botao_ok.clicked.connect(lambda: self._processar_emprestimo(dialog, inputs))
        botao_cancel = QPushButton("Cancelar")
        botao_cancel.clicked.connect(dialog.reject)
        
        dialog.layout().addRow(botao_ok, botao_cancel)
        dialog.exec_()

    def _processar_emprestimo(self, dialog, inputs):
        isbn = inputs['ISBN'].text()
        aluno = inputs['Nome do Aluno'].text()
        data = inputs['Data de devolução'].text()
        
        # Encontrar o livro
        livro = next((l for l in self.livros if l['isbn'] == isbn), None)
        if not livro or livro['disponivel'] != 'Sim':
            QMessageBox.warning(dialog, "Erro", "Livro indisponível!")
            return
        
        # Verificar se já está emprestado
        if any(e['isbn'] == isbn and e['aluno'] == aluno for e in self.emprestimos):
            QMessageBox.warning(dialog, "Erro", "Este livro já está emprestado por este membro!")
            return
        
        self.emprestimos.append({
            'isbn': isbn,
            'aluno': aluno,
            'data': data
        })
        
        # Atualizar disponibilidade
        livro['disponivel'] = 'Não'
        self.salvar_dados()
        self.info_label.setText(f"Empréstimo registrado: ISBN {isbn}")
        dialog.accept()

    def devolver_livro_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Devolver Livro")
        dialog.setLayout(QFormLayout())
        
        devolver = {
            'isbn': QLineEdit(),
            'aluno': QLineEdit()
        }

        dialog.layout().addRow(QLabel("ISBN"), devolver['isbn'])
        dialog.layout().addRow(QLabel("Aluno"), devolver['aluno'])
        
        botao_ok = QPushButton("Devolver")
        botao_ok.clicked.connect(lambda: self._devolver_livro(dialog, devolver))
        botao_cancel = QPushButton("Cancelar")
        botao_cancel.clicked.connect(dialog.reject)
        
        dialog.layout().addRow(botao_ok, botao_cancel)
        dialog.exec_()

    def _devolver_livro(self, dialog, devolver):
        isbn = devolver['isbn'].text()
        aluno = devolver['aluno'].text()

        # Encontrar o livro
        livro = next((l for l in self.livros if l['isbn'] == isbn), None)
        if not livro or livro['disponivel'] != 'Não':
            self.info_label.setText("Livro não emprestado ou inexistente!")
            return

        # Atualizar disponibilidade
        livro['disponivel'] = 'Sim'
        self.salvar_dados()
        self.info_label.setText(f"Livro {isbn} devolvido com sucesso!")
        dialog.accept()

    def listar_livros_dialog(self, livros):
        self.lista_de_livros_dialog(self.livros)

    def lista_de_livros_dialog(self, lista):
        dialog = QDialog(self)
        dialog.setWindowTitle("Lista de Livros")
        layout = QVBoxLayout()
        
        table = QTableWidget()
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(['Título', 'Autor', 'ISBN', 'Disponível'])
        
        # Preencher tabela
        table.setRowCount(len(lista))
        for i, livro in enumerate(lista):
            table.setItem(i, 0, QTableWidgetItem(livro['titulo']))
            table.setItem(i, 1, QTableWidgetItem(livro['autor']))
            table.setItem(i, 2, QTableWidgetItem(livro['isbn']))
            table.setItem(i, 3, QTableWidgetItem(livro['disponivel']))
            
        botao_fechar = QPushButton("Fechar")
        botao_fechar.clicked.connect(dialog.reject)
        
        layout.addWidget(table)
        layout.addWidget(botao_fechar)
        dialog.setLayout(layout)
        dialog.exec_()

    def sobre_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Sobre o orgrafic.py")
        layout = QVBoxLayout()

        grupo = QGroupBox("Orgrafic - Organização de Bibliotecas Escolares")
        layout.addWidget(grupo)
        grupo_layout = QVBoxLayout()

        info_text = """
        Orgrafic é um projeto de aplicativo de software livre e open source desenvolvido para auxiliar na organização de bibliotecas escolares e salas de leitura.

        orgrafic.py
        Versão: 0.1.0
        Licença: GNU General Public License v3.0
        Desenvolvido por: profgstv/Gustavo Jorge
        Ano: 2025
        """

        self.info_label = QLabel(info_text)
        self.info_label.setWordWrap(True)

        grupo_layout.addWidget(self.info_label)
        grupo.setLayout(grupo_layout)

        # Botão de link para repositório
        self.link_button_repo = QPushButton("Visitar Repositório no GitHub")
        self.link_button_repo.clicked.connect(self.sobre_link_repo)
        layout.addWidget(self.link_button_repo)

        # Botão de link para o portifolio
        self.link_button_user = QPushButton("Ver mais Projetos")
        self.link_button_user.clicked.connect(self.sobre_link_user)
        layout.addWidget(self.link_button_user)

        # Botão de fechar
        self.close_button = QPushButton("Fechar")
        self.close_button.clicked.connect(dialog.close)
        layout.addWidget(self.close_button)
       
        dialog.setLayout(layout)
        dialog.exec_()
    
    def sobre_link_repo(self):
        url = str("https://github.com/profgstv/orgrafic")
        webbrowser.open(url, new=2, autoraise=True)

    def sobre_link_user(self):
        url = str("https://profgstv.github.io/portifolio")
        webbrowser.open(url, new=2, autoraise=True)


if __name__ == "__main__":
    import sys
    import csv
    
    app = QApplication(sys.argv)
    janela = BibliotecaGestao()
    janela.show()
    sys.exit(app.exec_())

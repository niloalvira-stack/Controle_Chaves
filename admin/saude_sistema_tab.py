# -*- coding: utf-8 -*-
"""
Aba: Saúde do Sistema
Controle de Chaves — IFRS Campus Alvorada
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFrame,
    QScrollArea, QGridLayout, QSpacerItem, QSizePolicy, QDialog, QTableWidget, QTableWidgetItem
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from utils.saude_sistema import executar_checkup_completo
from config import get_db_connection
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class SaudeSistemaTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.atualizar()

    def init_ui(self):
        layout_principal = QVBoxLayout()

        # Título
        titulo = QLabel("🩺 Saúde do Sistema")
        fonte_titulo = QFont()
        fonte_titulo.setPointSize(16)
        fonte_titulo.setBold(True)
        titulo.setFont(fonte_titulo)
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout_principal.addWidget(titulo)

        # Botões — Estilo Padronizado do Sistema
        self.btn_atualizar = QPushButton("🔄 Executar Checkup Completo")
        self.btn_atualizar.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)
        self.btn_atualizar.clicked.connect(self.atualizar)
        layout_principal.addWidget(self.btn_atualizar)

        self.btn_historico = QPushButton("📜 Ver Histórico de Checkups")
        self.btn_historico.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1e7e34;
            }
        """)
        self.btn_historico.clicked.connect(self.mostrar_historico)
        layout_principal.addWidget(self.btn_historico)

        self.btn_graficos = QPushButton("📊 Gráficos de Histórico")
        self.btn_graficos.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #545b62;
            }
        """)
        self.btn_graficos.clicked.connect(self.mostrar_graficos)
        layout_principal.addWidget(self.btn_graficos)

        # ✅ LINHA DUPLICADA REMOVIDA AQUI!

        # Área de rolagem
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.conteudo = QWidget()
        self.layout_conteudo = QVBoxLayout(self.conteudo)
        scroll.setWidget(self.conteudo)
        layout_principal.addWidget(scroll)

        self.setLayout(layout_principal)

    def mostrar_graficos(self):
        from config import get_db_connection
        from PyQt6.QtWidgets import QDialog, QVBoxLayout

        dialog = QDialog(self)
        dialog.setWindowTitle("📊 Gráficos de Histórico — Saúde do Sistema")
        dialog.resize(900, 600)

        # Buscar dados do histórico
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT data_hora, pendencias_mensagem, disco_mensagem
            FROM historico_checkups
            ORDER BY data_hora ASC
            LIMIT 30
        """)
        registros = cur.fetchall()
        cur.close()
        conn.close()

        # Preparar dados para o gráfico
        datas = []
        valores_pendencias = []

        for dt, pend_msg, disco_msg in registros:
            datas.append(dt)
            # Extrai o número da mensagem "Total de movimentações abertas: 15"
            try:
                num = int(pend_msg.split(":")[1].strip())
                valores_pendencias.append(num)
            except:
                valores_pendencias.append(0)

        # Criar figura com matplotlib
        fig = Figure(figsize=(8, 5), dpi=100)
        ax = fig.add_subplot(111)

        ax.plot(datas, valores_pendencias, marker='o', color='#007bff', linewidth=2)
        ax.set_title("📈 Movimentações Abertas ao Longo do Tempo", fontsize=14)
        ax.set_xlabel("Data/Hora")
        ax.set_ylabel("Quantidade")
        ax.tick_params(axis='x', rotation=45)
        ax.grid(True, alpha=0.3)
        fig.tight_layout()

        canvas = FigureCanvas(fig)
        layout = QVBoxLayout()
        layout.addWidget(canvas)
        dialog.setLayout(layout)
        dialog.exec()

    def criar_card(self, titulo, mensagem, status):
        """Cria um card visual para cada verificação"""
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)

        # Cores conforme o status
        if status == "ok":
            cor_fundo = "#e8f8e8"
            cor_borda = "#28a745"
            icone = "✅"
        elif status == "alerta":
            cor_fundo = "#fff8e1"
            cor_borda = "#ffc107"
            icone = "⚠️"
        else:
            cor_fundo = "#ffe8e8"
            cor_borda = "#dc3545"
            icone = "🔴"

        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {cor_fundo};
                border: 2px solid {cor_borda};
                border-radius: 8px;
                padding: 12px;
                margin: 6px;
            }}
        """)

        layout_card = QVBoxLayout()
        label_titulo = QLabel(f"{icone} <b>{titulo}</b>")
        fonte = QFont()
        fonte.setBold(True)
        label_titulo.setFont(fonte)
        layout_card.addWidget(label_titulo)

        label_mensagem = QLabel(mensagem)
        layout_card.addWidget(label_mensagem)

        frame.setLayout(layout_card)
        return frame

    def atualizar(self):
        # Limpa o conteúdo anterior
        while self.layout_conteudo.count() > 0:
            item = self.layout_conteudo.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Executa o checkup
        relatorio = executar_checkup_completo()

        # Data/Hora
        label_data = QLabel(f"<i>Última verificação: {relatorio['data_hora']}</i>")
        self.layout_conteudo.addWidget(label_data)

        # Status GERAL (card maior)
        card_geral = self.criar_card(
            "Status Geral",
            relatorio["geral"]["mensagem"],
            relatorio["geral"]["status"]
        )
        self.layout_conteudo.addWidget(card_geral)

        # Banco de Dados
        card_banco = self.criar_card(
            "Banco de Dados",
            relatorio["banco"]["mensagem"],
            relatorio["banco"]["status"]
        )
        self.layout_conteudo.addWidget(card_banco)

        # Disco
        card_disco = self.criar_card(
            "Espaço em Disco",
            relatorio["disco"]["mensagem"],
            relatorio["disco"]["status"]
        )
        self.layout_conteudo.addWidget(card_disco)

        # Pendências
        card_pendencias = self.criar_card(
            "Movimentações Abertas",
            relatorio["pendencias"]["mensagem"],
            relatorio["pendencias"]["status"]
        )
        self.layout_conteudo.addWidget(card_pendencias)

        self.layout_conteudo.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))

    def mostrar_historico(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("📜 Histórico de Checkups")
        dialog.resize(700, 400)

        tabela = QTableWidget()
        tabela.setColumnCount(5)
        tabela.setHorizontalHeaderLabels(["Data/Hora", "Geral", "Banco", "Disco", "Pendências"])

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT data_hora, status_geral, banco_status, disco_status, pendencias_status FROM historico_checkups ORDER BY data_hora DESC LIMIT 30")
        registros = cur.fetchall()
        cur.close()
        conn.close()

        tabela.setRowCount(len(registros))
        for linha, (dt, geral, banco, disco, pend) in enumerate(registros):
            tabela.setItem(linha, 0, QTableWidgetItem(str(dt)))
            tabela.setItem(linha, 1, QTableWidgetItem(geral))
            tabela.setItem(linha, 2, QTableWidgetItem(banco))
            tabela.setItem(linha, 3, QTableWidgetItem(disco))
            tabela.setItem(linha, 4, QTableWidgetItem(pend))

        layout = QVBoxLayout()
        layout.addWidget(tabela)
        dialog.setLayout(layout)
        dialog.exec()

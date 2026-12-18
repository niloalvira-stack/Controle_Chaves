# -*- coding: utf-8 -*-
"""
Módulo: Saúde do Sistema
Controle de Chaves — IFRS Campus Alvorada
Funções para verificar o status geral do sistema, enviar alertas e salvar histórico
"""

import psycopg2
import shutil
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from config import get_db_connection
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt


def verificar_banco():
    """Verifica se a conexão com o PostgreSQL está funcionando"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.close()
        conn.close()
        return {
            "status": "ok",
            "mensagem": "Banco de dados conectado com sucesso"
        }
    except Exception as e:
        return {
            "status": "erro",
            "mensagem": f"Falha na conexão: {str(e)}"
        }


def verificar_disco(caminho="C:\\"):
    """Verifica o espaço livre em disco"""
    try:
        total, usado, livre = shutil.disk_usage(caminho)
        total_gb = total / (1024 ** 3)
        livre_gb = livre / (1024 ** 3)
        porcentagem_livre = (livre / total) * 100

        if porcentagem_livre < 10:
            status = "alerta"
        else:
            status = "ok"

        return {
            "status": status,
            "total_gb": round(total_gb, 2),
            "livre_gb": round(livre_gb, 2),
            "porcentagem_livre": round(porcentagem_livre, 2),
            "mensagem": f"Espaço livre: {round(livre_gb, 2)} GB"
        }
    except Exception as e:
        return {
            "status": "erro",
            "mensagem": f"Falha ao ler disco: {str(e)}"
        }


def contar_pendencias():
    """Conta quantas chaves estão em atraso"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT COUNT(*) FROM movimentacoes
            WHERE data_retorno IS NULL
        """)
        total = cur.fetchone()[0]
        cur.close()
        conn.close()

        if total > 20:
            status = "alerta"
        else:
            status = "ok"

        return {
            "status": status,
            "total_pendencias": total,
            "mensagem": f"Total de movimentações abertas: {total}"
        }
    except Exception as e:
        return {
            "status": "erro",
            "mensagem": f"Falha ao contar pendências: {str(e)}"
        }


def enviar_alerta_ti(relatorio, email_destino, servidor_smtp, porta_smtp, remetente, senha):
    """Envia um e-mail de alerta para a equipe de TI quando houver problema crítico"""
    corpo = f"""
    <h1>🔴 ALERTA DE SAÚDE DO SISTEMA — CONTROLE DE CHAVES</h1>
    <p><strong>Data/Hora:</strong> {relatorio['data_hora']}</p>
    <br>
    <p><strong>Banco de Dados:</strong> {relatorio['banco']['mensagem']}</p>
    <p><strong>Disco:</strong> {relatorio['disco']['mensagem']}</p>
    <p><strong>Movimentações Abertas:</strong> {relatorio['pendencias']['mensagem']}</p>
    <br>
    <p><strong>Status Geral:</strong> {relatorio['geral']['mensagem']}</p>
    """

    msg = MIMEText(corpo, 'html', 'utf-8')
    msg['Subject'] = "🔴 ALERTA CRÍTICO — Controle de Chaves"
    msg['From'] = remetente
    msg['To'] = email_destino

    try:
        with smtplib.SMTP(servidor_smtp, porta_smtp, timeout=10) as server:
            server.starttls()
            server.login(remetente, senha)
            server.send_message(msg)
        print("📧 Alerta crítico enviado para a TI!")
        return True
    except Exception as e:
        print(f"❌ Falha ao enviar alerta: {e}")
        return False


def salvar_no_historico(resultado):
    """Salva o resultado do checkup na tabela historico_checkups"""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO historico_checkups (
                status_geral,
                banco_status, banco_mensagem,
                disco_status, disco_mensagem,
                pendencias_status, pendencias_mensagem
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            resultado["geral"]["status"],
            resultado["banco"]["status"], resultado["banco"]["mensagem"],
            resultado["disco"]["status"], resultado["disco"]["mensagem"],
            resultado["pendencias"]["status"], resultado["pendencias"]["mensagem"]
        ))
        conn.commit()
        cur.close()
        conn.close()
        print("📜 Checkup salvo no histórico!")
    except Exception as e:
        print(f"❌ Falha ao salvar histórico: {e}")


def executar_checkup_completo(email_ti=None, smtp_servidor=None, smtp_porta=None, smtp_remetente=None, smtp_senha=None):
    """Executa TODAS as verificações e retorna um relatório completo"""
    agora = datetime.now()

    resultado = {
        "data_hora": agora.strftime("%d/%m/%Y %H:%M:%S"),
        "banco": verificar_banco(),
        "disco": verificar_disco(),
        "pendencias": contar_pendencias()
    }

    # Define o status geral
    todos_ok = all([
        resultado["banco"]["status"] == "ok",
        resultado["disco"]["status"] == "ok",
        resultado["pendencias"]["status"] == "ok"
    ])

    tem_alerta = any([
        resultado["disco"]["status"] == "alerta",
        resultado["pendencias"]["status"] == "alerta"
    ])

    if todos_ok:
        resultado["geral"] = {"status": "ok", "mensagem": "✅ Sistema saudável!"}
    elif tem_alerta:
        resultado["geral"] = {"status": "alerta", "mensagem": "⚠️ Há itens que merecem atenção!"}
    else:
        resultado["geral"] = {"status": "critico", "mensagem": "🔴 Problemas críticos detectados!"}
        # Se for crítico e tiver os dados de e-mail, envia o alerta!
        if email_ti and smtp_servidor and smtp_porta and smtp_remetente and smtp_senha:
            enviar_alerta_ti(resultado, email_ti, smtp_servidor, smtp_porta, smtp_remetente, smtp_senha)

    # Salva SEMPRE no histórico
    salvar_no_historico(resultado)

    return resultado

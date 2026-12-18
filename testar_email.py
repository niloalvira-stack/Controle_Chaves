import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ================= CONFIGURAÇÕES =================
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORTA = 587
EMAIL_REMETENTE = "cybersecuri.alvorada@alvorada.ifrs.edu.br"
EMAIL_SENHA = "eaqxmmzgecbyiahn"
EMAIL_DESTINATARIO = "nilo.alvira@alvorada.ifrs.edu.br"
# =================================================

msg = MIMEMultipart()
msg["From"] = EMAIL_REMETENTE
msg["To"] = EMAIL_DESTINATARIO
msg["Subject"] = "🔔 Teste de E-mail — Sistema de Segurança"

corpo = """
Olá! 👋

Este é um teste de envio de e-mail do sistema de segurança do IFRS Campus Alvorada.

✅ Se você está lendo esta mensagem, a configuração está funcionando perfeitamente!

---
Servidor: smtp.ifrs.edu.br:587
Data: 13/11/2026
"""

msg.attach(MIMEText(corpo, "plain", "utf-8"))

try:
    print(f"📤 Conectando a {SMTP_SERVER}:{SMTP_PORTA}...")
    with smtplib.SMTP(SMTP_SERVER, SMTP_PORTA, timeout=15) as servidor:
        servidor.starttls()
        print("🔐 Conexão TLS estabelecida")
        servidor.login(EMAIL_REMETENTE, EMAIL_SENHA)
        print("✅ Login realizado")
        servidor.send_message(msg)
    print(f"\n✅ E-MAIL ENVIADO COM SUCESSO!")
    print(f"📧 Verifique sua caixa: {EMAIL_DESTINATARIO}")
except Exception as e:
    print(f"\n❌ ERRO ao enviar: {type(e).__name__}: {e}")
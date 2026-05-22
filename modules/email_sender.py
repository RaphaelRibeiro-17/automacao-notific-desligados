"""
modules/email_sender.py — Envio de Notificações por E-mail
===========================================================
Responsabilidade única: ler a base de responsáveis e enviar e-mail individual
para cada um com o Excel consolidado em anexo.
"""

import logging
import os
import smtplib
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import pandas as pd

from modules.config import (
    SMTP_SERVER,
    SMTP_PORT,
    EMAIL_REMETENTE,
    EMAILS_COPIA,
    PATH_RESPONSAVEIS,
    JIRA_EMAIL,
    MODO_TESTE
)
from modules.email_template import gerar_template

log = logging.getLogger(__name__)


def montar_email(remetente, destinatario, cc, assunto, html, texto_simples, caminho_anexo):
    msg = MIMEMultipart("mixed")
    msg["From"]    = remetente
    msg["To"]      = destinatario
    msg["Cc"]      = ", ".join(cc) if cc else ""
    msg["Subject"] = assunto

    corpo_alternativo = MIMEMultipart("alternative")
    corpo_alternativo.attach(MIMEText(texto_simples, "plain", "utf-8"))
    corpo_alternativo.attach(MIMEText(html, "html", "utf-8"))
    msg.attach(corpo_alternativo)

    with open(caminho_anexo, "rb") as f:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(f.read())
    encoders.encode_base64(part)
    part.add_header(
        "Content-Disposition",
        f'attachment; filename="{os.path.basename(caminho_anexo)}"'
    )
    msg.attach(part)
    return msg


def enviar_notificacoes(caminho_anexo, jira_ticket):
    log.info("=== ETAPA 3: Envio de E-mails ===")

    if MODO_TESTE:
        log.info("[MODO TESTE] E-mails NAO serao enviados para os responsaveis reais.")
        log.info(f"[MODO TESTE] Destinatario real sera substituido por: {JIRA_EMAIL}")

    try:
        df_resp = pd.read_excel(PATH_RESPONSAVEIS)
    except Exception as e:
        log.error(f"Erro ao ler base de responsaveis: {e}")
        return

    enviados_ok   = []
    enviados_erro = []

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    except Exception as e:
        log.error(f"Falha ao conectar ao servidor SMTP ({SMTP_SERVER}:{SMTP_PORT}): {e}")
        if MODO_TESTE:
            log.warning("[MODO TESTE] Erro de SMTP esperado fora da rede corporativa/VPN.")
        return

    try:
        for _, row in df_resp.iterrows():
            sistema           = str(row.get("SISTEMA", "")).strip()
            destinatario_real = str(row.get("E-MAIL",  "")).strip()

            if not destinatario_real or destinatario_real.lower() == "nan":
                log.warning(f"Sistema '{sistema}' sem e-mail cadastrado - ignorado.")
                continue

            destinatario_envio = JIRA_EMAIL if MODO_TESTE else destinatario_real
            prefixo_log        = "[MODO TESTE] " if MODO_TESTE else ""

            try:
                numero_controle = jira_ticket.replace("REQ-", "") if jira_ticket else ""
                assunto = (
                    f"{prefixo_log}Revogação de Acessos — Colaboradores Desligados — #{numero_controle}"
                )

                html, texto_simples = gerar_template(
                    sistema=sistema,
                    modo_teste=MODO_TESTE,
                    destinatario_real=destinatario_real
                )

                lista_cc = [] if MODO_TESTE else [
                    e.strip() for e in EMAILS_COPIA.split(",") if e.strip()
                ]

                msg = montar_email(
                    remetente=EMAIL_REMETENTE,
                    destinatario=destinatario_envio,
                    cc=lista_cc,
                    assunto=assunto,
                    html=html,
                    texto_simples=texto_simples,
                    caminho_anexo=caminho_anexo
                )

                server.sendmail(
                    EMAIL_REMETENTE,
                    [destinatario_envio] + lista_cc,
                    msg.as_string()
                )
                log.info(f"{prefixo_log}E-mail enviado: {sistema} -> {destinatario_envio} (real: {destinatario_real})")
                enviados_ok.append(sistema)

            except Exception as e:
                log.error(f"Falha ao enviar e-mail para {sistema} <{destinatario_envio}>: {e}")
                enviados_erro.append(sistema)
    finally:
        server.quit()

    log.info(f"--- Resumo: {len(enviados_ok)} enviados | {len(enviados_erro)} com falha ---")
    if enviados_erro:
        log.warning(f"Sistemas com falha no envio: {enviados_erro}")

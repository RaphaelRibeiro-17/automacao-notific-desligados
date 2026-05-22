"""
tests/test_email.py — Teste Isolado do Envio de E-mails
=======================================================
Testa APENAS o envio de e-mails via SMTP.
Pré-requisito: rode test_drive.py primeiro para gerar o Excel de teste.

Como rodar:
  python tests/test_email.py
"""

import sys
import os
import logging

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from modules.logger_config import configurar_logger
from modules.email_sender import enviar_notificacoes

configurar_logger()
log = logging.getLogger(__name__)


def main():
    log.info("========================================")
    log.info(" TESTE ISOLADO - EMAIL SENDER")
    log.info("========================================")

    pasta_resultado = "Resultado"
    arquivos_excel = [
        f for f in os.listdir(pasta_resultado)
        if f.endswith(".xlsx")
    ] if os.path.exists(pasta_resultado) else []

    if not arquivos_excel:
        log.error("Nenhum Excel encontrado em Resultado/. Rode test_drive.py primeiro.")
        return

    arquivo_mais_recente = sorted(arquivos_excel)[-1]
    caminho_excel = os.path.join(pasta_resultado, arquivo_mais_recente)
    log.info(f"Usando arquivo: {caminho_excel}")

    enviar_notificacoes(caminho_excel, "GIA-TESTE-EMAIL")

    log.info("========================================")
    log.info(" TESTE DE E-MAIL CONCLUIDO")
    log.info("========================================")


if __name__ == "__main__":
    main()

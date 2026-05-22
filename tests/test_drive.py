"""
tests/test_drive.py — Teste Isolado da Leitura do Google Drive
==============================================================
Testa APENAS a conexão com o Drive e a leitura dos CSVs.

Como rodar:
  python tests/test_drive.py
"""

import sys
import os
import logging

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from modules.logger_config import configurar_logger
from modules.drive_reader import processar_arquivos

configurar_logger()
log = logging.getLogger(__name__)


def main():
    log.info("========================================")
    log.info(" TESTE ISOLADO - DRIVE READER")
    log.info("========================================")

    caminho = processar_arquivos()

    log.info("========================================")
    if caminho:
        log.info(f" RESULTADO: Excel gerado com sucesso -> {caminho}")
        log.info(" Verifique o arquivo na pasta Resultado/")
    else:
        log.error(" RESULTADO: Falha na leitura do Drive. Verifique o log acima.")
    log.info("========================================")


if __name__ == "__main__":
    main()

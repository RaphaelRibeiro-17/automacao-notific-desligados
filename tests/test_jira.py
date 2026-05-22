"""
tests/test_jira.py — Teste Isolado da Integração com JIRA
==========================================================
Testa APENAS a criação do chamado no JIRA.

Como rodar:
  python tests/test_jira.py
"""

import sys
import os
import logging

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from modules.logger_config import configurar_logger
from modules.jira_client import abrir_chamado_jira
from modules.config import MODO_TESTE, JIRA_BASE_URL, JIRA_EMAIL

configurar_logger()
log = logging.getLogger(__name__)


def main():
    log.info("========================================")
    log.info(" TESTE ISOLADO - JIRA CLIENT")
    log.info("========================================")
    log.info(f" URL:   {JIRA_BASE_URL}")
    log.info(f" Email: {JIRA_EMAIL}")
    log.info(f" Modo:  {'TESTE (simulado)' if MODO_TESTE else 'REAL (vai criar chamado de verdade!)'}")
    log.info("========================================")

    caminho_ficticio = "Resultado/Lista_Desligados_Consolidada_TESTE.xlsx"

    ticket = abrir_chamado_jira(
        caminho_anexo=caminho_ficticio,
        titulo="[TESTE AUTOMATIZADO] Validacao de integracao JIRA - pode fechar",
        descricao=(
            "Este chamado foi criado automaticamente para validar a integração\n"
            "do script de revogação de acessos com o JIRA Service Management.\n\n"
            "Pode ser fechado sem ação necessária."
        )
    )

    log.info("========================================")
    if ticket:
        log.info(f" RESULTADO: Chamado criado com sucesso -> {ticket}")
        log.info(" Verifique o chamado no JIRA e feche-o manualmente.")
    else:
        log.error(" RESULTADO: Falha ao criar chamado. Verifique o log acima.")
    log.info("========================================")


if __name__ == "__main__":
    main()

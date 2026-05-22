"""
main.py — Orquestrador do Processo Semanal de Revogação de Acessos
=====================================================================
Este é o ÚNICO arquivo que você precisa rodar. Ele chama cada etapa
na ordem correta, passando o resultado de uma para a próxima.

Fluxo completo:
  Etapa 1: Lê os CSVs do Google Drive e gera o Excel consolidado
  Etapa 2: Abre um chamado no JIRA para rastreabilidade (controle SOX)
  Etapa 3: Envia e-mail para cada responsável de sistema com o Excel em anexo

Como rodar:
  python main.py

Variáveis de ambiente necessárias:
  Todas estão no arquivo .env (nunca commitar esse arquivo!)
  Use o .env.example como referência para criar o seu.
"""

import logging
import sys

from dotenv import load_dotenv

from modules.drive_reader import processar_arquivos
from modules.jira_client import abrir_chamado_jira
from modules.email_sender import enviar_notificacoes
from modules.logger_config import configurar_logger
from modules.config import MODO_TESTE

configurar_logger()
log = logging.getLogger(__name__)


def main():
    log.info("========================================")
    if MODO_TESTE:
        log.info(" ⚠  MODO TESTE ATIVADO - nenhum dado real sera enviado")
    log.info(" PROCESSO SEMANAL DE DESLIGADOS INICIADO")
    log.info("========================================")

    caminho_excel = processar_arquivos()

    if not caminho_excel:
        log.error("Processo encerrado: falha na consolidacao dos dados.")
        sys.exit(1)

    numero_jira = abrir_chamado_jira(caminho_excel)

    if not numero_jira:
        log.warning("Chamado JIRA nao foi criado. Prosseguindo sem numero do ticket.")
        numero_jira = "SEM-TICKET"

    enviar_notificacoes(caminho_excel, numero_jira)

    log.info("========================================")
    log.info(" PROCESSO FINALIZADO")
    log.info("========================================")


if __name__ == "__main__":
    main()

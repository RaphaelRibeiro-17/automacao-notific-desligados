"""
modules/jira_client.py — Integração com JIRA Service Management
================================================================
Fluxo deste módulo (3 etapas via API):
  1. POST /rest/servicedeskapi/request            → Cria o chamado
  2. POST /rest/servicedeskapi/request/{id}/comment → Adiciona comentário com detalhes
  3a. POST /rest/servicedeskapi/servicedesk/{id}/attachTemporaryFile → Upload temporário
  3b. POST /rest/servicedeskapi/request/{id}/attachment → Confirma o anexo

Por que só o campo 'summary' no payload de criação?
  O tipo de chamado foi configurado com campos gerenciados pela Extension for
  Jira Service Management (app de terceiros). A API nativa só enxerga 'summary'.
  Os demais detalhes são registrados via comentário automático.
"""

import logging
import datetime
import os

import requests

from modules.config import (
    JIRA_BASE_URL,
    JIRA_EMAIL,
    JIRA_API_TOKEN,
    JIRA_SERVICE_DESK_ID,
    JIRA_REQUEST_TYPE_ID,
    JIRA_TELEFONE,
    JIRA_DEPARTAMENTO,
    JIRA_LOCALIDADE,
    JIRA_BR_SOLICITANTE,
    MODO_TESTE
)

log = logging.getLogger(__name__)
data_hoje = datetime.date.today().strftime("%d/%m/%Y")


def abrir_chamado_jira(caminho_anexo, titulo=None, descricao=None):
    log.info("=== ETAPA 2: Abertura do chamado no JIRA ===")

    if MODO_TESTE:
        ticket_simulado = f"REQ-TESTE-{datetime.date.today().strftime('%Y-%m-%d')}"
        log.info(f"[MODO TESTE] Chamado JIRA NAO criado. Ticket simulado: {ticket_simulado}")
        log.info(f"[MODO TESTE] Titulo que seria usado: {titulo or 'Titulo padrao semanal'}")
        log.info(f"[MODO TESTE] Anexo que seria enviado: {caminho_anexo}")
        return ticket_simulado

    numero_ticket, issue_id = _criar_chamado(titulo)

    if not numero_ticket:
        log.error("Criação do chamado falhou. Etapas seguintes canceladas.")
        return None

    nome_arquivo = os.path.basename(caminho_anexo) if caminho_anexo else "planilha_desligados.xlsx"
    _adicionar_comentario(issue_id, numero_ticket, nome_arquivo, descricao)

    if caminho_anexo and os.path.exists(caminho_anexo):
        _anexar_arquivo(issue_id, caminho_anexo, numero_ticket)
    else:
        log.warning(f"Arquivo de anexo nao encontrado: {caminho_anexo}")

    return numero_ticket


def _criar_chamado(titulo):
    titulo_final = titulo or (
        f"REVOGACAO DE ACESSOS - COLABORADORES DESLIGADOS - PROCESSO SEMANAL - {data_hoje}"
    )

    url     = f"{JIRA_BASE_URL}/rest/servicedeskapi/request"
    auth    = (JIRA_EMAIL, JIRA_API_TOKEN)
    headers = {"Content-Type": "application/json", "X-ExperimentalApi": "opt-in"}
    payload = {
        "serviceDeskId": JIRA_SERVICE_DESK_ID,
        "requestTypeId": JIRA_REQUEST_TYPE_ID,
        "requestFieldValues": {"summary": titulo_final}
    }

    try:
        log.info(f"Criando chamado JIRA: {titulo_final}")
        response = requests.post(url, json=payload, auth=auth, headers=headers)
        response.raise_for_status()
        dados         = response.json()
        numero_ticket = dados.get("issueKey", "N/D")
        issue_id      = dados.get("issueId", dados.get("id", None))
        log.info(f"Chamado criado com sucesso: {numero_ticket} (ID interno: {issue_id})")
        return numero_ticket, issue_id
    except requests.exceptions.HTTPError as e:
        log.error(f"Erro HTTP ao criar chamado JIRA: {e} | Resposta: {response.text}")
        return None, None
    except Exception as e:
        log.error(f"Erro inesperado ao criar chamado JIRA: {e}")
        return None, None


def _adicionar_comentario(issue_id, numero_ticket, nome_arquivo, descricao=None):
    url     = f"{JIRA_BASE_URL}/rest/servicedeskapi/request/{issue_id}/comment"
    auth    = (JIRA_EMAIL, JIRA_API_TOKEN)
    headers = {"Content-Type": "application/json", "X-ExperimentalApi": "opt-in"}

    bloco_descricao = f"\nObservacao      : {descricao}\n" if descricao else ""

    corpo = (
        f"--- DETALHES DO PROCESSO (preenchido automaticamente) ---\n\n"
        f"Departamento   : {JIRA_DEPARTAMENTO}\n"
        f"Localidade     : {JIRA_LOCALIDADE}\n"
        f"BR Solicitante : {JIRA_BR_SOLICITANTE}\n"
        f"Telefone       : {JIRA_TELEFONE}\n"
        f"Data do Processo: {data_hoje}\n"
        f"Arquivo Gerado : {nome_arquivo}\n"
        f"{bloco_descricao}\n"
        f"--- Este comentario foi gerado automaticamente pelo script de revogacao ---"
    )

    payload = {"body": corpo, "public": True}

    try:
        response = requests.post(url, json=payload, auth=auth, headers=headers)
        response.raise_for_status()
        log.info(f"Comentario adicionado ao chamado {numero_ticket}")
    except Exception as e:
        log.warning(f"Falha ao adicionar comentario ao chamado {numero_ticket}: {e}")


def _anexar_arquivo(issue_id, caminho_anexo, numero_ticket):
    # Passo 3a: Upload temporário
    url_temp = f"{JIRA_BASE_URL}/rest/servicedeskapi/servicedesk/{JIRA_SERVICE_DESK_ID}/attachTemporaryFile"
    auth     = (JIRA_EMAIL, JIRA_API_TOKEN)
    headers_temp = {"X-Atlassian-Token": "no-check", "X-ExperimentalApi": "opt-in"}

    try:
        nome_arquivo = os.path.basename(caminho_anexo)
        with open(caminho_anexo, "rb") as f:
            response_temp = requests.post(
                url_temp,
                headers=headers_temp,
                auth=auth,
                files={"file": (nome_arquivo, f, "application/octet-stream")}
            )
        response_temp.raise_for_status()
        temp_ids = [
            item["temporaryAttachmentId"]
            for item in response_temp.json().get("temporaryAttachments", [])
        ]

        if not temp_ids:
            log.warning("Nenhum ID temporário retornado no upload do anexo.")
            return

        # Passo 3b: Confirma o anexo no chamado
        url_attach = f"{JIRA_BASE_URL}/rest/servicedeskapi/request/{issue_id}/attachment"
        headers_attach = {"Content-Type": "application/json", "X-ExperimentalApi": "opt-in"}
        payload_attach = {"temporaryAttachmentIds": temp_ids, "public": True}

        response_attach = requests.post(url_attach, json=payload_attach, auth=auth, headers=headers_attach)
        response_attach.raise_for_status()
        log.info(f"Arquivo '{nome_arquivo}' anexado com sucesso ao chamado {numero_ticket}")

    except Exception as e:
        log.warning(f"Falha ao anexar arquivo ao chamado {numero_ticket}: {e}")
        log.warning("Chamado criado mas sem anexo. Anexe manualmente se necessario.")

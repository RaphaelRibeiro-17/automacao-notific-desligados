"""
modules/config.py — Configurações Centralizadas
================================================
Todos os módulos importam suas variáveis de ambiente a partir daqui.
Assim, se uma variável mudar de nome no .env, basta ajustar neste arquivo.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── Google Drive ──────────────────────────────────────────────────────────────────
GOOGLE_CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH")
DRIVE_FOLDER_ID          = os.getenv("DRIVE_FOLDER_ID")

# ── JIRA Service Management ──────────────────────────────────────────────────────
JIRA_BASE_URL        = os.getenv("JIRA_BASE_URL")
JIRA_EMAIL           = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN       = os.getenv("JIRA_API_TOKEN")
JIRA_SERVICE_DESK_ID = os.getenv("JIRA_SERVICE_DESK_ID")
JIRA_REQUEST_TYPE_ID = os.getenv("JIRA_REQUEST_TYPE_ID")

JIRA_TELEFONE       = os.getenv("JIRA_TELEFONE",      "11962128650")
JIRA_DEPARTAMENTO   = os.getenv("JIRA_DEPARTAMENTO",  "DIRETORIA EXECUTIVA DE VAREJO")
JIRA_LOCALIDADE     = os.getenv("JIRA_LOCALIDADE",    "Campus")
JIRA_BR_SOLICITANTE = os.getenv("JIRA_BR_SOLICITANTE", "brext13248")

# ── SMTP Relay Interno (Carrefour) ──────────────────────────────────────────────
SMTP_SERVER     = os.getenv("SMTP_SERVER",   "internalsmtp.carrefour.com")
SMTP_PORT       = int(os.getenv("SMTP_PORT", 25))
EMAIL_REMETENTE = os.getenv("EMAIL_REMETENTE")
EMAILS_COPIA    = os.getenv("EMAILS_COPIA", "")

# ── Caminhos locais ─────────────────────────────────────────────────────────────────
PATH_RESPONSAVEIS = os.getenv("PATH_RESPONSAVEIS")
PATH_DESTINO      = os.getenv("PATH_DESTINO", "Resultado")

# ── Modo Teste ──────────────────────────────────────────────────────────────────────
MODO_TESTE = os.getenv("MODO_TESTE", "false").lower() in ("true", "ative", "1", "sim")

# ── Constantes do processo ─────────────────────────────────────────────────────────────
PREFIXOS_ARQUIVOS = ["ter_", "big_", "crf_"]
COLUNAS_SENSIVEIS = ["CPF", "RG", "SALARIO", "ENDERECO"]

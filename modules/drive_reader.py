"""
modules/drive_reader.py — Leitura e Consolidação dos CSVs do Google Drive
=========================================================================
Responsabilidade única deste módulo:
  Conectar ao Google Drive via Service Account, localizar os CSVs de desligados,
  baixá-los em memória, consolidar num único DataFrame e salvar como Excel.
"""

import io
import os
import logging
import datetime

import pandas as pd
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

from modules.config import (
    GOOGLE_CREDENTIALS_PATH,
    DRIVE_FOLDER_ID,
    PATH_DESTINO,
    PREFIXOS_ARQUIVOS,
    COLUNAS_SENSIVEIS
)

log = logging.getLogger(__name__)
data_hoje = datetime.date.today().strftime("%Y-%m-%d")


def autenticar_drive():
    scopes = ["https://www.googleapis.com/auth/drive.readonly"]
    creds = service_account.Credentials.from_service_account_file(
        GOOGLE_CREDENTIALS_PATH,
        scopes=scopes
    )
    return build("drive", "v3", credentials=creds)


def listar_arquivos_drive(service):
    log.info("Listando arquivos na pasta do Drive...")
    resultado = service.files().list(
        q=f"'{DRIVE_FOLDER_ID}' in parents and mimeType='text/csv' and trashed=false",
        fields="files(id, name)",
        orderBy="name desc",
        supportsAllDrives=True,
        includeItemsFromAllDrives=True
    ).execute()

    arquivos = resultado.get("files", [])
    log.info(f"Total de arquivos CSV encontrados na pasta: {len(arquivos)}")

    selecionados = {}
    for arquivo in arquivos:
        for prefixo in PREFIXOS_ARQUIVOS:
            if arquivo["name"].startswith(prefixo) and prefixo not in selecionados:
                selecionados[prefixo] = arquivo
                log.info(f"Arquivo selecionado: {arquivo['name']} (id: {arquivo['id']})")

    return selecionados


def baixar_csv_em_memoria(service, file_id):
    request = service.files().get_media(
        fileId=file_id,
        supportsAllDrives=True
    )
    buffer = io.BytesIO()
    downloader = MediaIoBaseDownload(buffer, request)
    concluido = False
    while not concluido:
        _, concluido = downloader.next_chunk()
    buffer.seek(0)
    return buffer


def processar_arquivos():
    log.info("=== ETAPA 1: Consolidacao de Dados ===")

    try:
        service = autenticar_drive()
        arquivos = listar_arquivos_drive(service)
    except Exception as e:
        log.error(f"Falha ao autenticar ou listar arquivos do Drive: {e}")
        return None

    if not arquivos:
        log.error("Nenhum arquivo encontrado na pasta do Drive. Encerrando.")
        return None

    lista_dfs = []
    for prefixo, arquivo in arquivos.items():
        try:
            buffer = baixar_csv_em_memoria(service, arquivo["id"])
            df = pd.read_csv(buffer, sep=",", encoding="latin1")
            lista_dfs.append(df)
            log.info(f"Arquivo carregado: {arquivo['name']} ({len(df)} registros)")
        except Exception as e:
            log.warning(f"Falha ao processar arquivo {arquivo['name']}: {e}")

    if not lista_dfs:
        log.error("Nenhum arquivo pode ser lido. Encerrando.")
        return None

    df_consolidado = pd.concat(lista_dfs, ignore_index=True)
    log.info(f"Total consolidado: {len(df_consolidado)} registros.")

    for col in COLUNAS_SENSIVEIS:
        if col in df_consolidado.columns:
            df_consolidado = df_consolidado.drop(columns=[col])
            log.info(f"Coluna sensivel removida: {col}")

    os.makedirs(PATH_DESTINO, exist_ok=True)
    nome_saida = f"Lista_Desligados_Consolidada_{data_hoje}.xlsx"
    caminho_final = os.path.join(PATH_DESTINO, nome_saida)
    df_consolidado.to_excel(caminho_final, index=False)
    log.info(f"Arquivo consolidado salvo em: {caminho_final}")

    return caminho_final

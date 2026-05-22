"""
modules/logger_config.py — Configuração do Sistema de Log
=========================================================
Centraliza a configuração do logging para todo o projeto.
Logs gravam em arquivo .log com data/hora — evidências de auditoria SOX.
"""

import logging
import os
import datetime


def configurar_logger():
    os.makedirs("logs", exist_ok=True)
    data_hoje   = datetime.date.today().strftime("%Y-%m-%d")
    caminho_log = f"logs/execucao_{data_hoje}.log"
    formato     = "%(asctime)s [%(levelname)s] %(message)s"

    logging.basicConfig(
        level=logging.INFO,
        format=formato,
        handlers=[
            logging.FileHandler(caminho_log, encoding="utf-8"),
            logging.StreamHandler()
        ]
    )

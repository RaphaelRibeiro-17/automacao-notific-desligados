"""
modules/email_template.py — Template HTML do E-mail de Notificação
===================================================================
Responsabilidade única: montar o HTML e texto simples do e-mail.
Não envia nada — apenas retorna as strings prontas para o email_sender.py.
"""

import datetime
import re

NOME_EQUIPE     = "Segurança da Informação"
EMAIL_CONTATO   = "gia_desligados@carrefour.com"
SIGLA_EQUIPE    = "GIA"

SAUDACAO        = "Prezado(a) Responsável,"
INTRO           = "Esperamos que esteja bem."

INSTRUCAO_PRINCIPAL = (
    "Solicitamos a <strong>revogação / desativação imediata</strong> dos acessos "
    "dos colaboradores listados no arquivo em anexo para o sistema "
    "<strong>{sistema}</strong>."
)

JUSTIFICATIVA = (
    "Esses colaboradores não fazem mais parte do quadro da empresa e, "
    "por requisito de segurança e conformidade, seus acessos devem ser "
    "removidos o mais brevemente possível."
)

ACOES = [
    "Verifique o arquivo Excel em anexo com a lista completa",
    "Realize a revogação dos acessos no sistema <strong>{sistema}</strong>",
    "Em caso de dúvidas ou impedimentos, entre em contato com nossa equipe",
]

RODAPE_AVISO = (
    "Esta é uma mensagem automática. Não responda diretamente a este e-mail. "
    "Para dúvidas, entre em contato pelo e-mail acima."
)

COR_AZUL        = "#0055A4"
COR_VERMELHO    = "#E63312"
COR_FUNDO       = "#F4F6F9"
COR_CARD        = "#FFFFFF"
COR_TEXTO       = "#2C2C2C"
COR_TEXTO_LEVE  = "#666666"
COR_BORDA       = "#E0E4EA"
COR_DESTAQUE_BG = "#EEF4FF"
COR_DESTAQUE_BD = "#C0D4F5"


def gerar_template(sistema, modo_teste=False, destinatario_real=None):
    data_hoje = datetime.date.today().strftime("%d/%m/%Y")
    instrucao = INSTRUCAO_PRINCIPAL.format(sistema=sistema)
    acoes_html = "".join(
        f"""<tr><td style="padding: 6px 0;"><table cellpadding="0" cellspacing="0" border="0"><tr>
          <td style="width:20px; color:{COR_VERMELHO}; font-size:16px; vertical-align:top;">&#8250;</td>
          <td style="color:{COR_TEXTO}; font-size:14px; line-height:1.6;">{a.format(sistema=sistema)}</td>
        </tr></table></td></tr>"""
        for a in ACOES
    )

    banner_teste = ""
    if modo_teste:
        banner_teste = f"""
        <tr><td style="background-color:#FFF3CD; border:1px solid #FFC107; padding:12px 20px; border-radius:6px; margin-bottom:16px;">
          <p style="margin:0; color:#856404; font-size:13px; font-family:Arial,sans-serif;">
            &#9888;&nbsp;<strong>[MODO TESTE]</strong> &mdash;
            Este e-mail seria enviado para: <strong>{destinatario_real}</strong>
          </p></td></tr><tr><td style="height:12px;"></td></tr>"""

    html = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8">
<title>Revogação de Acessos</title></head>
<body style="margin:0; padding:0; background-color:{COR_FUNDO}; font-family:Arial,Helvetica,sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:{COR_FUNDO}; padding: 32px 16px;"><tr><td align="center">
<table width="600" cellpadding="0" cellspacing="0" border="0" style="max-width:600px; background-color:{COR_CARD}; border:1px solid {COR_BORDA}; border-radius:8px; overflow:hidden;">
<tr><td style="background-color:{COR_AZUL}; padding: 28px 32px;">
  <p style="margin:0; color:#FFFFFF; font-size:11px; letter-spacing:2px; text-transform:uppercase;">CARREFOUR BRASIL &nbsp;|&nbsp; {NOME_EQUIPE}</p>
  <p style="margin:8px 0 0 0; color:#FFFFFF; font-size:20px; font-weight:bold;">Revogação de Acessos</p>
  <p style="margin:4px 0 0 0; color:rgba(255,255,255,0.75); font-size:13px;">Colaboradores Desligados &mdash; {data_hoje}</p>
</td></tr>
<tr><td style="padding: 32px 32px 24px 32px;">
<table width="100%" cellpadding="0" cellspacing="0" border="0">
{banner_teste}
<tr><td style="padding-bottom:16px;">
  <p style="margin:0; color:{COR_TEXTO}; font-size:15px;">{SAUDACAO}</p>
  <p style="margin:8px 0 0 0; color:{COR_TEXTO_LEVE}; font-size:14px; line-height:1.6;">{INTRO}</p>
</td></tr>
<tr><td style="padding-bottom:20px;">
  <p style="margin:0; color:{COR_TEXTO}; font-size:14px; line-height:1.7;">{instrucao}</p>
  <p style="margin:10px 0 0 0; color:{COR_TEXTO}; font-size:14px; line-height:1.7;">{JUSTIFICATIVA}</p>
</td></tr>
<tr><td style="background-color:{COR_DESTAQUE_BG}; border:1px solid {COR_DESTAQUE_BD}; border-radius:6px; padding:16px 20px;">
  <p style="margin:0 0 10px 0; color:{COR_AZUL}; font-size:13px; font-weight:bold; text-transform:uppercase; letter-spacing:1px;">O que fazer:</p>
  <table width="100%" cellpadding="0" cellspacing="0" border="0">{acoes_html}</table>
</td></tr>
<tr><td style="height:20px;"></td></tr>
<tr><td style="border-top:1px solid {COR_BORDA}; padding-top:20px;">
  <p style="margin:0; color:{COR_TEXTO}; font-size:14px;">Atenciosamente,</p>
  <p style="margin:4px 0 0 0; color:{COR_AZUL}; font-size:14px; font-weight:bold;">Equipe de {NOME_EQUIPE}</p>
  <p style="margin:2px 0 0 0; color:{COR_TEXTO_LEVE}; font-size:13px;">Carrefour Brasil &mdash; {SIGLA_EQUIPE}</p>
  <p style="margin:4px 0 0 0;"><a href="mailto:{EMAIL_CONTATO}" style="color:{COR_AZUL}; font-size:13px;">{EMAIL_CONTATO}</a></p>
</td></tr>
</table></td></tr>
<tr><td style="background-color:{COR_FUNDO}; border-top:1px solid {COR_BORDA}; padding:16px 32px;">
  <p style="margin:0; color:{COR_TEXTO_LEVE}; font-size:11px; line-height:1.6;">{RODAPE_AVISO}</p>
</td></tr>
</table></td></tr></table></body></html>"""

    acoes_txt = "\n".join(f"  - {re.sub(r'<[^>]+>', '', a.format(sistema=sistema))}" for a in ACOES)
    instrucao_txt = re.sub(r"<[^>]+>", "", instrucao)
    prefixo_teste = f"[MODO TESTE] Este e-mail seria enviado para: {destinatario_real}\n\n" if modo_teste else ""

    texto_simples = (
        f"{prefixo_teste}{SAUDACAO}\n\n{INTRO}\n\n{instrucao_txt}\n\n{JUSTIFICATIVA}\n\n"
        f"O que fazer:\n{acoes_txt}\n\nAtenciosamente,\nEquipe de {NOME_EQUIPE}\n"
        f"Carrefour Brasil - {SIGLA_EQUIPE}\n{EMAIL_CONTATO}\n\n{RODAPE_AVISO}"
    )

    return html, texto_simples

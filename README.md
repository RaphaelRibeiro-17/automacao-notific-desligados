# 🔐 Automação — Notificação de Desligados

> Automação do processo semanal de revogação de acessos de colaboradores desligados — Google Drive API + JIRA Service Management + SMTP.

---

## 📋 Visão Geral

Este projeto automatiza o processo semanal de revogação de acessos:

1. **Etapa 1** — Lê os CSVs de desligados do Google Drive, consolida em um único Excel e remove colunas sensíveis (LGPD)
2. **Etapa 2** — Abre um chamado no JIRA Service Management como evidência de auditoria (SOX)
3. **Etapa 3** — Envia e-mail individual para cada responsável de sistema com o Excel em anexo

---

## 📁 Estrutura do Projeto

```
automacao-notific-desligados/
├── main.py                      ← Orquestrador principal (rode este)
├── requirements.txt             ← Dependências do projeto
├── .env.example                 ← Modelo de variáveis de ambiente
├── .gitignore                   ← Arquivos ignorados pelo Git
│
├── modules/
│   ├── __init__.py
│   ├── config.py                ← Centraliza variáveis de ambiente
│   ├── drive_reader.py          ← Etapa 1: leitura Drive + consolidação Excel
│   ├── jira_client.py           ← Etapa 2: abertura de chamado no JIRA
│   ├── email_sender.py          ← Etapa 3: envio de e-mails via SMTP
│   ├── email_template.py        ← Template HTML do e-mail
│   └── logger_config.py         ← Configuração de logs de auditoria
│
├── tests/
│   ├── __init__.py
│   ├── test_drive.py            ← Testa somente a leitura do Drive
│   ├── test_jira.py             ← Testa somente a integração JIRA
│   └── test_email.py            ← Testa somente o envio de e-mails
│
├── logs/                        ← Logs de execução (gerado automaticamente)
│   └── execucao_YYYY-MM-DD.log  ← Evidência de auditoria por data
│
└── Resultado/                   ← Excel consolidado (gerado automaticamente)
    └── Lista_Desligados_Consolidada_YYYY-MM-DD.xlsx
```

---

## ⚙️ Configuração

### 1. Clone o repositório

```bash
git clone https://github.com/RaphaelRibeiro-17/automacao-notific-desligados.git
cd automacao-notific-desligados
```

### 2. Instale as dependências

```bash
pip install -r requirements.txt
```

### 3. Configure o `.env`

Copie o arquivo de exemplo e preencha com suas credenciais:

```bash
cp .env.example .env
```

Edite o `.env` com suas informações (veja `.env.example` para referência).

### 4. Adicione o `credentials_drive.json`

Coloque o arquivo da Service Account do Google na raiz do projeto.  
> ⚠️ **Nunca commite este arquivo!** Ele já está no `.gitignore`.

---

## 🚀 Como executar

### Processo completo

```bash
python main.py
```

### Testes isolados por etapa

```bash
# Testa somente a leitura do Drive
python tests/test_drive.py

# Testa somente a integração JIRA
python tests/test_jira.py

# Testa somente o envio de e-mails
python tests/test_email.py
```

---

## 🔒 Segurança

- Credenciais **sempre** em variáveis de ambiente (`.env`) — nunca hardcoded
- Arquivo `.env` e `credentials_drive.json` estão no `.gitignore`
- Colunas sensíveis (CPF, RG) removidas antes de qualquer envio (LGPD)
- Logs gravam execução sem expor dados pessoais

---

## 🧪 Modo Teste

Com `MODO_TESTE=true` no `.env`:
- Chamado JIRA é **simulado** (não cria chamado real)
- E-mails são **redirecionados** para o seu endereço (não impacta responsáveis reais)
- Banner amarelo no e-mail indica que é um teste

---

## 📦 Dependências

| Biblioteca | Uso |
|---|---|
| `pandas` | Leitura e consolidação dos CSVs |
| `openpyxl` | Geração do Excel consolidado |
| `python-dotenv` | Carregamento das variáveis de ambiente |
| `google-api-python-client` | Acesso à Google Drive API |
| `google-auth` | Autenticação via Service Account |
| `requests` | Chamadas REST à API do JIRA |

---

## 👤 Autor

**Raphael Ribeiro** — Analista de Segurança da Informação  
Grupo Carrefour Brasil

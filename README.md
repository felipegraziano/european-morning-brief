# 🇪🇺 European Morning Brief

> Análise diária automatizada dos principais acontecimentos da União Europeia.
> Gerado às 06:50 (BRT) · Leitura em 3–5 minutos · Para quem quer entender a Europa.

---

## O que é

O **European Morning Brief** é um sistema que coleta notícias das fontes oficiais da União Europeia, as analisa via OpenAI GPT-4o e entrega um briefing inteligente — não uma lista de notícias, mas uma análise contextualizada com impacto, atores envolvidos e próximos passos.

Cada edição responde:
- **O que aconteceu** — resumo claro do fato
- **Por que isso importa** — impacto político, econômico ou estratégico
- **Quem pode ser afetado** — atores e países relevantes
- **Contexto** — histórico necessário para entender
- **O que observar** — próximos desenvolvimentos prováveis

---

## Fontes oficiais

| Instituição | Feed |
|---|---|
| European Commission | Press Corner RSS |
| European Parliament | Top Stories RSS |
| Council of the EU | Press Releases RSS |
| European Central Bank | Press RSS |

*(NATO, Eurostat, Tribunal de Justiça da UE já preparados no código para ativação futura)*

---

## Pré-requisitos

- Python 3.11+
- Chave de API da OpenAI (GPT-4o recomendado)
- Conexão à internet

---

## Instalação rápida (local)

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/european-morning-brief.git
cd european-morning-brief

# 2. Crie o ambiente virtual
python -m venv .venv
source .venv/bin/activate      # Linux/Mac
.venv\Scripts\activate         # Windows

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Configure as variáveis de ambiente
cp .env.example .env
# Edite .env e insira sua OPENAI_API_KEY

# 5. Inicialize o banco de dados
python run.py --init-db

# 6. Gere o primeiro briefing (modo de teste, sem internet necessária)
python run.py --mock

# 7. Inicie o servidor web
python app.py
# Acesse: http://localhost:5000
```

---

## Gerando o primeiro briefing real

```bash
# Gera com fontes reais das instituições da UE
python run.py

# Forçar regeneração do briefing de hoje
python run.py --force

# Modo teste (notícias de exemplo, sem consumir API da OpenAI de verdade)
python run.py --mock
```

---

## Servidor com agendador automático

```bash
# Inicia Flask + APScheduler (agenda 06:50 BRT automaticamente)
python run.py --server
```

O agendador executa o pipeline todos os dias às **06:50 (America/Sao_Paulo)** e gera o resumo semanal todo domingo às **07:00**.

---

## Estrutura do projeto

```
european-morning-brief/
├── app.py                    # Entrada da aplicação Flask
├── run.py                    # CLI: gerar briefing, iniciar servidor
├── config.py                 # Configurações centralizadas
├── requirements.txt
├── .env.example
├── render.yaml               # Deploy no Render.com
├── Procfile                  # Deploy no Heroku
│
├── src/
│   ├── collector/
│   │   └── rss_collector.py  # Coleta RSS das instituições da UE
│   ├── ai/
│   │   └── openai_processor.py  # Geração do briefing via OpenAI
│   ├── processor/
│   │   ├── pipeline.py       # Orquestração do pipeline completo
│   │   ├── scheduler.py      # APScheduler (execução automática)
│   │   ├── mailer.py         # Envio por e-mail (opcional)
│   │   └── weekly.py         # Resumo semanal automático
│   ├── database/
│   │   └── db.py             # SQLite: leitura e escrita
│   └── web/
│       └── routes.py         # Rotas Flask
│
├── templates/
│   ├── base.html             # Layout base
│   ├── index.html            # Página principal
│   ├── history.html          # Histórico de edições
│   ├── stats.html            # Estatísticas de temas
│   ├── search.html           # Busca em briefings
│   └── 404.html
│
├── static/
│   ├── css/main.css          # Design system completo
│   └── js/main.js            # Interatividade (dark mode, etc.)
│
└── instance/
    └── briefings.db          # SQLite (gerado automaticamente)
```

---

## Variáveis de ambiente

| Variável | Obrigatória | Padrão | Descrição |
|---|---|---|---|
| `OPENAI_API_KEY` | ✅ | — | Chave da OpenAI |
| `SECRET_KEY` | — | gerada | Chave secreta Flask |
| `OPENAI_MODEL` | — | `gpt-4o` | Modelo usado |
| `BRIEFING_HOUR` | — | `6` | Hora de execução (BRT) |
| `BRIEFING_MINUTE` | — | `50` | Minuto de execução |
| `DATABASE_PATH` | — | `instance/briefings.db` | Caminho do SQLite |
| `MAIL_ENABLED` | — | `false` | Ativar envio por e-mail |
| `MAIL_SERVER` | — | — | Servidor SMTP |
| `MAIL_USERNAME` | — | — | Usuário SMTP |
| `MAIL_PASSWORD` | — | — | Senha de app SMTP |
| `MAIL_RECIPIENTS` | — | — | E-mails separados por vírgula |

---

## Deploy gratuito — Render.com

1. Faça fork deste repositório no GitHub
2. Acesse [render.com](https://render.com) e crie uma conta gratuita
3. Clique em **New → Blueprint** e aponte para seu repositório
4. O `render.yaml` configura automaticamente:
   - Web service (servidor Flask)
   - Cron Job (execução diária às 06:50 BRT = 09:50 UTC)
5. Configure a variável `OPENAI_API_KEY` no painel do Render
6. Deploy! O briefing será gerado automaticamente todos os dias.

> **Nota:** No plano gratuito do Render, o servidor "dorme" após inatividade. O Cron Job acorda automaticamente para gerar o briefing.

---

## Deploy em VPS (Ubuntu/Debian)

```bash
# 1. Instale dependências
sudo apt update && sudo apt install python3.11 python3.11-venv python3-pip nginx -y

# 2. Clone e configure
git clone https://github.com/seu-usuario/european-morning-brief.git /opt/emb
cd /opt/emb
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env && nano .env  # Configure OPENAI_API_KEY

# 3. Inicialize e teste
python run.py --init-db
python run.py --mock

# 4. Crie serviço systemd
sudo tee /etc/systemd/system/emb.service << 'EOF'
[Unit]
Description=European Morning Brief
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/emb
Environment="PATH=/opt/emb/.venv/bin"
ExecStart=/opt/emb/.venv/bin/python run.py --server
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl enable emb && sudo systemctl start emb

# 5. Configure nginx como proxy reverso
sudo tee /etc/nginx/sites-available/emb << 'EOF'
server {
    listen 80;
    server_name seu-dominio.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
EOF

sudo ln -s /etc/nginx/sites-available/emb /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

---

## API endpoints

| Método | Rota | Descrição |
|---|---|---|
| GET | `/api/latest` | Briefing mais recente em JSON |
| GET | `/api/briefing/<data>` | Briefing por data (YYYY-MM-DD) |
| GET | `/api/history?limit=30` | Lista de briefings |
| GET | `/api/topics` | Estatísticas de temas |
| POST | `/api/generate` | Gerar manualmente (requer `X-API-Key`) |

---

## Custo estimado (OpenAI)

| Uso | Custo mensal estimado |
|---|---|
| GPT-4o, 1 briefing/dia, ~5k tokens | ~$3–6 USD/mês |
| GPT-4o-mini (opção econômica) | ~$0.30–0.60 USD/mês |
| GPT-3.5-turbo (mínimo) | ~$0.10 USD/mês |

Para trocar o modelo, edite `OPENAI_MODEL` no `.env`.

---

## Funcionalidades implementadas

- ✅ Coleta automática de RSS das 4 instituições principais da UE
- ✅ Análise e geração via OpenAI GPT-4o
- ✅ Deduplicação e filtragem de ruído administrativo
- ✅ Interface web mobile-first com design limpo
- ✅ Modo escuro / claro
- ✅ Histórico de todas as edições
- ✅ Busca em briefings anteriores
- ✅ Painel de estatísticas por tema
- ✅ Agendador automático (06:50 BRT)
- ✅ Resumo semanal automático (domingos)
- ✅ Envio opcional por e-mail
- ✅ API JSON para integração externa
- ✅ Deploy pronto para Render.com e VPS

---

## Licença

MIT — use livremente para fins educacionais e pessoais.

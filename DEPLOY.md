# Deploy — Vercel + Fly.io + Upstash

Stack 100% grátis. Estimativa: ~30 min.

## 1. Upstash (Redis)

1. Criar conta em https://upstash.com (login com GitHub).
2. **Create Database** → escolher região `eu-west-1` (Irlanda) → free tier.
3. No painel da BD, copiar a `UPSTASH_REDIS_URL` no formato:
   ```
   rediss://default:<password>@<host>.upstash.io:6379
   ```
   (Atenção: `rediss://` com dois `s`, é TLS.)

## 2. Fly.io (Backend FastAPI)

### Instalar CLI
```bash
curl -L https://fly.io/install.sh | sh
fly auth signup    # ou fly auth login
```

### Lançar app
A partir de `backend/`:
```bash
cd backend
fly launch --no-deploy --copy-config --name projetocarros-backend --region mad
```
- Quando perguntar para criar Postgres/Redis: **No** (usamos Upstash).
- Mantém o `fly.toml` que já existe.

### Definir secrets
```bash
fly secrets set \
  REDIS_URL="rediss://default:XXX@XXX.upstash.io:6379" \
  CORS_ORIGIN_REGEX="https://.*\.vercel\.app|https://projetocarros-.*\.vercel\.app"
```
> O regex permite a URL final do Vercel + qualquer preview deploy. Depois de teres domínio definitivo, troca por `CORS_ORIGINS="https://teu-dominio.com"`.

### Deploy
```bash
fly deploy
```

Verifica:
```bash
curl https://projetocarros-backend.fly.dev/health
# {"status":"ok"}
```

## 3. Vercel (Frontend Next.js)

### Via dashboard (mais fácil)
1. Push do repo para GitHub.
2. https://vercel.com/new → importa o repo.
3. **Root Directory**: `frontend`
4. Framework: Next.js (auto-detetado)
5. **Environment Variables**:
   - `NEXT_PUBLIC_API_URL` = `https://projetocarros-backend.fly.dev`
6. Deploy.

### Via CLI (alternativa)
```bash
cd frontend
npx vercel
npx vercel env add NEXT_PUBLIC_API_URL production
# colar: https://projetocarros-backend.fly.dev
npx vercel --prod
```

## 4. Apertar CORS (depois do primeiro deploy)

Quando souberes a URL final do Vercel (ex.: `projetocarros.vercel.app`):
```bash
fly secrets set CORS_ORIGINS="https://projetocarros.vercel.app"
fly secrets unset CORS_ORIGIN_REGEX
```

## Limites do free tier (mantém o olho)

| Serviço | Limite grátis | O que fazer se rebentar |
|---|---|---|
| **Fly.io** | 3 VMs partilhadas, ~160h/mês | `auto_stop_machines` já liga/desliga sozinho |
| **Upstash** | 10k comandos/dia, 256MB | TTL de 30min do cache já ajuda |
| **Vercel** | 100GB bandwidth/mês | Usar `next/image` (já está) |

## Troubleshooting

- **CORS bloqueado**: verifica `fly logs`, confirma que `CORS_ORIGINS` ou `CORS_ORIGIN_REGEX` cobre o domínio do browser.
- **Backend dorme no primeiro request**: normal com `auto_stop_machines`. Primeiro pedido demora ~2s, restantes são instantâneos.
- **Redis connection refused**: confirma que copiaste o URL com `rediss://` (TLS).
- **Build falha no Fly**: ver `fly logs` ou correr `docker build ./backend` localmente para reproduzir.

# NOVA CLOUD
Cloud API gateway and Android client starter.

## Deploy
1. Render -> New -> Blueprint -> select this repository -> Apply.
2. Render creates NOVA_API_KEY. Keep it private.
3. Add MODEL_BASE_URL and MODEL_API_KEY only when you have an OpenAI-compatible cloud inference provider.
4. Check /health.

## Important
Render free hosts this API gateway; it does not provide a GPU to run Gemma 3 1B. PocketPal's phone-local endpoint is not automatically reachable by Render. Without MODEL_BASE_URL, chat returns HTTP 503 instead of pretending inference works.

## API
POST /v1/chat/completions with Authorization: Bearer YOUR_KEY.

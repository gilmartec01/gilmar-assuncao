# Vídeos SunSafe para painel de LED

Vídeos de 10 segundos em 768×1154 (MP4/H.264, 30 fps, sem áudio). O layout e a moldura são os mesmos em todos; só o produto muda.

## Como trocar os produtos

1. Coloque as fotos em `produtos/` (o ideal é PNG com fundo transparente; JPG também funciona e vira um cartão com borda laranja).
2. Edite `produtos.json`: `nome`, `descricao`, `preco`, `preco_de` (opcional, aparece riscado), `prefixo_preco` (opcional, ex: "a partir de"), `categoria` (etiqueta laranja do topo), `imagem` e `cta`.
3. Gere os vídeos:

```bash
python3 gerar_videos.py              # todos
python3 gerar_videos.py produto2     # só um
python3 gerar_videos.py --previa     # só imagens de prévia
```

Os arquivos saem em `saida/`.

## Roteiro (igual nos 3)

| Tempo | O que acontece |
|---|---|
| 0–0,5s | Faixa laranja diagonal abre a tela |
| 0,3–1,2s | Etiqueta e produto entram com zoom |
| 1–2s | Nome e frase do produto sobem |
| 2,3s e 6s | Reflexo de brilho passa sobre o produto |
| 3,6s | Selo de preço "explode" e fica pulsando |
| 7,1s | Frase dá lugar à barra "Chame no WhatsApp", com a seta apontando para o telefone |
| 9,5–10s | Faixa laranja fecha a tela (o loop no painel fica contínuo) |

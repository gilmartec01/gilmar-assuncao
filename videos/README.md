# Anúncios SunSafe para painel de LED

Vídeos de 10 segundos em 768×1154 (MP4/H.264, 30 fps, sem áudio). Todos usam o mesmo layout: a moldura, as transições em faixa laranja diagonal, as etiquetas, os títulos e a barra de chamada. Só mudam as fotos, os vídeos e os textos.

## Anúncio 1: limpeza de placas solares (`saida/anuncio1_limpeza_placas.mp4`)

| Tempo | Cena |
|---|---|
| 0–2,5s | **ANTES**: placa suja com zoom lento. "PLACA SUJA? / Sujeira reduz a geração de energia" |
| 2,5–5s | **NOSSO SERVIÇO**: vídeo do equipamento limpando. "LIMPEZA PROFISSIONAL / Equipamento especializado" |
| 5–7,3s | **ANTES → DEPOIS**: divisória passa e revela a placa limpa, com brilhos. "PLACA LIMPA / Mais energia, mais economia" |
| 7,3–10s | Sistema inteiro limpo. "LIMPEZA DE PLACAS SOLARES" e a barra "PEÇA SEU ORÇAMENTO ▼" apontando para o telefone |

A faixa laranja abre o vídeo em 0s e fecha em 10s, para o loop no painel ficar contínuo.

## Anúncio 2: câmera com IA (`saida/anuncio2_camera_ia.mp4`)

Os dois vídeos originais (cerca de 23s no total) foram condensados em 10s:

| Tempo | Cena | Trecho usado |
|---|---|---|
| 0–2,3s | **NOVIDADE**: robô da SunSafe. "CÂMERA COM IA / Segurança inteligente SunSafe" | parte 1, 0–2,6s |
| 2,3–5,5s | **CÂMERA COM IA**: as duas câmeras, sem o título original. "ELA TRABALHA ENQUANTO VOCÊ DORME" na linha entre elas | parte 2, 1–5,8s (cerca de 1,4× mais rápido) |
| 5,5–7,3s | Robô e apresentador. "MONITORAMENTO INTELIGENTE / Tecnologia que protege" | parte 2, 7,3–9,6s |
| 7,3–10s | Robô final, sem a tarja branca. "INTELIGÊNCIA QUE IMPORTA" e a barra "PEÇA SEU ORÇAMENTO ▼" | parte 2, 10–12,9s |

## Anúncio 3: mobilidade elétrica SunMobi (`saida/anuncio3_mobilidade.mp4`)

| Tempo | Cena |
|---|---|
| 0–2s | **SUNMOBI MOTORS**: scooter prata no showroom, com o painel SunMobi ao fundo. "MOBILIDADE ELÉTRICA / Mais liberdade e economia" |
| 2–4,6s | **SCOOTERS E MOTOS**: cortes rápidos (scooter retrô, chopper, scooter branca). "100% ELÉTRICAS / Silenciosas e econômicas" |
| 4,6–7s | **PRONTA ENTREGA**: os 4 triciclos em cortes rápidos (recortados do anúncio dos triciclos). "TRICICLOS ELÉTRICOS / Diversão garantida" |
| 7–10s | **SUNMOBI**: scooter retrô de frente. "VENHA ESCOLHER O SEU EM MIRASSOL" e a barra "CHAME NO WHATSAPP ▼" |

## Como fazer os próximos anúncios

1. Coloque as fotos e os vídeos em `midia/`.
2. Em `anuncios.json`, copie o bloco do anúncio 1, troque o `id`, as mídias e os textos. As durações das cenas (`dur`) devem somar 10.
   - Tipos de cena: `foto`, `video`, `antes_depois` e `galeria` (várias fotos em `midias`, em cortes rápidos com flash).
   - `etiqueta` e `cor_etiqueta` (`laranja`, `vermelho`, `verde`), `titulo`, `subtitulo`, `cta` (barra laranja de chamada).
   - `foco_y` (0 = topo, 1 = base): qual parte da foto aparece. `zoom`: [início, fim].
   - `brilhos`: lista de [x, y, segundo] com estrelas de brilho.
   - Vídeo: `trecho` [início, fim] em segundos do vídeo original. `recorte` [x0, y0, x1, y1] em frações (0–1), para usar só parte da imagem (ex: tirar tarjas e textos do vídeo original). O trecho é acelerado ou desacelerado para caber na duração da cena.
   - `escurecer: false` deixa o vídeo sem a sombra escura embaixo. `centro_titulo_y` põe o título numa altura específica, com uma tarja escura atrás.
3. Gere os vídeos:

```bash
python3 gerar_videos.py                            # todos
python3 gerar_videos.py anuncio1_limpeza_placas    # só um
python3 gerar_videos.py --previa                   # só imagens de prévia
```

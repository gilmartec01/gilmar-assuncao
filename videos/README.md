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

## Como fazer os próximos anúncios

1. Coloque as fotos e os vídeos em `midia/`.
2. Em `anuncios.json`, copie o bloco do anúncio 1, troque o `id`, as mídias e os textos. As durações das cenas (`dur`) devem somar 10.
   - Tipos de cena: `foto`, `video` e `antes_depois`.
   - `etiqueta` e `cor_etiqueta` (`laranja`, `vermelho`, `verde`), `titulo`, `subtitulo`, `cta` (barra laranja de chamada).
   - `foco_y` (0 = topo, 1 = base): qual parte da foto aparece. `zoom`: [início, fim].
   - `brilhos`: lista de [x, y, segundo] com estrelas de brilho.
3. Gere os vídeos:

```bash
python3 gerar_videos.py                            # todos
python3 gerar_videos.py anuncio1_limpeza_placas    # só um
python3 gerar_videos.py --previa                   # só imagens de prévia
```

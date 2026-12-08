# Comercial SunSafe 30 s (final Globo DAI)

Arquivo: `SUNSAFE_30s_GloboDAI_1920x1080.mp4` (83 MB). O original `IMG_9531.mov` não foi alterado; a cópia de trabalho fica em `original/` (fora do Git).

## Formato conferido no arquivo final (padrão Globo DAI)

| Item | Pedido pela Globo DAI | Arquivo final |
|---|---|---|
| Secundagem | 30 s | 30,000 s exatos (900 quadros) |
| Dimensões | 1920x1080 | 1920x1080, progressivo |
| Formato | .mp4 | MP4, H.264 High, cerca de 22 Mbps |
| Claquete | sem | sem claquete: começa direto no gancho e termina na tela final |
| Áudio | não especificado | AAC 48 kHz estéreo, -23,0 LUFS, pico -5,2 dBTP |
| Quadros por segundo | não especificado | 30 fps (o original foi gravado em 30 fps; a 29,97 fps não dá para fechar 30,0 s exatos) |

## Tempos de cada parte

| Tempo no comercial | O que aparece |
|---|---|
| 0,00–3,00 | Gancho: círculo laranja pulsando e "Sua empresa já tem uma IA trabalhando?" digitada de forma pausada (18 toques, 2 letras por toque, respiro entre palavras), com tom de "ligando" no início, som de tecla mecânica sintetizado e duas notas de confirmação no fim |
| 3,00–25,99 | Vídeo com a fala (sem legenda, a pedido). Até 20,3 s a imagem foi clareada (curva de tons médios); a tela do Jarvis ficou como no original |
| 6,65–9,90 | Sexta-Feira (câmeras): o rosto nasce do "bonequinho" vermelho do telão, cresce à direita, o scanner passa e ele some |
| 11,99–14,00 | Karen (usinas): nasce do bonequinho laranja e cresce à esquerda |
| 15,05–18,65 | Aurora (atendimento): nasce do bonequinho azul e cresce à direita |
| 18,83–22,35 | Diagrama abaixo do rosto: Sexta-Feira (esquerda), Aurora (direita) e Karen (embaixo) ligadas por linhas laranjas ao Jarvis, que entra no centro em 20,56, junto com a fala. Sem texto |
| 25,99–30,00 | Tela final branca: logo SunSafe, WhatsApp (17) 99140-4040 e www.sunsafe.com.br. A música de fundo do próprio vídeo continua (12 dB mais alta), com o último compasso repetido para completar os 4 s, e some no fim |

As fotos das IAs estão em `midia/`. A moldura e o scanner são desenhados por `holograma.py`.

## Fala (Whisper, tempos no original) e cortes

A fala vai de 0,66 s a 25,2 s do original. Para caber em 23 s entre o gancho e a tela final, cortei 1,9 s de pausas, sem acelerar nada:

| Pausa cortada (original) | Depois de |
|---|---|
| 4,60–5,00 | "...nos seus processos?" |
| 9,78–10,08 | "...quando uma para." |
| 12,22–12,52 | "...usinas fotovoltaicas," |
| 17,27–17,57 | "...atendimento humano." |
| 19,20–19,45 | "...por um cara só," |
| 20,55–20,90 | "...o nosso Jarvis." |

Também saíram o silêncio inicial (0–0,55 s) e o trecho sem fala depois de 25,45 s.

Legendas, já corrigidas: "E se a inteligência artificial / pudesse ajudar você nos seus processos? / Essa aqui cuida de toda a parte de câmeras / da empresa e nos avisa quando uma para. / Essa cuida das usinas fotovoltaicas, / e a queridinha, a nossa Call Center, / que cuida de todo o atendimento humano. / Tudo isso conectado por um cara só: / o nosso Jarvis. / E aí, como eu posso ajudar / a sua empresa a destravar na IA?"

## O que você precisa conferir

1. **Animação dos rostos**: conferi em quadros parados; assista para ver o movimento de entrada, o scanner e a saída.
2. **Aurora**: no tamanho final ela ainda cobre boa parte do bonequinho azul, mas agora nasce dele.
3. **Sem legenda**: desligada a pedido. Para religar, `LEGENDAS_ON = True` em `editar.py`.
4. **Jarvis**: diagrama novo com as quatro fotos, abaixo do seu rosto; confira no vídeo se cobre as mãos em algum momento.
5. **Som**: escute o teclado do gancho e a música da tela final. A música é a do fundo do seu vídeo, amplificada e com 1 compasso repetido; confira se a emenda (por volta de 28,6 s) soa natural e se a emissora aceita essa música (direitos autorais).
9. **Clareamento**: confira o tom de pele e se o telão não ficou lavado.
6. **Cortes de pausa**: seis cortes secos na imagem.
7. **Com a emissora**: o arquivo segue as 4 exigências da Globo DAI. Se pedirem algo além (29,97 fps, loudness diferente de -23 LUFS, limite de tamanho), é só ajustar e gerar de novo. Confirme também se há restrição aos nomes "Jarvis" e "Sexta-Feira" (personagens da Marvel).
8. **Drive**: voltar o `IMG_9531.mov` para "Restrito".

## Prévias

Em `previas/`: gancho, Sexta-Feira, Jarvis, tela final, Karen e Aurora, além dos três quadros de proposta.

## Para refazer

Edite os textos no topo de `editar.py` (nomes, WhatsApp, site) e rode `python3 editar.py` dentro desta pasta, com o original em `original/IMG_9531.mov`. Leva cerca de 3 minutos.

## Versão para telão (sem áudio)

Arquivo: `SUNSAFE_30s_TELAO_1920x1080.mp4` (30,000 s, 1920x1080, 30 fps). Gerado com `MODO=telao python3 editar.py`.

- **Legenda animada** (`legenda_telao.py`): frases curtas de 2 a 5 palavras, em caixa alta, fonte Inter Black de até 92 px, sobre uma faixa escura translúcida, dentro da área segura.
- **Acompanha a fala**: a frase inteira aparece de uma vez, para dar tempo de ler; cada palavra "pula" e acende no instante em que é falada (tempos do Whisper), com um sublinhado na palavra atual e uma barra laranja de progresso da frase.
- **Destaques em laranja com brilho**: inteligência artificial, processos, câmeras, avisa, usinas fotovoltaicas, queridinha, atendimento humano, conectado, Jarvis, empresa. **DESTRAVAR** e **IA** saem maiores e com brilho mais forte.
- Os retratos das IAs e o diagrama do Jarvis sobem um pouco nessa versão, para não encostar na legenda.
- O áudio continua no arquivo, mas o vídeo foi pensado para funcionar sem som.

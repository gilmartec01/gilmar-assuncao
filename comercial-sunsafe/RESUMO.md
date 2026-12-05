# Comercial SunSafe 30 s (v3)

Arquivo: `comercial_30s_v3.mp4` (cerca de 70 MB). O original `IMG_9531.mov` não foi alterado; a cópia de trabalho fica em `original/` (fora do Git).

## Formato conferido no arquivo final

| Item | Valor |
|---|---|
| Vídeo | 1920x1080, 29,97 fps, progressivo, H.264 High, cerca de 18,6 Mbps, BT.709 |
| Áudio | AAC 48 kHz estéreo, 320 kbps |
| Duração | 899 quadros = 29,997 s |
| Loudness | -23,0 LUFS integrado, pico -5,9 dBTP |

## Tempos de cada parte

| Tempo no comercial | O que aparece |
|---|---|
| 0,00–3,00 | Gancho: círculo laranja pulsando e "Sua empresa já tem uma IA trabalhando?" letra por letra |
| 3,00–25,99 | Vídeo com a fala e as legendas |
| 7,45–11,80 | Cartão com ícone animado de câmera "Sexta-Feira: monitora suas câmeras 24h e avisa na hora se uma parar" |
| 11,99–13,97 | Cartão com ícone animado de painel solar "Aurora: acompanha a geração das usinas solares" |
| 14,20–18,70 | Cartão com ícone animado de fone "Call Center: atende seus clientes a qualquer hora" |
| 18,83–22,35 | Os três nomes ligados por linhas laranjas; "JARVIS" entra em 20,56, junto com a fala |
| 25,99–30,00 | Tela final branca: logo SunSafe, WhatsApp (17) 99140-4040 e www.sunsafe.com.br |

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

1. **WhatsApp e site**: a v2 mostra (17) 99140-4040 e www.sunsafe.com.br. Confira se o número e o endereço estão certos na tela.
2. **Nome da IA do atendimento**: usei "Call Center", que é o que o Whisper ouviu em "a nossa ...". Se o apelido for outro, me diga.
3. **"Usinas fotovoltaicas"**: nesse trecho o Whisper entendeu errado; a legenda segue o texto que você mandou.
4. **Sem trilha**: o gancho (3 s) e a tela final (4 s) estão em silêncio. Vale pôr uma trilha ou um efeito sonoro; não adicionei nada por conta própria.
5. **Cortes de pausa**: são seis cortes secos na imagem. Assista para ver se algum salto incomoda.
6. **Jarvis**: o diagrama escurece o vídeo e cobre o seu rosto por cerca de 3,5 s. Se preferir, movo para um canto.
7. **Nomes na tela de fundo**: o telão mostra "Smart Sentry" e "SolarWatch", diferentes de "Sexta-Feira" e "Aurora" dos cartões.
8. **Com a emissora**: confirmar -23 LUFS, se aceitam 899 quadros (29,997 s) ou pedem 900 (30;00 em timecode), se querem progressivo ou entrelaçado, se MP4/H.264 serve, e se há restrição aos nomes "Jarvis" e "Sexta-Feira" (personagens da Marvel).
9. **Vídeo horizontal**: o original já é 1920x1080, então não foi preciso o fundo desfocado.
10. **Drive**: o arquivo ficou como "qualquer pessoa com o link"; pode voltar para "Restrito".

## Prévias

Em `previas/`: `previa_1_gancho.png`, `previa_2_cartao.png`, `previa_3_jarvis.png`, `previa_4_tela_final.png`, `previa_5_legenda.png`.

## Para refazer

Edite os textos no topo de `editar.py` (nomes, WhatsApp, site) e rode `python3 editar.py` dentro desta pasta, com o original em `original/IMG_9531.mov`. Leva cerca de 1 minuto.

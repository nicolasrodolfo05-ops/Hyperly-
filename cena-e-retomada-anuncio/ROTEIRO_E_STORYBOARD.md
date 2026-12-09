# Cena e Retomada · Anúncio Reels (v2, mais dinâmica)

**Arquivo final:** `Cena_e_Retomada_Reels_v2_1080x1920.mp4`
MP4 9:16 · 1080 × 1920 · H.264 High · 30 fps (renderizado a 60 quadros/s e mesclado, para ter motion blur) · AAC 48 kHz, 192 kbps · 25,0 s · −14,0 LUFS, pico −1,1 dBTP

## O que mudou em relação à v1
- **Ritmo:** a locução agora é contínua e conversada, sem pausas travadas. A narradora também fala as respostas em inglês ("Yes, I am!", "I’m free on Saturday!").
- **Voz:** mais jovem e brilhante. É uma mistura de 75% `pf_dora` com 25% `af_bella` (Kokoro), falando 6% mais rápido e com o tom 1,2 semitom acima, preservando os formantes para soar natural. Também tem EQ de presença, compressão e de-esser.
- **Movimento:** câmera sempre viva (zoom lento + leve deriva) e um "punch" de zoom em cada entrada de cena. A pergunta e as respostas viram balões de conversa que entram com efeito de mola, e as palavras sobem uma a uma. O "Como você responderia?" ganhou um balão de "digitando…". O calendário cai quicando, com os dias em cascata, e na troca para sábado o destaque desliza e solta faíscas. "Friday" vira "weekend" num giro tipo letreiro.
- **Transições:** uma diagonal vermelha da marca leva para a oferta, e um círculo se abre a partir do preço para o CTA.
- **Oferta:** cartões deslizando, ponto "ao vivo" pulsando, preço entrando com pop e um brilho que passa por cima.
- **CTA:** "TURMA" é digitado letra a letra, com cursor. Um avião de papel voa até o "Direct", a logo entra girando e a seta para baixo quica apontando o botão "Enviar mensagem".
- **Fundo:** brilhos que se movem devagar, grade de pontos subindo, estrelinhas (✦ da logo) piscando e a faixa vermelha ondulando.
- **Trilha nova:** original, 112 BPM, pop leve e alegre com marimba, palmas, baixo e acordes no contratempo. Ela começa abafada no gancho e "abre" na primeira cena, tem um riser antes da oferta e uma pausa antes do CTA. Termina com uma batida final.
- **Efeitos sincronizados:** pops nos balões, whooshes nas transições, sino no sábado, brilho no preço, cliques da digitação, avião e "tchan" da logo. Todos em volume baixo, para não exagerar.

---

## Storyboard (tempos em segundos)

| Tempo | Tela | Movimento | Locução (entra em) | Som |
|---|---|---|---|---|
| **0,00–2,95 · Gancho** | Balão branco "Are you free / on **Friday**?" (86 px, x 110), já visível no 1º quadro. Abaixo: "Como você responderia?" (46 px) e o balão "…" digitando a partir de 1,45 | Marca-texto passa no "Friday" (0,25 s). Balão flutuando leve, câmera viva | 0,08 "Are you free on Friday?" · 1,40 "Como você responderia?" | Toque + pop na abertura. A trilha começa abafada |
| **2,95–6,35 · ① A cena** | Calendário de 1 a 7 de fev/27, com destaque na SEX 5. Etiqueta "① Uma situação do dia a dia". O balão sobe | Balão sobe com mola, o calendário cai quicando, os dias entram em cascata | 3,10 "A aula começa assim: com uma situação do dia a dia." | Whoosh, a trilha "abre", pancada leve e clique |
| **6,35–10,00 · ② A prática** | Etiqueta "② Prática com a professora". Balão vermelho "Yes, I am!" a partir de 7,70 (2,2 s na tela) | Pop com mola, palavras sobem uma a uma | 6,35 "Aí você treina a resposta com a professora:" · 8,90 "Yes, I am!" | Pop |
| **10,00–14,55 · ③ A retomada** | Etiqueta "③ Em outra aula". "on Friday?" gira para "this **weekend**?". O destaque desliza para o SÁB 6, com faíscas. Em 11,90: "I’m free on / **Saturday**!" (2,7 s na tela) | Mesmo layout da cena ①, para a conexão ficar evidente | 10,05 "E, em outra aula, você usa isso numa situação nova:" · 13,35 "I’m free on Saturday!" | Sino duplo + brilho no sábado, pops |
| **14,55–19,95 · A oferta** | Fundo marfim: "● Inglês on-line ao vivo", cartão "Turma de 3 a 4 alunos", cartão "8 aulas em 4 semanas", pílula vermelha "R$ 219 por aluno" (preço + duração na tela por ~3 s) | Diagonal vermelha, palavras sobem, cartões deslizam, o preço dá um pop e recebe um brilho | 14,95 "Inglês ao vivo, em turmas de até quatro pessoas. São oito aulas em quatro semanas." | Riser + whoosh, swishes, pop e brilho |
| **19,95–25,00 · CTA** | "Mande [TURMA] / no Direct" (70 px) · "Início previsto para fevereiro" · logo (176 px, espaço reservado) · "Cena e Retomada" · seta para baixo | Círculo se abre, avião de papel voa, TURMA é digitado, a logo entra girando, a seta quica | 20,25 "Quer saber os horários de fevereiro? Manda TURMA no Direct!" | Pausa na batida, whoosh, avião, cliques, "tchan" e batida final em 24,0 |

Há uma faixa de apoio por vez e não há legenda queimada. O vídeo se entende com o som desligado, e o conteúdo fica todo entre x 110–930 e y 320–1150 (fora dos 14% superiores e dos 35% inferiores).

---

## Locução para regravar com a Stefani
Grave cada trecho em um arquivo (48 kHz, mono) com o nome abaixo, salve em `projeto/audio/` e rode `node render.js`. Esse comando refaz a mix e o vídeo.

| Arquivo | Entra em | Fala |
|---|---|---|
| voz_a1.wav | 0,08 | Are you free on Friday? |
| voz_a2.wav | 1,40 | Como você responderia? |
| voz_b1.wav | 3,10 | A aula começa assim: com uma situação do dia a dia. |
| voz_c1.wav | 6,35 | Aí você treina a resposta com a professora: |
| voz_c2.wav | 8,90 | Yes, I am! |
| voz_d1.wav | 10,05 | E, em outra aula, você usa isso numa situação nova: |
| voz_d2.wav | 13,35 | I’m free on Saturday! |
| voz_e1.wav | 14,95 | Inglês ao vivo, em turmas de até quatro pessoas. São oito aulas em quatro semanas. |
| voz_f1.wav | 20,25 | Quer saber os horários de fevereiro? Manda TURMA no Direct! |

---

## Texto do anúncio (Meta Ads)
- **Texto principal:** Inglês on-line ao vivo em turmas de 3 a 4 alunos. São 8 aulas em 4 semanas por R$ 219 por aluno. Início previsto para fevereiro de 2027. Mande TURMA no Direct para saber os horários.
- **Título:** Inglês ao vivo em turma pequena
- **Destino:** Instagram Direct · botão "Enviar mensagem"
- **Mensagem sugerida:** Oi! Quero saber os horários da turma de inglês de fevereiro.

## Projeto editável (`projeto/`)
- `index.html`: toda a animação. Os textos são camadas editáveis e os tempos ficam no objeto `T`. Abra com `?play` para tocar ou `?t=12.4` para ver um quadro.
- `audio_mix.py`: trilha, efeitos e mixagem (tudo sintetizado, sem samples de terceiros). Os efeitos seguem os tempos de `index.html` automaticamente.
- `tts_locucao.py`: gera a locução (Kokoro, offline). `render.js` gera o MP4 final.
- `assets/logo_placeholder.png`: troque pela logo original em alta resolução.
- `audio/`: voz, trilha e efeitos separados, para remontar no CapCut se preferir.

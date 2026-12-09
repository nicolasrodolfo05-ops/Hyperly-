# Cena e Retomada · Anúncio Reels 24 s

**Arquivo final:** `Cena_e_Retomada_Reels_24s_1080x1920.mp4`
MP4 9:16 · 1080 × 1920 · H.264 High · 30 fps (720 quadros) · AAC 48 kHz, 192 kbps · 24,0 s · −14,6 LUFS, pico −1,2 dBTP

**Objetivo:** gerar mensagens no Direct de adultos interessados nos horários da primeira turma.
**Ideia:** o público já cai dentro de uma atividade no primeiro quadro: "Are you free on Friday?". A edição mostra o método em 3 momentos: (1) situação do dia a dia, (2) prática com a professora, (3) retomada em outra aula.

---

## Identidade usada
- Paleta do perfil: azul-marinho `#0B1A40` / `#102657`, vermelho da marca `#D7192A` (destaque em texto sobre o azul: `#FF4D5A`), marfim `#F6F3EB` (cartela da oferta).
- Fonte: DM Sans (regular 400 e semibold 600). Inglês com 86 px, apoios com 46 px, preço e CTA com 70 px.
- Faixa curva vermelha na parte de baixo, como nos posts do perfil. Ela é só decorativa e fica na área que a interface do Reels cobre.
- Sem pessoas, rostos, avatares, imagens de banco, telas de app ou 3D.

## Área segura (base 1080 × 1920)
Conteúdo principal entre x 110–930 e y 320–1150. Nada importante nos 14% superiores (y < 269) nem nos 35% inferiores (y > 1248). Conferido quadro a quadro com a área segura sobreposta.

---

## Storyboard

| Tempo | Tela (texto exato · posição) | Animação | Locução (início) | Som |
|---|---|---|---|---|
| **0,00–2,40 · Gancho** | "Are you free / on **Friday**?" (86 px, x 110, y 700). "Friday" em vermelho com sublinhado. Abaixo: "Como você responderia?" (46 px, y 930) e uma barrinha de "pense" | Já aparece completo no 1º quadro. O sublinhado entra em 0,20 s. A barra enche de 1,45 a 2,35 s (tempo para pensar) | 0,12 s · "Are you free on Friday?" | Toque (sino Lá6) em 0,00 s. Trilha começa junto, sem introdução |
| **2,40–5,70 · A cena** | Calendário (seg 1 → dom 7, sexta 5 em destaque) em y 330. Etapa "① Uma situação do dia a dia" (46 px, y 516). Pergunta sobe para y 616 | Pergunta sobe 84 px em 220 ms. Calendário e etapa entram em 180 ms (fade + 26 px) | 2,52 s · "A aula começa com uma situação do dia a dia." | — |
| **5,70–9,80 · A prática** | Etapa "② Prática com a professora". Régua vermelha + "Yes, I am." (86 px, x 110, y 892) | Resposta entra em 6,08 s e fica 3,7 s na tela | 5,80 s · "Você ensaia a resposta com a professora." | — |
| **9,80–14,60 · A retomada** | Etapa "③ Em outra aula". 2ª linha da pergunta vira "this weekend?". Destaque do calendário passa da sexta para o **sábado**. Em 11,30 s: "I’m free on / **Saturday**." | Mesmo layout da cena 1. O destaque desliza em 220 ms. A resposta entra 1,5 s depois | 9,92 s · "Em outra aula, você usa o que aprendeu numa situação nova." | Deslize + dois toques (Fá#6 → Lá6) em 9,80–9,99 s |
| **14,60–19,00 · A oferta** | Corte seco para a cartela marfim, tudo centralizado: "● Inglês on-line ao vivo" (y 490) · "Turma de 3 a 4 alunos" (y 560) · traço · "8 aulas em 4 semanas" (70 px, y 694) · pílula vermelha "R$ 219 por aluno" (70 px, y 822) | Entradas em cascata de 14,60 a 15,56 s. Valor e duração ficam 3,4 s na tela | 14,70 s · "Inglês ao vivo, em turmas de até quatro pessoas." | — |
| **19,00–24,00 · CTA** | Fundo azul, centralizado: "Mande [TURMA] / no Direct" (70 px, TURMA em etiqueta marfim) · "Início previsto para fevereiro" (46 px) · logo (176 px, espaço reservado) · "Cena e Retomada" (38 px) · seta para baixo indicando o botão "Enviar mensagem" | Entradas de 19,00 a 20,30 s. O CTA fica até o último quadro | 19,24 s · "Quer saber os horários de fevereiro? Manda TURMA no Direct." | A trilha resolve no acorde final e desce até 24 s |

Há uma faixa de apoio por vez e não há legenda queimada, então o texto de tela não disputa atenção. O vídeo se entende com o som desligado.

---

## Locução para regravar com a Stefani (tempos de entrada)
Ritmo de professora explicando de perto, sem pressa. Pronuncie bem a frase em inglês.

| Entra em | Cabe em | Fala |
|---|---|---|
| 0,12 s | até 2,3 s | "Are you free on Friday?" |
| 2,52 s | até 5,6 s | "A aula começa com uma situação do dia a dia." |
| 5,80 s | até 9,7 s | "Você ensaia a resposta com a professora." |
| 9,92 s | até 14,5 s | "Em outra aula, você usa o que aprendeu numa situação nova." |
| 14,70 s | até 18,9 s | "Inglês ao vivo, em turmas de até quatro pessoas." |
| 19,24 s | até 23,6 s | "Quer saber os horários de fevereiro? Manda TURMA no Direct." |

Para trocar a voz: grave cada frase em um arquivo, salve como `projeto/audio/voz_l1.wav` … `voz_l6.wav` (48 kHz, mono), rode `python3 audio_mix.py` e depois `node render.js`. A versão atual usa voz sintética (Kokoro TTS, voz pf_dora, gerada offline).

---

## Texto do anúncio (Meta Ads)
- **Texto principal:** Inglês on-line ao vivo em turmas de 3 a 4 alunos. São 8 aulas em 4 semanas por R$ 219 por aluno. Início previsto para fevereiro de 2027. Mande TURMA no Direct para saber os horários.
- **Título:** Inglês ao vivo em turma pequena
- **Destino:** Instagram Direct · botão "Enviar mensagem"
- **Mensagem sugerida:** Oi! Quero saber os horários da turma de inglês de fevereiro.

---

## Conferência final
- [x] 24,0 s, 1080 × 1920, H.264, 30 fps, AAC
- [x] O 1º quadro já mostra a pergunta (sem cartela de marca nem introdução musical)
- [x] Tempos de leitura: "Yes, I am." 3,7 s (pedido ≥ 2 s). Preço + duração 3,4 s (pedido ≥ 3 s). CTA 5 s
- [x] Inglês revisado: "Are you free on Friday?" · "Yes, I am." · "Are you free this weekend?" · "I’m free on Saturday."
- [x] Preço "R$ 219 por aluno", "8 aulas em 4 semanas", "Turma de 3 a 4 alunos" e "Início previsto para fevereiro"
- [x] Sem promoção, promessa de fluência, depoimento ou recurso de plataforma não confirmado
- [x] Calendário: semana de 1 a 7 de fev/2027 (sexta = 5, sábado = 6, datas reais)
- [x] Áudio −14,6 LUFS integrado, pico −1,2 dBTP. A trilha abaixa ~7 dB enquanto a voz fala
- [x] Trilha e efeitos 100% originais, sintetizados em `projeto/audio_mix.py` (sem samples nem licenças de terceiros)

## Projeto editável (`projeto/`)
- `index.html`: toda a animação em camadas de texto editáveis, com os tempos no objeto `TIMELINE`. Abra no navegador com `?play` para tocar ou `?t=12.5` para ver um quadro.
- `assets/logo_placeholder.png`: logo recortada do perfil. Troque pela logo original em alta resolução (o espaço é de 176 × 176 px).
- `audio/`: separado em voz, trilha, efeitos e mix. Serve para remontar no CapCut, se preferir.
- `audio_mix.py`: compõe a trilha e os efeitos e faz a mixagem. `render.js` renderiza o MP4. `tts_locucao.py` gera a locução.

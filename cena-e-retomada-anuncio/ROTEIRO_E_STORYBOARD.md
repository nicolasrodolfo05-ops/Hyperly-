# Cena e Retomada · Anúncio Reels (v3, mais rápida e com muito mais movimento)

**Arquivo final:** `Cena_e_Retomada_Reels_v3_1080x1920.mp4`
MP4 9:16 · 1080 × 1920 · H.264 High · 30 fps (renderizado a 90 quadros/s e mesclado, para ter motion blur) · AAC 48 kHz · 23,0 s · −14 LUFS

## O que mudou em relação à v2
- **Mais rápido:** 23 s em vez de 25. As cenas trocam a cada 2,5–4 s e as pausas entre as falas caíram para ~0,15 s.
- **A voz fala o preço** no momento em que ele aparece: "…oito aulas em quatro semanas, por duzentos e dezenove reais."
- **Sem travada e menos robótica:**
  - voltei para a voz pf_dora pura (Kokoro), sem a mistura com voz americana e sem mudar o tom, que deixavam o som metálico;
  - cada cena é gerada numa fala só, unindo português e inglês na mesma respiração, sem emendas;
  - o início não corta mais o ataque da primeira sílaba.
- **Muito mais movimento e acabamento artístico:**
  - fundo "aurora" com manchas de luz azul, vermelha e lilás se movendo;
  - granulado de filme;
  - fitas de luz ondulando e partículas subindo;
  - letreiros gigantes vazados correndo no fundo (FRIDAY ✦ WEEKEND ✦ SATURDAY, AO VIVO ✦ TURMA PEQUENA, TURMA ✦ DIRECT);
  - a câmera nunca para: deriva, gira levemente e pulsa na batida da música, com um "soco" de zoom em cada mudança.
- **Detalhes animados:**
  - as letras de "Friday" fazem uma onda e "Friday" pulsa junto com a sexta no calendário;
  - o calendário cai girando, os dias abrem em cascata e quicam na batida, e um anel pulsa no dia destacado;
  - o número da etapa gira (1 → 2 → 3) e a etiqueta muda de tamanho;
  - confete no "Yes, I am!", no "Saturday!" e no preço.
- **Oferta:** as bolinhas da turma surgem uma a uma, o "8" conta de 1 a 8 e o ícone de calendário balança. Os dígitos do preço rolam como letreiro até "219", com anel, brilho e confete.
- **CTA:** "TURMA" é digitado com um anel pulsando em volta. O avião de papel faz um looping e pousa no "Direct", e a logo entra girando com um anel tracejado rodando.
- **Transições:** três faixas diagonais (vermelha, rosa, azul) levam para a oferta, e um círculo com anel de luz se abre a partir do preço para o CTA. Há um flash suave nas viradas.
- **Trilha nova:** 120 BPM, com marimba, sino-melodia, palmas, baixo com "pump", subidas antes das viradas e pratos nos impactos. Ela começa abafada no gancho e explode na 1ª cena.

---

## Storyboard (s)

| Tempo | Tela | Locução (entra em) |
|---|---|---|
| **0,00–2,55 · Gancho** | Balão "Are you free / on **Friday**?" já no 1º quadro. "Como você responderia?" + balão "digitando…" | 0,05 "Are you free on Friday? Como você responderia?" |
| **2,55–5,70 · ①** | Calendário (seg 1 – dom 7 fev/27, SEX 5 destacada) · "① Uma situação do dia a dia" | 2,62 "A aula começa assim: com uma situação do dia a dia." |
| **5,70–8,30 · ②** | "② Prática com a professora" · balão vermelho "Yes, I am!" (6,30) | 5,70 "Aí você treina com a professora: Yes, I am!" |
| **8,30–11,92 · ③** | "③ Em outra aula" · "this **weekend**?" · destaque vai para SÁB 6 · "I’m free on **Saturday**!" (9,90) | 8,30 "Em outra aula, você usa numa situação nova: I’m free on Saturday!" |
| **11,92–19,05 · Oferta** | "Inglês on-line ao vivo" (12,15) · "Turma de 3 a 4 alunos" (13,10) · "8 aulas em 4 semanas" (14,85) · **"R$ 219 por aluno" (16,55, junto com a fala do preço)** | 12,10 "Inglês ao vivo, em turmas de três a quatro alunos. Oito aulas em quatro semanas, por duzentos e dezenove reais." |
| **19,05–23,00 · CTA** | "Mande [TURMA] / no Direct" · "Início previsto para fevereiro" · logo · "Cena e Retomada" · seta para o botão | 18,55 "Quer saber os horários de fevereiro? Manda TURMA no Direct!" |

O conteúdo fica entre x 110–930 e y 320–1150. Os letreiros e as fitas do fundo são decorativos e podem ficar sob a interface do Reels.

---

## Para regravar com a Stefani
Grave uma faixa por cena (48 kHz, mono) e salve em `projeto/audio/` com estes nomes: `voz_h.wav`, `voz_s1.wav`, `voz_s2.wav`, `voz_s3.wav`, `voz_s4.wav` e `voz_s5.wav`. Os textos e tempos estão na tabela acima. Depois rode `node render.js`.

---

## Texto do anúncio (Meta Ads)
- **Texto principal:** Inglês on-line ao vivo em turmas de 3 a 4 alunos. São 8 aulas em 4 semanas por R$ 219 por aluno. Início previsto para fevereiro de 2027. Mande TURMA no Direct para saber os horários.
- **Título:** Inglês ao vivo em turma pequena
- **Destino:** Instagram Direct · botão "Enviar mensagem"
- **Mensagem sugerida:** Oi! Quero saber os horários da turma de inglês de fevereiro.

## Projeto editável (`projeto/`)
- `index.html`: animação completa, com textos em camadas editáveis e tempos no objeto `T`. Abra com `?play` para tocar ou `?t=12.4` para ver um quadro.
- `audio_mix.py`: trilha e efeitos 100% originais (sintetizados) e a mixagem.
- `tts_locucao.py`: gera a locução (Kokoro, licença Apache-2.0, uso comercial permitido).
- `render.js`: gera o MP4.
- `assets/logo_placeholder.png`: troque pela logo original.
- `audio/`: voz, trilha e efeitos separados.

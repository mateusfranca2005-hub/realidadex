# O gato síndico: código da animação

Gera `videos/gato-sindico.mp4` (1080x1920, 30 fps).

```bash
pip install numpy scipy piper-tts        # piper-tts só é preciso para refazer falas
npm install -g playwright && npx playwright install chromium
./gerar.sh                               # também precisa do ffmpeg
```

| Arquivo | Para que serve |
|---|---|
| `anim.js` | Desenho do gato, moradores, cenários, cortes e legendas |
| `lines.json` | Texto das falas (`N` = narrador, `G` = gato) |
| `falas/` | Áudio de cada fala, na ordem de `lines.json` |
| `falas.py` | Refaz falas: `python3 falas.py 7 8` (contagem começa em 0) |
| `timeline.py` | Pausas entre falas, efeitos sonoros e música |
| `render.js` | Renderiza quadros; `node render.js t 1.5,7` gera quadros de teste |

**Usar sua própria voz:** substitua o arquivo em `falas/` por um WAV mono, 48 kHz, float 32 bits, com o mesmo nome:
`ffmpeg -i gravacao.m4a -ac 1 -ar 48000 -c:a pcm_f32le falas/l00.wav`

**Novo episódio:** copie esta pasta. `cat()`, `person()`, `crowd()` e `push()` são reaproveitáveis; a sequência de cenas fica em "roteiro de cortes", no `anim.js`. As cenas e pausas usam o número de cada fala.

Vozes: Piper pt_BR faber e cadu (dados CC0). Fontes: Luckiest Guy e Baloo 2 (licenças em `fontes/`).

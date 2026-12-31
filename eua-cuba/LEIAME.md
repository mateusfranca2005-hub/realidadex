# E se os EUA entrassem em guerra contra Cuba?
Cenário hipotético. `EUA_x_Cuba.mp4`: vídeo final (1080x1920, 30 fps, 1min24).
- `narracao.mp3`: voz (ElevenLabs, enviada pelo autor). Os scripts leem `will.wav`: `ffmpeg -i narracao.mp3 -ac 1 -ar 48000 will.wav`
- `tempo.py`: sincroniza as legendas e gera `tempo.json`; `som.py`: trilha e efeitos, gera `mix.wav`
- `cenas.js`: cenas; `render.js`: gera os quadros (`node render.js video saida.mp4 0 2532`)
- `geo.js`: mapas Natural Earth (world-atlas) e d3-geo, gerado de `bundle.js` com esbuild. Fontes: Anton e Barlow Condensed (OFL)

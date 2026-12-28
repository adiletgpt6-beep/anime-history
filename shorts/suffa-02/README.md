# Суффа / Short 02 — «Почему вы всё забываете»
Источники: Сахих аль-Бухари, 95 (https://sunnah.com/bukhari:95); Roediger & Karpicke, 2006 (https://source.washu.edu/2006/03/repeated-testtaking-better-for-retention-than-repeated-studying/), 40% против 61% через неделю.
Формулировка осторожная: похожий приём, а не «учёные доказали метод Пророка ﷺ». Кривая забывания условная, на экране стоит «Шарттуу схема».

Сборка без платных запросов (нужна папка `../suffa-01`, общий код лежит там):

    mkdir -p gen build out ../suffa-01/build      # клипы a,b,c,e,f,g,h.mp4 и d.png по id из config/costs.json
    python3 src/render.py out/Suffa-02-KG-silent.mp4
    python3 src/make_srt.py
    src/mux.sh голос.mp3                          # out/Suffa-02-KG.mp4

Пророк ﷺ обозначен только столбом света, без фигуры, лица и рук.

## Версия «История» (основная)
Одна история: мальчик Айбек, дедушка и закрытая книга. Герои вымышлены, факты те же (аль-Бухари, 95; опыт 2006 года).

    # клипы n1,n2,n3,n6,n7.mp4 и k3b.png, k5.png в gen/story по id из config/costs.json; gen/e.mp4 и gen/f.mp4 из первой версии
    python3 src/render_story.py out/Suffa-02-KG-story-silent.mp4
    python3 src/make_srt_story.py
    src/mux_story.sh голос.mp3

## Версия с музыкой
`python3 src/mix_music.py music.mp3` → `out/Suffa-02-KG-story-music.mp4`. Трек: Owl Nest – A Long Life (CreatorMix.com), файл в git не хранится.
Музыка на 15 dB тише голоса, в паузах на 10 dB; в сцене Медины и хадиса музыки нет. Версия без музыки: `out/Suffa-02-KG-story.mp4`.

## Версия 3 «Общие герои» (основная, кыргызский и русский)
Юсуф и дедушка без признаков конкретной страны; картинка и время сцен одинаковы для всех языков, надписи отдельным слоем (`clean` даёт видео без текста). Без музыки.
Герои и порядок добавления языка: `../characters/README.md`.

## Версия 5 «Понемногу, но каждый день» (основная с 28.12)
Сценарий по файлу 18 Марал эже: три дня по 10 минут, хадис аль-Бухари 6464, опыт 11 и 15 слов из 20. В кадре только цифры и таймеры, слов нет: одна картинка для всех языков.
Порядок: русский на проверку → английский (основная дорожка канала) → остальные. Времена сцен общие (`CUT` в `src/build_voice5.py`), перевод укладывать в них, речь не ускорять.
`build_voice5.py XX raw.mp3` → `make_cues5.py ru` → `render_v5.py silent.mp4` → `T=67.5 BR=3350 mux_v3.sh silent.mp4 build/voice5_XX.wav out.mp4` → `make_srt_v3.py XX v5`.
Стыки голоса: разрез в середине тихой паузы, плавный переход 70 мс, общий тихий фон.

## Версия 6 «Полчаса или три по десять?» (основная с 29.12)
Канал «Ислам и наука»: научное объяснение, один рассказчик, без Юсуфа и дедушки, без музыки. Текст и источники: `config/script_v6_ru.txt`. В кадре только цифры, таймеры и рисунки на карточках: одна картинка для всех языков.
Файлы `gen/v6`: a b c e g .mp4, b h h0 .png по id из `config/costs.json` (v6_science); f.mp4 — сцена Медины из v3.
`build_voice6.py XX raw.mp3` → `make_cues6.py ru` → `render_v6_parts.sh build/silent6.mp4` → `T=63.4 BR=3400 mux_v3.sh build/silent6.mp4 build/voice6_XX.wav out/Suffa-02-v6-XX.mp4` → `make_srt_v3.py XX v6`.
Новый язык: сохранить тайминги в `config/raw_words6_XX.json`, добавить язык в `SEC` и `ADD` (`src/build_voice6.py`); времена сцен `CUT` общие, картинку заново не считать.

## Версия 7 «слово в кадр» (основная с 29.12)
Замечание Марал эже: смысл слов и картинки должен совпадать посекундно. Голос, субтитры и времена сцен из v6, картинка: `src/render_v7.py` (берёт общие части из `render_v6.py`).
Сборка: `R=render_v7 src/render_v6_parts.sh build/silent7.mp4` → `T=63.4 BR=3400 src/mux_v3.sh build/silent7.mp4 build/voice6_XX.wav out/Suffa-02-v7-XX.mp4`. Новые файлы `gen/v6`: k1 k2 k3 k6 .mp4, k2 k3 p1 p2 p3 .png (v7_match в `config/costs.json`).

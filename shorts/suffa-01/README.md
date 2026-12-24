# Суффа / Short 01 — «Миң төрт жүз жыл мурдагы чийме»
Источник смысла: Сахих аль-Бухари, 6417 (https://sunnah.com/bukhari:6417). Финальный вопрос принадлежит автору ролика.

## Сборка без платных запросов
    pip install cairocffi opencv-python-headless numpy pillow
    mkdir -p build out
    python3 src/render.py out/Suffa-01-KG-draft-silent.mp4   # картинка, 1080x1920, 24 fps
    python3 src/make_srt.py                                  # субтитры из config/words.json
    src/mux.sh путь/к/голосу.mp3                             # готовый MP4 с голосом
    python3 src/render.py --stills 1.5 34                    # отдельные кадры в build/

- `config/words.json` — тайминги слов из ответа ElevenLabs; к ним привязаны все штрихи и титры
- `config/costs.json` — журнал расходов и проверенные цены
- `src/art.py` — фоны, `src/render.py` — чертёж, камера, перо, титры
- Шрифт Noto Sans Bold, лицензия OFL (`fonts/OFL.txt`)

Правила: Пророк ﷺ и сподвижники не изображаются ни в каком виде. Голос, референс и крупные медиа в git не хранятся.

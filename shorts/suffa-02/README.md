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

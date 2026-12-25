# Суффа / Short 02 — «Почему вы всё забываете»
Источники: Сахих аль-Бухари, 95 (https://sunnah.com/bukhari:95); Roediger & Karpicke, 2006 (https://source.washu.edu/2006/03/repeated-testtaking-better-for-retention-than-repeated-studying/), 40% против 61% через неделю.
Формулировка осторожная: похожий приём, а не «учёные доказали метод Пророка ﷺ». Кривая забывания условная, на экране стоит «Шарттуу схема».

Сборка без платных запросов (нужна папка `../suffa-01`, общий код лежит там):

    mkdir -p gen build out ../suffa-01/build      # клипы a,b,c,e,f,g,h.mp4 и d.png по id из config/costs.json
    python3 src/render.py out/Suffa-02-KG-silent.mp4
    python3 src/make_srt.py
    src/mux.sh голос.mp3                          # out/Suffa-02-KG.mp4

Пророк ﷺ обозначен только столбом света, без фигуры, лица и рук.

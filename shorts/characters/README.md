# Герои «Суффы» — шаблон для новых роликов
Общий стиль канала: `../STYLE.md`.


Герои общие, без признаков конкретной страны: ролики переводятся на много языков.
Образцы лежат в Higgsfield → Elements. Их id и id исходных картинок ниже; картинки можно сразу передавать в Nano Banana 2 (`image_references`) и Wan (`start_image`).

| Кто | Element id | Картинки (job id) |
|---|---|---|
| Юсуф, мальчик ~9 лет | `0918f23b-9375-4492-8376-e452bbc17b43` | `1c0dded2-d279-4bcc-a0d8-a7f1b8214eae` (один, ночь), `4ca8b95b-ce43-4e1f-a8f9-4026dda21d36` (крупно) |
| Дедушка ~70 лет | `acc90f41-293a-429a-93d4-5b0e6eef2276` | `c0838bd6-4785-4f1a-a8a1-8aa6d9412fe9` (главный образец стиля), `e9b46c50-7149-465c-ba17-2bb13bedaf8f` (радость) |
| Взрослый Юсуф ~35 лет и его сын ~8 лет | `e64392c0-1be0-4c67-b454-7f76d806b04e` | `c21f5f55-1ab7-47d8-a99d-59fac94f5539`, `8b1a914e-3b2c-4460-80b5-a2b42bcd834a` |
| Дом Юсуфа | `3ec6a2e1-8c5d-47d0-831b-dbfaea781047` | `dde7b8e3-89d3-419b-a96a-4a5854993cb5` (пустая комната) |

Сахабы и Медина: `66f1554b-e3c9-4491-95f4-2187309e31ae` (круг у ламп). Нур: загруженный кадр `c77f9dc9-21a5-4f43-9a6b-d1d5cf650a12`.

## Описание внешности (вставлять в промпт)
- **Boy Yusuf:** a boy of 9, short tousled dark brown hair, big expressive brown eyes, olive skin, plain cream long-sleeved shirt.
- **Grandfather:** kind man about 70, short white hair, neat short white beard, olive skin, gentle eyes, plain sand-coloured long linen shirt, plain dark teal cloak over the shoulders, bareheaded; plain wooden walking cane with a curved handle.
- **Adult Yusuf:** man about 35, same tousled dark brown hair and brown eyes, olive skin, short dark beard, plain cream long linen shirt.
- **Yusuf's son:** boy about 8, short straight black-brown hair, plain dark blue-green shirt.
- **Style:** finished frame of a top-tier modern Japanese anime feature film, thin dark-brown linework, rich cloth folds with two or three tones of crisp cel shadow, painterly background with real plaster and stone texture, warm volumetric sunbeam with dust, strong contrast of golden light and cool blue-grey shadow, deep blue sky. No text, letters or symbols anywhere, blank book covers.

## Правила
- Пророк ﷺ только как неподвижный столб света: без фигуры, силуэта, лица и рук. Чтобы свет не «плыл», один и тот же кадр ставить и в `start_image`, и в `end_image`.
- Сахабы скромные, слушают, не кланяются. Никакой сгенерированной арабской вязи и букв.
- Без музыки. Речь не ускорять, только паузы.
- Картинки: Nano Banana 2, 2K, 9:16. Видео: Wan 3.0, 480p, без звука. Перед тратой кредитов назвать сумму и дождаться согласия.
- Голоса (ElevenLabs, eleven_v4): кыргызский — Akun English-KGZ `p905PZ9Zc5QRyD6WKLNc`; русский — Alex Bell `vpZPTtZ8M7lCRhLvDsA3` (раньше Sergei); английский — Rafaga `68sMPAsdt7bCNPLgaEmA`.

## Новый язык для готового ролика (Short 02)
1. Озвучить перевод, сохранить тайминги слов в `config/raw_words_XX.json`.
2. Добавить язык в `SEC` и `ADD` (`src/build_voice.py`), `TXT` и `Q` (`src/render_v3.py`).
3. `build_voice.py XX raw.mp3` → `render_v3.py XX silent.mp4` → `make_srt_v3.py XX` → `mux_v3.sh silent.mp4 build/voice_XX.wav out.mp4`. Картинка та же, кредиты Higgsfield не нужны.

# Цифры циферблата — векторная реконструкция

**Вариант 1 (с верхним выступом у «1»):** [`DialNumeralsTrace-Regular.ttf`](DialNumeralsTrace-Regular.ttf)

**Вариант 2 (прямая «1» без засечки):** [`DialNumeralsTrace-SansOne.ttf`](DialNumeralsTrace-SansOne.ttf)

**Просмотр:** [`comparison.png`](comparison.png) — сравнение вариантов; также доступны образцы [`specimen.png`](specimen.png) и [`specimen-sans-one.png`](specimen-sans-one.png), а их векторные версии — [`specimen.svg`](specimen.svg) и [`specimen-sans-one.svg`](specimen-sans-one.svg).

Оба шрифта содержат **0–9** и пробел. Второй вариант отличается только «1»: вместо наклонного верхнего выступа у неё прямой штрих той же толщины. Для сохранения плотной расстановки цифр ширина знака «1» сокращена до ширины штриха. Шрифты подходят для набора часовых обозначений вроде `10 11 12 13 14 15 16 17`. Межцифровые интервалы составляют 80 единиц шрифта, а пробел между отдельными метками одинаков в обоих вариантах. Формы остальных цифр воспроизводят узкие пропорции и окончания штрихов на присланном изображении. Фотография имеет около 20 пикселей на небольшую цифру, поэтому восстановить *математически точный* исходный шрифт производителя по ней невозможно: это аккуратная ручная векторная реконструкция, а не оригинальный файл марки.

Для использования установите `.ttf` обычным способом или подключите на сайте:

```css
@font-face {
  font-family: "Dial Numerals Trace";
  src: url("./DialNumeralsTrace-Regular.ttf") format("truetype");
}
@font-face {
  font-family: "Dial Numerals Trace Sans One";
  src: url("./DialNumeralsTrace-SansOne.ttf") format("truetype");
}
.dial-numerals { font-family: "Dial Numerals Trace", sans-serif; }
.dial-numerals.no-serif-one { font-family: "Dial Numerals Trace Sans One", sans-serif; }
```

Исходные редактируемые кривые находятся в [`build_font.py`](build_font.py). Фотография пользователя не включена в публичную поставку. Чтобы пересобрать TTF и образцы:

```bash
python -m pip install -r requirements.txt
python build_font.py
```

Это неофициальная работа по предоставленному снимку; название производителя не является названием семейства шрифта.

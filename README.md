# Кликер — инструкция по запуску

## Локально (для теста)

```bash
pip install -r requirements.txt
python main.py
# открой http://localhost:8000
```

## Деплой на Railway (бесплатно)

1. Зарегистрируйся на https://railway.app (через GitHub)
2. Создай новый репозиторий на https://github.com
3. Закинь все файлы в репозиторий:
   - main.py
   - requirements.txt
   - Procfile
   - railway.json
   - templates/index.html
4. В Railway нажми "New Project" → "Deploy from GitHub repo"
5. Выбери свой репозиторий
6. Railway сам определит Python и запустит
7. В разделе "Settings" → "Domains" нажми "Generate Domain"
8. Готово! Игра доступна по ссылке типа: https://твой-проект.up.railway.app

## Структура файлов

```
clicker/
├── main.py           ← сервер (FastAPI + SQLite)
├── requirements.txt  ← зависимости Python
├── Procfile          ← команда запуска для Railway
├── railway.json      ← конфиг Railway
├── .gitignore
└── templates/
    └── index.html    ← вся игра
```

## Как работает сохранение

- При входе — прогресс загружается из БД (SQLite)
- Каждые 20 секунд — автосохранение на сервер
- Кнопка "Сохранить" — ручное сохранение
- Зелёная точка рядом с кнопкой = успешно сохранено
- База данных `clicker.db` создаётся автоматически

## Добавить новый апгрейд

В `templates/index.html` найди массив `UPGRADES` и добавь строку:
```js
{id:'myupg', sym:'XX', name:'Моё улучшение', desc:'+1000/сек', c0:500000, tp:'auto', pw:1000, mx:20, n:0},
```

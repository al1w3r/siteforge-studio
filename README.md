# SiteForge Studio

Локальный визуальный конструктор продающих одностраничных сайтов (лендингов) с живым предпросмотром, встроенной отправкой заявок в Telegram / Webhook и экспортом в один автономный `index.html` без внешних зависимостей.

## Возможности

* **Ноль внешних зависимостей** — работает на чистом Python 3 (`http.server`, `json`, `html`), не требует `pip install`.
* **Визуальный редактор с живым предпросмотром** — переключение Desktop / Mobile в реальном времени.
* **Готовые шаблоны и темы** — пресеты под услуги/бизнес, игровые проекты, фрилансеров, цифровые продукты и студии.
* **Отправка заявок без бэкенда** — поддержка Telegram Bot API и Webhook / Formspree.
* **Экспорт в один файл `index.html`** — готовый адаптивный сайт, который можно бесплатно разместить на GitHub Pages, Cloudflare Pages или Netlify Drop.
* **Сохранение проектов** — локальная папка `projects/` для быстрого ведения разных сайтов в JSON.

## Быстрый запуск

```bash
git clone https://github.com/al1w3r/siteforge-studio.git
cd siteforge-studio
python app.py
```

Или на Windows просто запустите `start.bat` (на Linux/macOS — `./start.sh`). После запуска студия откроется по адресу `http://127.0.0.1:8765/`.

## Структура проекта

```text
siteforge_studio/
├── app.py              # Локальный HTTP-сервер и API сохранения/рендера
├── generator.py        # Генератор автономного HTML/CSS/JS с XSS-экранированием
├── presets.py          # Наборы цветовых тем и шаблонов
├── studio_ui.py        # Одностраничный интерфейс редактора
├── test_siteforge.py   # Юнит- и интеграционные тесты
├── start.bat / start.sh
└── projects/           # Сохранённые проекты в JSON
```

## Тестирование

```bash
python -m unittest -v test_siteforge.py
```

## Лицензия

MIT — см. [LICENSE](LICENSE).

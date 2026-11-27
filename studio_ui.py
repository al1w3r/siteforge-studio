"""Single-page Studio UI served by SiteForge Studio."""

STUDIO_HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SiteForge Studio — Конструктор продающих лендингов</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif;
      background: #0b0f19; color: #e5e7eb; height: 100vh; display: flex; flex-direction: column; overflow: hidden;
    }
    .topbar {
      height: 58px; background: #111827; border-bottom: 1px solid #1f2937;
      display: flex; align-items: center; justify-content: space-between; padding: 0 18px; gap: 12px; flex-shrink: 0;
    }
    .logo { font-weight: 800; font-size: 1.05rem; display: flex; align-items: center; gap: 8px; color: #fff; }
    .logo span { background: #6366f1; padding: 2px 8px; border-radius: 6px; font-size: 0.72rem; }
    .top-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    select, input, textarea {
      background: #1f2937; color: #f3f4f6; border: 1px solid #374151;
      border-radius: 8px; padding: 8px 10px; font-size: 0.86rem; font-family: inherit;
    }
    input:focus, textarea:focus, select:focus { outline: 2px solid #6366f1; border-color: transparent; }
    .btn {
      padding: 8px 14px; border-radius: 8px; border: 1px solid transparent;
      font-size: 0.84rem; font-weight: 600; cursor: pointer; background: #1f2937; color: #e5e7eb;
    }
    .btn:hover { background: #374151; }
    .btn-primary { background: #6366f1; color: #fff; }
    .btn-primary:hover { background: #4f46e5; }
    .btn-success { background: #059669; color: #fff; }
    .btn-success:hover { background: #047857; }
    .workspace { display: flex; flex: 1; min-height: 0; }
    .sidebar {
      width: 460px; max-width: 48vw; background: #111827; border-right: 1px solid #1f2937;
      display: flex; flex-direction: column; min-height: 0;
    }
    .tabs {
      display: flex; overflow-x: auto; border-bottom: 1px solid #1f2937; padding: 6px 10px; gap: 4px; flex-shrink: 0;
    }
    .tab-btn {
      padding: 6px 10px; border-radius: 6px; border: none; background: transparent;
      color: #9ca3af; font-size: 0.8rem; font-weight: 600; cursor: pointer; white-space: nowrap;
    }
    .tab-btn.active { background: #1f2937; color: #fff; }
    .editor-scroll { flex: 1; overflow-y: auto; padding: 16px; display: flex; flex-direction: column; gap: 14px; }
    .field { display: flex; flex-direction: column; gap: 5px; }
    .field label { font-size: 0.78rem; color: #9ca3af; font-weight: 600; }
    .group-card {
      background: #172033; border: 1px solid #26324b; border-radius: 10px; padding: 12px;
      display: flex; flex-direction: column; gap: 8px;
    }
    .group-head { display: flex; justify-content: space-between; align-items: center; font-size: 0.82rem; font-weight: 700; }
    .btn-mini { padding: 4px 8px; font-size: 0.74rem; border-radius: 6px; border: none; cursor: pointer; background: #374151; color: #fff; }
    .btn-danger { background: #991b1b; }
    .preview-pane { flex: 1; display: flex; flex-direction: column; background: #090d16; min-width: 0; }
    .preview-bar {
      height: 44px; background: #0f172a; border-bottom: 1px solid #1f2937;
      display: flex; align-items: center; justify-content: space-between; padding: 0 16px; font-size: 0.82rem; color: #9ca3af;
    }
    .preview-stage { flex: 1; display: flex; justify-content: center; align-items: stretch; padding: 14px; overflow: hidden; }
    iframe {
      width: 100%; height: 100%; border: 1px solid #1f2937; border-radius: 12px; background: #fff; transition: width 0.2s ease;
    }
    iframe.mobile { width: 390px; max-width: 100%; }
    .toast {
      position: fixed; bottom: 18px; right: 18px; background: #059669; color: #fff;
      padding: 10px 16px; border-radius: 10px; font-size: 0.85rem; font-weight: 600; display: none; z-index: 99;
    }
    .hint { font-size: 0.76rem; color: #9ca3af; line-height: 1.4; background: #172033; padding: 9px; border-radius: 8px; }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="logo">SiteForge Studio <span>PRO</span></div>
    <div class="top-actions">
      <select id="presetSelect" title="Готовые шаблоны"></select>
      <button class="btn" onclick="applyPreset()">Загрузить шаблон</button>
      <input id="projectSlug" type="text" value="my-landing" style="width:130px" title="Имя проекта" />
      <button class="btn" onclick="saveProject()">💾 Сохранить</button>
      <button class="btn" onclick="exportJson()">📤 JSON</button>
      <button class="btn btn-success" onclick="downloadHtml()">⬇ Скачать index.html</button>
    </div>
  </header>

  <div class="workspace">
    <aside class="sidebar">
      <div class="tabs" id="tabs">
        <button class="tab-btn active" data-tab="brand">Бренд и тема</button>
        <button class="tab-btn" data-tab="hero">Hero и цифры</button>
        <button class="tab-btn" data-tab="features">Преимущества</button>
        <button class="tab-btn" data-tab="plans">Тарифы</button>
        <button class="tab-btn" data-tab="reviews">Отзывы и FAQ</button>
        <button class="tab-btn" data-tab="leads">Заявки (TG)</button>
        <button class="tab-btn" data-tab="saved">Проекты</button>
      </div>
      <div class="editor-scroll" id="editorBody"></div>
    </aside>

    <main class="preview-pane">
      <div class="preview-bar">
        <span>Живой предпросмотр сайта</span>
        <div style="display:flex; gap:6px;">
          <button class="btn-mini" onclick="setViewport('desktop')">🖥 Desktop</button>
          <button class="btn-mini" onclick="setViewport('mobile')">📱 Mobile</button>
          <button class="btn-mini" onclick="refreshPreview()">🔄 Обновить</button>
        </div>
      </div>
      <div class="preview-stage">
        <iframe id="previewFrame" title="Live preview"></iframe>
      </div>
    </main>
  </div>

  <div id="toast" class="toast"></div>

  <script>
    let state = {};
    let presets = {};
    let themes = {};
    let currentTab = "brand";
    let previewTimer = null;

    function showToast(msg) {
      const el = document.getElementById("toast");
      el.textContent = msg;
      el.style.display = "block";
      setTimeout(() => { el.style.display = "none"; }, 2400);
    }

    async function init() {
      const res = await fetch("/api/bootstrap");
      const data = await res.json();
      presets = data.presets;
      themes = data.themes;
      state = structuredClone(presets.service_business);

      const sel = document.getElementById("presetSelect");
      sel.innerHTML = Object.entries(presets).map(([k, v]) => `<option value="${k}">${v.preset_name}</option>`).join("");

      document.querySelectorAll(".tab-btn").forEach(btn => {
        btn.addEventListener("click", () => {
          document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
          btn.classList.add("active");
          currentTab = btn.dataset.tab;
          renderEditor();
        });
      });

      renderEditor();
      refreshPreview();
    }

    function applyPreset() {
      const key = document.getElementById("presetSelect").value;
      if (presets[key]) {
        state = structuredClone(presets[key]);
        renderEditor();
        refreshPreview();
        showToast("Шаблон загружен");
      }
    }

    function esc(v) {
      return String(v ?? "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
    }

    function bindInput(path, val) {
      state[path] = val;
      schedulePreview();
    }

    function schedulePreview() {
      clearTimeout(previewTimer);
      previewTimer = setTimeout(refreshPreview, 250);
    }

    async function refreshPreview() {
      const res = await fetch("/api/render", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(state)
      });
      const html = await res.text();
      document.getElementById("previewFrame").srcdoc = html;
    }

    function setViewport(mode) {
      const f = document.getElementById("previewFrame");
      f.classList.toggle("mobile", mode === "mobile");
    }

    async function downloadHtml() {
      const res = await fetch("/api/render", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(state)
      });
      const html = await res.text();
      const blob = new Blob([html], { type: "text/html;charset=utf-8" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "index.html";
      a.click();
      showToast("Готовый index.html скачан!");
    }

    function exportJson() {
      const blob = new Blob([JSON.stringify(state, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = (document.getElementById("projectSlug").value || "project") + ".json";
      a.click();
    }

    async function saveProject() {
      const slug = document.getElementById("projectSlug").value.trim() || "my-landing";
      const res = await fetch("/api/projects/save", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ slug, data: state })
      });
      const info = await res.json();
      if (info.ok) {
        showToast("Сохранено: " + info.slug);
        if (currentTab === "saved") renderEditor();
      }
    }

    async function loadProject(slug) {
      const res = await fetch("/api/projects/load?slug=" + encodeURIComponent(slug));
      const info = await res.json();
      if (info.ok) {
        state = info.data;
        document.getElementById("projectSlug").value = slug;
        renderEditor();
        refreshPreview();
        showToast("Загружен проект " + slug);
      }
    }

    function textField(label, key, multiline = false) {
      if (multiline) {
        return `<div class="field"><label>${label}</label><textarea rows="3" oninput="bindInput('${key}', this.value)">${esc(state[key])}</textarea></div>`;
      }
      return `<div class="field"><label>${label}</label><input type="text" value="${esc(state[key])}" oninput="bindInput('${key}', this.value)" /></div>`;
    }

    async function renderEditor() {
      const body = document.getElementById("editorBody");
      if (currentTab === "brand") {
        const themeOpts = Object.entries(themes).map(([k, t]) =>
          `<option value="${k}" ${state.theme === k ? "selected" : ""}>${t.name}</option>`
        ).join("");
        body.innerHTML = `
          <div class="field"><label>Цветовая тема</label>
            <select onchange="bindInput('theme', this.value)">${themeOpts}</select>
          </div>
          ${textField("Название бренда / компании", "brand_name")}
          ${textField("Плашка сверху (бейдж)", "brand_badge")}
          ${textField("Telegram для связи", "contact_telegram")}
          ${textField("Телефон / Email / Discord", "contact_phone")}
          ${textField("Текст в подвале (Footer)", "footer_text")}
        `;
      } else if (currentTab === "hero") {
        const statsCards = (state.stats || []).map((s, i) => `
          <div class="group-card">
            <div class="group-head"><span>Показатель #${i+1}</span></div>
            <input type="text" placeholder="Значение (напр. 1 200+)" value="${esc(s.value)}" oninput="state.stats[${i}].value=this.value;schedulePreview()" />
            <input type="text" placeholder="Подпись" value="${esc(s.label)}" oninput="state.stats[${i}].label=this.value;schedulePreview()" />
          </div>
        `).join("");
        body.innerHTML = `
          ${textField("Главный заголовок (H1)", "hero_title", true)}
          ${textField("Подзаголовок", "hero_subtitle", true)}
          ${textField("Основная кнопка", "hero_cta")}
          ${textField("Вторая кнопка", "hero_secondary_cta")}
          ${statsCards}
        `;
      } else if (currentTab === "features") {
        const cards = (state.features || []).map((f, i) => `
          <div class="group-card">
            <div class="group-head">
              <span>Преимущество #${i+1}</span>
              <button class="btn-mini btn-danger" onclick="state.features.splice(${i},1);renderEditor();schedulePreview()">Удалить</button>
            </div>
            <input type="text" placeholder="Иконка (эмодзи)" value="${esc(f.icon)}" oninput="state.features[${i}].icon=this.value;schedulePreview()" />
            <input type="text" placeholder="Заголовок" value="${esc(f.title)}" oninput="state.features[${i}].title=this.value;schedulePreview()" />
            <textarea rows="2" placeholder="Описание" oninput="state.features[${i}].desc=this.value;schedulePreview()">${esc(f.desc)}</textarea>
          </div>
        `).join("");
        body.innerHTML = `
          ${textField("Заголовок секции", "features_title")}
          ${cards}
          <button class="btn btn-primary" onclick="state.features.push({icon:'✨',title:'Новое преимущество',desc:'Краткое описание'});renderEditor();schedulePreview()">+ Добавить блок</button>
        `;
      } else if (currentTab === "plans") {
        const cards = (state.plans || []).map((pl, i) => `
          <div class="group-card">
            <div class="group-head">
              <span>Тариф #${i+1}</span>
              <button class="btn-mini btn-danger" onclick="state.plans.splice(${i},1);renderEditor();schedulePreview()">Удалить</button>
            </div>
            <input type="text" placeholder="Название" value="${esc(pl.name)}" oninput="state.plans[${i}].name=this.value;schedulePreview()" />
            <input type="text" placeholder="Цена (напр. 2 990 ₽)" value="${esc(pl.price)}" oninput="state.plans[${i}].price=this.value;schedulePreview()" />
            <input type="text" placeholder="Бейдж (напр. Хит продаж)" value="${esc(pl.badge)}" oninput="state.plans[${i}].badge=this.value;schedulePreview()" />
            <input type="text" placeholder="Краткое описание" value="${esc(pl.desc)}" oninput="state.plans[${i}].desc=this.value;schedulePreview()" />
            <label style="font-size:0.75rem;color:#9ca3af;">Пункты (каждый с новой строки):</label>
            <textarea rows="3" oninput="state.plans[${i}].items=this.value.split('\\n').filter(Boolean);schedulePreview()">${esc((pl.items||[]).join("\\n"))}</textarea>
            <label style="font-size:0.8rem;display:flex;align-items:center;gap:6px;">
              <input type="checkbox" ${pl.highlighted ? "checked" : ""} onchange="state.plans[${i}].highlighted=this.checked;schedulePreview()" /> Выделить тариф
            </label>
          </div>
        `).join("");
        body.innerHTML = `
          ${textField("Заголовок секции тарифов", "pricing_title")}
          ${cards}
          <button class="btn btn-primary" onclick="state.plans.push({name:'Новый тариф',price:'1 990 ₽',badge:'',desc:'Описание',items:['Пункт 1','Пункт 2'],highlighted:false});renderEditor();schedulePreview()">+ Добавить тариф</button>
        `;
      } else if (currentTab === "reviews") {
        const revs = (state.reviews || []).map((r, i) => `
          <div class="group-card">
            <div class="group-head"><span>Отзыв #${i+1}</span><button class="btn-mini btn-danger" onclick="state.reviews.splice(${i},1);renderEditor();schedulePreview()">Удалить</button></div>
            <input type="text" placeholder="Имя" value="${esc(r.author)}" oninput="state.reviews[${i}].author=this.value;schedulePreview()" />
            <input type="text" placeholder="Роль/услуга" value="${esc(r.role)}" oninput="state.reviews[${i}].role=this.value;schedulePreview()" />
            <textarea rows="2" oninput="state.reviews[${i}].text=this.value;schedulePreview()">${esc(r.text)}</textarea>
          </div>
        `).join("");
        const faqs = (state.faqs || []).map((q, i) => `
          <div class="group-card">
            <div class="group-head"><span>Вопрос #${i+1}</span><button class="btn-mini btn-danger" onclick="state.faqs.splice(${i},1);renderEditor();schedulePreview()">Удалить</button></div>
            <input type="text" placeholder="Вопрос" value="${esc(q.q)}" oninput="state.faqs[${i}].q=this.value;schedulePreview()" />
            <textarea rows="2" placeholder="Ответ" oninput="state.faqs[${i}].a=this.value;schedulePreview()">${esc(q.a)}</textarea>
          </div>
        `).join("");
        body.innerHTML = `
          ${textField("Заголовок отзывов", "reviews_title")}
          ${revs}
          <button class="btn" onclick="state.reviews.push({author:'Клиент',role:'Заказ',text:'Отличный сервис!'});renderEditor();schedulePreview()">+ Добавить отзыв</button>
          <hr style="border-color:#1f2937;margin:6px 0;" />
          ${textField("Заголовок FAQ", "faq_title")}
          ${faqs}
          <button class="btn" onclick="state.faqs.push({q:'Новый вопрос?',a:'Подробный ответ.'});renderEditor();schedulePreview()">+ Добавить вопрос</button>
        `;
      } else if (currentTab === "leads") {
        body.innerHTML = `
          ${textField("Заголовок формы", "form_title")}
          ${textField("Подзаголовок формы", "form_subtitle")}
          ${textField("Текст кнопки отправки", "form_button")}
          <div class="field">
            <label>Куда отправлять заявки</label>
            <select onchange="bindInput('lead_mode', this.value); renderEditor();">
              <option value="webhook" ${state.lead_mode === "webhook" ? "selected" : ""}>Webhook / Formspree / Демо</option>
              <option value="telegram" ${state.lead_mode === "telegram" ? "selected" : ""}>Напрямую в Telegram-бот</option>
            </select>
          </div>
          ${state.lead_mode === "telegram" ? `
            ${textField("Telegram Bot Token (отдельный бот для заявок)", "tg_bot_token")}
            ${textField("Telegram Chat ID (куда слать заявки)", "tg_chat_id")}
            <div class="hint">Совет по безопасности: используйте отдельного бота только для приёма заявок (создаётся за 30 секунд в @BotFather), чтобы основной рабочий бот был изолирован.</div>
          ` : `
            ${textField("Webhook / Formspree URL (оставьте пустым для демо)", "webhook_url")}
            <div class="hint">Бесплатно можно подключить Formspree.io, Google Apps Script или собственный вебхук — тогда все заявки будут приходить без раскрытия токена в HTML.</div>
          `}
        `;
      } else if (currentTab === "saved") {
        const res = await fetch("/api/projects/list");
        const data = await res.json();
        const items = (data.projects || []).map(slug => `
          <div class="group-card" style="flex-direction:row;align-items:center;justify-content:space-between;">
            <strong>${esc(slug)}</strong>
            <div style="display:flex;gap:6px;">
              <button class="btn-mini" onclick="loadProject('${esc(slug)}')">Открыть</button>
            </div>
          </div>
        `).join("") || `<div class="hint">Пока нет сохранённых проектов. Введите имя сверху и нажмите «💾 Сохранить».</div>`;
        body.innerHTML = `
          <div class="hint">Сохранённые проекты хранятся в папке <code>projects/</code> в формате JSON. Можно делать шаблоны под разных клиентов.</div>
          ${items}
        `;
      }
    }

    init();
  </script>
</body>
</html>
"""

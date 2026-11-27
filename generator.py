"""HTML generator that produces a self-contained, responsive landing page."""

import html
import json
from typing import Any, Dict

from presets import PRESETS, THEMES


def _esc(val: Any) -> str:
    return html.escape(str(val or ""), quote=True)


def normalize_project(data: Dict[str, Any]) -> Dict[str, Any]:
    base = dict(PRESETS["service_business"])
    if isinstance(data, dict):
        for k, v in data.items():
            if v is not None:
                base[k] = v
    if base.get("theme") not in THEMES:
        base["theme"] = "indigo_dark"
    for list_key in ("stats", "features", "plans", "reviews", "faqs"):
        if not isinstance(base.get(list_key), list):
            base[list_key] = []
    return base


def render_landing_html(raw_project: Dict[str, Any]) -> str:
    p = normalize_project(raw_project)
    t = THEMES[p["theme"]]

    stats_html = "\n".join(
        f"""
        <div class="stat-card">
          <div class="stat-val">{_esc(s.get('value'))}</div>
          <div class="stat-lbl">{_esc(s.get('label'))}</div>
        </div>
        """
        for s in p["stats"][:4]
    )

    features_html = "\n".join(
        f"""
        <div class="card feature-card">
          <div class="feature-icon">{_esc(f.get('icon', '✨'))}</div>
          <h3>{_esc(f.get('title'))}</h3>
          <p>{_esc(f.get('desc'))}</p>
        </div>
        """
        for f in p["features"]
    )

    plans_html_parts = []
    for pl in p["plans"]:
        highlighted = bool(pl.get("highlighted"))
        badge = pl.get("badge", "")
        badge_html = f'<span class="plan-badge">{_esc(badge)}</span>' if badge else ""
        items = pl.get("items") or []
        items_html = "\n".join(f"<li>✓ {_esc(it)}</li>" for it in items)
        plan_name = _esc(pl.get("name"))
        plan_price = _esc(pl.get("price"))
        plans_html_parts.append(
            f"""
            <div class="card plan-card {'plan-featured' if highlighted else ''}">
              {badge_html}
              <h3>{plan_name}</h3>
              <div class="plan-price">{plan_price}</div>
              <p class="plan-desc">{_esc(pl.get('desc'))}</p>
              <ul class="plan-list">{items_html}</ul>
              <a href="#order" class="btn {'btn-primary' if highlighted else 'btn-outline'} select-plan-btn" data-plan="{plan_name} ({plan_price})">Выбрать тариф</a>
            </div>
            """
        )
    plans_html = "\n".join(plans_html_parts)

    reviews_html = "\n".join(
        f"""
        <div class="card review-card">
          <p class="review-text">«{_esc(r.get('text'))}»</p>
          <div class="review-meta">
            <strong>{_esc(r.get('author'))}</strong>
            <span>{_esc(r.get('role'))}</span>
          </div>
        </div>
        """
        for r in p["reviews"]
    )

    faqs_html = "\n".join(
        f"""
        <details class="faq-item">
          <summary>{_esc(q.get('q'))}</summary>
          <p>{_esc(q.get('a'))}</p>
        </details>
        """
        for q in p["faqs"]
    )

    plan_options = "\n".join(
        f'<option value="{_esc(pl.get("name"))} ({_esc(pl.get("price"))})">{_esc(pl.get("name"))} — {_esc(pl.get("price"))}</option>'
        for pl in p["plans"]
    )

    lead_cfg = {
        "mode": p.get("lead_mode", "webhook"),
        "webhookUrl": p.get("webhook_url", ""),
        "tgBotToken": p.get("tg_bot_token", ""),
        "tgChatId": p.get("tg_chat_id", ""),
        "brand": p.get("brand_name", "Site"),
        "contactTg": p.get("contact_telegram", ""),
    }
    lead_cfg_json = json.dumps(lead_cfg, ensure_ascii=False).replace("</", "<\\/")

    tg_handle = str(p.get("contact_telegram") or "").strip()
    tg_url = f"https://t.me/{tg_handle.lstrip('@')}" if tg_handle.startswith("@") or (tg_handle and " " not in tg_handle and "." not in tg_handle) else "#order"

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{_esc(p['brand_name'])} — {_esc(p['hero_title'])}</title>
  <meta name="description" content="{_esc(p['hero_subtitle'])}" />
  <meta property="og:title" content="{_esc(p['brand_name'])}" />
  <meta property="og:description" content="{_esc(p['hero_subtitle'])}" />
  <style>
    :root {{
      --bg: {t['bg']};
      --surface: {t['surface']};
      --surface-alt: {t['surface_alt']};
      --text: {t['text']};
      --muted: {t['muted']};
      --accent: {t['accent']};
      --accent-hover: {t['accent_hover']};
      --accent-text: {t['accent_text']};
      --border: {t['border']};
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.6;
      -webkit-font-smoothing: antialiased;
    }}
    a {{ color: inherit; text-decoration: none; }}
    .container {{ width: 100%; max-width: 1120px; margin: 0 auto; padding: 0 20px; }}
    .nav {{
      position: sticky; top: 0; z-index: 50;
      background: color-mix(in srgb, var(--bg) 85%, transparent);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
    }}
    .nav-inner {{
      display: flex; align-items: center; justify-content: space-between;
      height: 68px; gap: 16px;
    }}
    .brand {{ font-weight: 800; font-size: 1.15rem; letter-spacing: -0.02em; display: flex; align-items: center; gap: 10px; }}
    .brand-dot {{ width: 10px; height: 10px; border-radius: 50%; background: var(--accent); display: inline-block; }}
    .nav-links {{ display: flex; gap: 24px; color: var(--muted); font-size: 0.95rem; }}
    .nav-links a:hover {{ color: var(--text); }}
    .btn {{
      display: inline-flex; align-items: center; justify-content: center;
      padding: 12px 22px; border-radius: 12px; font-weight: 600; font-size: 0.95rem;
      cursor: pointer; transition: 0.2s ease; border: 1px solid transparent;
    }}
    .btn-primary {{ background: var(--accent); color: var(--accent-text); }}
    .btn-primary:hover {{ background: var(--accent-hover); transform: translateY(-1px); }}
    .btn-outline {{ border-color: var(--border); background: var(--surface); color: var(--text); }}
    .btn-outline:hover {{ border-color: var(--accent); }}
    .hero {{ padding: 72px 0 48px; text-align: center; }}
    .pill {{
      display: inline-block; padding: 6px 14px; border-radius: 999px;
      background: var(--surface-alt); border: 1px solid var(--border);
      color: var(--muted); font-size: 0.85rem; margin-bottom: 20px;
    }}
    .hero h1 {{
      font-size: clamp(2rem, 4.5vw, 3.35rem);
      line-height: 1.12; letter-spacing: -0.03em; max-width: 820px; margin: 0 auto 18px;
    }}
    .hero p {{
      font-size: 1.12rem; color: var(--muted); max-width: 650px; margin: 0 auto 30px;
    }}
    .hero-actions {{ display: flex; gap: 14px; justify-content: center; flex-wrap: wrap; }}
    .stats-grid {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 16px; margin-top: 48px;
    }}
    .stat-card {{
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 16px; padding: 20px;
    }}
    .stat-val {{ font-size: 1.75rem; font-weight: 800; color: var(--accent); }}
    .stat-lbl {{ font-size: 0.9rem; color: var(--muted); margin-top: 4px; }}
    section {{ padding: 64px 0; }}
    .section-title {{
      font-size: clamp(1.5rem, 3vw, 2.15rem); font-weight: 800;
      text-align: center; margin-bottom: 36px; letter-spacing: -0.02em;
    }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 20px; }}
    .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }}
    .card {{
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 18px; padding: 26px; position: relative;
    }}
    .feature-icon {{ font-size: 1.8rem; margin-bottom: 12px; }}
    .feature-card h3 {{ font-size: 1.15rem; margin-bottom: 8px; }}
    .feature-card p {{ color: var(--muted); font-size: 0.95rem; }}
    .plan-card {{ display: flex; flex-direction: column; }}
    .plan-featured {{ border: 2px solid var(--accent); box-shadow: 0 12px 32px -12px rgba(0,0,0,0.4); }}
    .plan-badge {{
      position: absolute; top: -12px; right: 20px; background: var(--accent);
      color: var(--accent-text); font-size: 0.75rem; font-weight: 700;
      padding: 4px 12px; border-radius: 999px;
    }}
    .plan-price {{ font-size: 2rem; font-weight: 800; margin: 10px 0 8px; }}
    .plan-desc {{ color: var(--muted); font-size: 0.92rem; margin-bottom: 18px; }}
    .plan-list {{ list-style: none; margin-bottom: 24px; flex: 1; }}
    .plan-list li {{ padding: 6px 0; font-size: 0.95rem; border-bottom: 1px solid var(--border); }}
    .plan-list li:last-child {{ border-bottom: none; }}
    .review-text {{ font-size: 1rem; margin-bottom: 16px; }}
    .review-meta {{ display: flex; flex-direction: column; font-size: 0.88rem; color: var(--muted); }}
    .review-meta strong {{ color: var(--text); }}
    .faq-wrap {{ max-width: 760px; margin: 0 auto; display: grid; gap: 12px; }}
    .faq-item {{
      background: var(--surface); border: 1px solid var(--border);
      border-radius: 14px; padding: 16px 20px;
    }}
    .faq-item summary {{ font-weight: 600; cursor: pointer; list-style: none; }}
    .faq-item p {{ color: var(--muted); margin-top: 10px; font-size: 0.95rem; }}
    .order-box {{
      max-width: 680px; margin: 0 auto; background: var(--surface);
      border: 1px solid var(--border); border-radius: 22px; padding: 34px;
    }}
    .order-box h2 {{ font-size: 1.7rem; margin-bottom: 8px; text-align: center; }}
    .order-box > p {{ color: var(--muted); text-align: center; margin-bottom: 24px; }}
    .form-grid {{ display: grid; gap: 14px; }}
    .input, select, textarea {{
      width: 100%; padding: 13px 15px; border-radius: 12px;
      border: 1px solid var(--border); background: var(--surface-alt);
      color: var(--text); font-size: 0.96rem; font-family: inherit;
    }}
    .input:focus, select:focus, textarea:focus {{ outline: 2px solid var(--accent); border-color: transparent; }}
    .status-msg {{
      margin-top: 14px; padding: 12px 14px; border-radius: 10px;
      font-size: 0.92rem; display: none;
    }}
    .status-ok {{ display: block; background: rgba(16, 185, 129, 0.15); border: 1px solid #10b981; }}
    .status-err {{ display: block; background: rgba(239, 68, 68, 0.15); border: 1px solid #ef4444; }}
    footer {{
      border-top: 1px solid var(--border); padding: 32px 0;
      color: var(--muted); font-size: 0.9rem;
    }}
    .footer-inner {{ display: flex; justify-content: space-between; flex-wrap: wrap; gap: 12px; }}
    @media (max-width: 720px) {{
      .nav-links {{ display: none; }}
      .hero {{ padding-top: 44px; }}
      .order-box {{ padding: 22px; }}
    }}
  </style>
</head>
<body>
  <header class="nav">
    <div class="container nav-inner">
      <a href="#" class="brand"><span class="brand-dot"></span>{_esc(p['brand_name'])}</a>
      <nav class="nav-links">
        <a href="#features">Преимущества</a>
        <a href="#pricing">Тарифы</a>
        <a href="#reviews">Отзывы</a>
        <a href="#faq">FAQ</a>
      </nav>
      <a href="#order" class="btn btn-primary">{_esc(p['hero_cta'])}</a>
    </div>
  </header>

  <main>
    <section class="hero">
      <div class="container">
        <div class="pill">{_esc(p['brand_badge'])}</div>
        <h1>{_esc(p['hero_title'])}</h1>
        <p>{_esc(p['hero_subtitle'])}</p>
        <div class="hero-actions">
          <a href="#order" class="btn btn-primary">{_esc(p['hero_cta'])}</a>
          <a href="#pricing" class="btn btn-outline">{_esc(p['hero_secondary_cta'])}</a>
        </div>
        <div class="stats-grid">
          {stats_html}
        </div>
      </div>
    </section>

    <section id="features">
      <div class="container">
        <h2 class="section-title">{_esc(p['features_title'])}</h2>
        <div class="grid-3">{features_html}</div>
      </div>
    </section>

    <section id="pricing">
      <div class="container">
        <h2 class="section-title">{_esc(p['pricing_title'])}</h2>
        <div class="grid-3">{plans_html}</div>
      </div>
    </section>

    <section id="reviews">
      <div class="container">
        <h2 class="section-title">{_esc(p['reviews_title'])}</h2>
        <div class="grid-2">{reviews_html}</div>
      </div>
    </section>

    <section id="faq">
      <div class="container">
        <h2 class="section-title">{_esc(p['faq_title'])}</h2>
        <div class="faq-wrap">{faqs_html}</div>
      </div>
    </section>

    <section id="order">
      <div class="container">
        <div class="order-box">
          <h2>{_esc(p['form_title'])}</h2>
          <p>{_esc(p['form_subtitle'])}</p>
          <form id="leadForm" class="form-grid">
            <input class="input" type="text" name="name" placeholder="Ваше имя" required />
            <input class="input" type="text" name="contact" placeholder="Telegram (@username) или телефон" required />
            <select name="plan" id="planSelect">
              <option value="Консультация">Нужна консультация</option>
              {plan_options}
            </select>
            <textarea class="input" name="comment" rows="3" placeholder="Комментарий или вопрос (необязательно)"></textarea>
            <button type="submit" class="btn btn-primary" id="submitBtn">{_esc(p['form_button'])}</button>
          </form>
          <div id="formStatus" class="status-msg"></div>
          <p style="text-align:center; margin-top:16px; font-size:0.88rem; color:var(--muted);">
            Или напишите напрямую: <a href="{_esc(tg_url)}" style="color:var(--accent); font-weight:600;">{_esc(p['contact_telegram'])}</a> · {_esc(p['contact_phone'])}
          </p>
        </div>
      </div>
    </section>
  </main>

  <footer>
    <div class="container footer-inner">
      <span>{_esc(p['footer_text'])}</span>
      <span>{_esc(p['contact_telegram'])} · {_esc(p['contact_phone'])}</span>
    </div>
  </footer>

  <script>
    const LEAD_CFG = {lead_cfg_json};
    document.querySelectorAll(".select-plan-btn").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        const sel = document.getElementById("planSelect");
        if (sel && btn.dataset.plan) sel.value = btn.dataset.plan;
      }});
    }});

    document.getElementById("leadForm").addEventListener("submit", async (e) => {{
      e.preventDefault();
      const btn = document.getElementById("submitBtn");
      const status = document.getElementById("formStatus");
      const fd = new FormData(e.target);
      const payload = {{
        brand: LEAD_CFG.brand,
        name: fd.get("name"),
        contact: fd.get("contact"),
        plan: fd.get("plan"),
        comment: fd.get("comment") || "-"
      }};
      btn.disabled = true;
      status.className = "status-msg";
      status.textContent = "";

      try {{
        if (LEAD_CFG.mode === "telegram" && LEAD_CFG.tgBotToken && LEAD_CFG.tgChatId) {{
          const text = [
            "🔥 Новая заявка с сайта " + payload.brand,
            "👤 Имя: " + payload.name,
            "📞 Контакт: " + payload.contact,
            "📦 Тариф: " + payload.plan,
            "💬 Комментарий: " + payload.comment
          ].join("\\n");
          const resp = await fetch("https://api.telegram.org/bot" + LEAD_CFG.tgBotToken + "/sendMessage", {{
            method: "POST",
            headers: {{ "Content-Type": "application/json" }},
            body: JSON.stringify({{ chat_id: LEAD_CFG.tgChatId, text }})
          }});
          if (!resp.ok) throw new Error("Telegram API error");
        }} else if (LEAD_CFG.webhookUrl) {{
          const resp = await fetch(LEAD_CFG.webhookUrl, {{
            method: "POST",
            headers: {{ "Content-Type": "application/json", "Accept": "application/json" }},
            body: JSON.stringify(payload)
          }});
          if (!resp.ok) throw new Error("Webhook error");
        }} else {{
          const saved = JSON.parse(localStorage.getItem("demo_leads") || "[]");
          saved.push({{ ...payload, at: new Date().toISOString() }});
          localStorage.setItem("demo_leads", JSON.stringify(saved));
        }}
        status.className = "status-msg status-ok";
        status.textContent = "✅ Заявка отправлена! Мы свяжемся с вами в ближайшее время.";
        e.target.reset();
      }} catch (err) {{
        status.className = "status-msg status-err";
        status.textContent = "⚠️ Не удалось отправить автоматически. Напишите нам напрямую: " + (LEAD_CFG.contactTg || "");
      }} finally {{
        btn.disabled = false;
      }}
    }});
  </script>
</body>
</html>
"""

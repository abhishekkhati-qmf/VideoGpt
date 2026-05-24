"""Centralized custom CSS for the premium dark UI."""

APP_CSS = """
<style>
:root {
  --bg: #060a11;
  --panel: #0f1728;
  --panel-soft: #111a31;
  --text: #e5ecf7;
  --muted: #97a9c6;
  --accent: #1dd4d7;
  --accent-2: #43d68f;
  --accent-3: #5eead4;
  --danger: #fb7185;
  --border: rgba(129, 154, 189, 0.26);
  --shadow: 0 25px 60px rgba(1, 7, 20, 0.52);
}

html, body, [class*="css"] {
  font-family: "Plus Jakarta Sans", "Manrope", "Segoe UI", sans-serif;
  color: var(--text);
}

.stApp {
  background:
    radial-gradient(circle at 15% 0%, rgba(29, 212, 215, 0.17), transparent 32%),
    radial-gradient(circle at 84% 6%, rgba(67, 214, 143, 0.14), transparent 25%),
    linear-gradient(180deg, #04070f 0%, #060a11 100%);
}

[data-testid="stSidebar"] {
  background:
    radial-gradient(circle at 40% 0%, rgba(29, 212, 215, 0.1), transparent 35%),
    linear-gradient(180deg, rgba(12, 18, 34, 0.96), rgba(8, 14, 28, 0.98));
  border-right: 1px solid var(--border);
}

.block-container {
  max-width: 1080px;
  padding-top: 1.2rem;
  padding-bottom: 2.2rem;
}

.app-brand {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.4rem 0.2rem 0.35rem;
}

.app-brand .logo {
  width: 44px;
  height: 44px;
  border-radius: 14px;
  background: linear-gradient(145deg, var(--accent), var(--accent-2));
  box-shadow: var(--shadow);
  position: relative;
  overflow: hidden;
}

.app-brand .logo:after {
  content: "";
  position: absolute;
  inset: -35% -30%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.5), transparent);
  transform: rotate(25deg);
  animation: sweep 4s linear infinite;
}

.app-brand .title {
  font-size: 1.08rem;
  font-weight: 800;
  letter-spacing: 0.02em;
}

.panel {
  background: linear-gradient(180deg, rgba(16, 25, 44, 0.82), rgba(12, 20, 37, 0.58));
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 1.1rem 1.2rem;
  box-shadow: var(--shadow);
  backdrop-filter: blur(12px);
}

.hero {
  margin-bottom: 0.9rem;
  position: relative;
  overflow: hidden;
}

.hero:before {
  content: "";
  position: absolute;
  width: 340px;
  height: 340px;
  right: -110px;
  top: -170px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(94, 234, 212, 0.2), transparent 68%);
}

.hero h1 {
  font-size: clamp(1.52rem, 3.7vw, 2.45rem);
  line-height: 1.2;
  margin-bottom: 0.5rem;
}

.hero p {
  color: var(--muted);
  margin: 0;
  max-width: 720px;
}

.eyebrow {
  display: inline-flex;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: #c6fbf4;
  border: 1px solid rgba(94, 234, 212, 0.42);
  background: rgba(18, 59, 65, 0.32);
  padding: 0.3rem 0.6rem;
  margin-bottom: 0.6rem;
}

.hero-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin-top: 0.95rem;
}

.hero-badges span {
  border-radius: 999px;
  font-size: 0.8rem;
  border: 1px solid var(--border);
  background: rgba(15, 36, 47, 0.52);
  color: #d8fbf8;
  padding: 0.28rem 0.58rem;
}

.stat-card {
  background: linear-gradient(180deg, rgba(11, 19, 34, 0.82), rgba(11, 19, 34, 0.52));
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 0.76rem 0.85rem;
  margin-bottom: 0.65rem;
}

.stat-card h3 {
  margin: 0;
  font-size: 0.78rem;
  color: #9cc9ff;
  letter-spacing: 0.08em;
}

.stat-card p {
  margin: 0.35rem 0 0;
  font-size: 0.95rem;
  font-weight: 600;
  color: #def3ff;
}

.stTextInput > div > div > input,
.stSelectbox > div > div,
.stNumberInput > div > div > input {
  background-color: rgba(11, 19, 34, 0.9) !important;
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
}

.stSlider [data-baseweb="slider"] {
  margin-top: 0.3rem;
}

.stButton button {
  border-radius: 12px !important;
  border: 1px solid rgba(29, 212, 215, 0.5) !important;
  background: linear-gradient(135deg, rgba(29, 212, 215, 0.24), rgba(67, 214, 143, 0.24)) !important;
  color: var(--text) !important;
  font-weight: 700 !important;
  transition: all 0.24s ease;
}

.stButton button:hover {
  transform: translateY(-2px);
  border-color: rgba(67, 214, 143, 0.9) !important;
  box-shadow: 0 8px 26px rgba(29, 212, 215, 0.2);
}

[data-testid="stChatMessage"] {
  border-radius: 16px;
  border: 1px solid var(--border);
  background: rgba(11, 19, 34, 0.7);
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.02);
  animation: rise 0.25s ease-out;
}

[data-testid="stChatMessage"] p {
  line-height: 1.6;
}

.token-pill {
  margin-top: 0.5rem;
  padding: 0.4rem 0.65rem;
  border-radius: 999px;
  display: inline-block;
  font-size: 0.8rem;
  border: 1px solid var(--border);
  color: var(--muted);
  background: rgba(18, 31, 52, 0.68);
}

.mini-note {
  color: var(--muted);
  font-size: 0.82rem;
  line-height: 1.45;
}

@keyframes rise {
  from { transform: translateY(4px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

@keyframes sweep {
  0% { transform: translateX(-140%) rotate(25deg); }
  100% { transform: translateX(170%) rotate(25deg); }
}

.status-ok {
  color: #6ee7b7;
  font-size: 0.9rem;
}

.status-warn {
  color: #fca5a5;
  font-size: 0.9rem;
}

@media (max-width: 768px) {
  .block-container {
    padding-top: 0.85rem;
    padding-left: 0.62rem;
    padding-right: 0.62rem;
  }

  .panel {
    border-radius: 14px;
    padding: 0.8rem;
  }

  .hero-badges {
    gap: 0.35rem;
  }

  .hero-badges span {
    font-size: 0.74rem;
  }
}
</style>
"""

"""Investment Advisor: standalone Streamlit app.  Run:  streamlit run app.py"""
import os

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import engine

st.set_page_config(page_title="Investment Advisor", page_icon="icon_helmet.png", layout="centered")

INK, SLATE, LINE = "#14202B", "#5B6B7A", "#DCE3E8"
BUY, HOLD, SELL = "#1F8A70", "#8A97A3", "#B8453A"
CARD = "#FFFFFF"
REC_COLOR = {"STRONG BUY": BUY, "BUY": BUY, "HOLD": HOLD, "SELL": SELL, "STRONG SELL": SELL}
REC_TEXT = {"STRONG BUY": "Strong buy", "BUY": "Buy", "HOLD": "Hold", "SELL": "Sell", "STRONG SELL": "Strong sell"}

HOLDINGS = ["NVDA", "MU", "SWLGX", "PLTR", "AVGO", "QQQM", "SNXFX"]

SLICE_COLORS = {
    "NVDA": "#1F8A70", "MU": "#2F6F9F", "SWLGX": "#D9A441", "PLTR": "#7A5EA8",
    "AVGO": "#C9713A", "QQQM": "#4FA3A5", "SNXFX": "#5B8C5A",
    "457 · Russell All Cap": "#34556E", "457 · Target 2055": "#8C6D4F",
}
SLICE_FALLBACK = ["#1F8A70", "#2F6F9F", "#D9A441", "#7A5EA8", "#C9713A",
                  "#4FA3A5", "#5B8C5A", "#8C6D4F", "#5B6B7A"]

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600;700&display=swap');
.stApp, .stMarkdown, .stMarkdown p, label, input, button, textarea {{
  font-family: 'Schibsted Grotesk', system-ui, sans-serif;
}}
.stApp {{ background: #F3F6F8; color: {INK}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
#MainMenu, footer {{ visibility: hidden; }}
.block-container {{ max-width: 780px; padding-top: 2rem; padding-bottom: 4rem; }}
h1 {{ font-weight: 700; letter-spacing: -0.02em; font-size: 2rem; padding-bottom: .2rem; }}
.sub {{ color: {SLATE}; margin: 0 0 1.2rem; }}
div[data-testid="stForm"] {{ border: 0; padding: 0; }}
.stTextInput input {{ background: #fff; border: 1px solid {LINE}; border-radius: 12px; padding: .75rem .95rem; font-size: 1rem; }}
.stButton > button, .stFormSubmitButton > button {{
  border-radius: 12px; border: 1px solid {LINE}; background: #fff; color: {INK}; font-weight: 600; padding: .6rem 1.1rem;
}}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {{ background: {INK}; color: #fff; border-color: {INK}; }}
.stTabs [data-baseweb="tab"] {{ font-weight: 600; }}
/* holdings quick-pick */
.hold-label {{ color: {SLATE}; font-size: .85rem; font-weight: 600; margin: 0 0 .35rem; text-transform: uppercase; letter-spacing: .04em; }}
.spark-t {{ text-align: center; font-size: .68rem; font-weight: 700; letter-spacing: .02em; }}
.conc {{ background: #FBEDEA; border: 1px solid #EFC5BC; color: #8C3A2B; border-radius: 10px; padding: .6rem .8rem; font-size: .88rem; margin: .8rem 0; }}
div[data-testid="stSegmentedControl"] {{ margin-bottom: .4rem; }}
/* hero verdict card */
.hero {{ background: {CARD}; border: 1px solid {LINE}; border-radius: 18px; padding: 1.4rem 1.5rem 1.2rem;
  margin: 1rem 0 1.2rem; box-shadow: 0 2px 10px rgba(20,32,43,.05); border-top: 5px solid {INK}; }}
.hero-top {{ display: flex; align-items: baseline; gap: .7rem; flex-wrap: wrap; }}
.hero-ticker {{ font-size: 2.4rem; font-weight: 700; letter-spacing: -0.02em; line-height: 1; }}
.hero-price {{ font-size: 1.25rem; font-weight: 600; color: {SLATE}; }}
.hero-name {{ color: {SLATE}; margin-top: .3rem; font-size: .95rem; }}
.hero-verdict {{ display: flex; align-items: center; gap: .9rem; margin-top: 1rem; flex-wrap: wrap; }}
.score-big {{ font-size: 2rem; font-weight: 700; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }}
.reason {{ color: {SLATE}; margin-top: .45rem; font-size: .95rem; }}
.meter {{ position: relative; height: 10px; border-radius: 99px; margin: 1.3rem 0 .4rem;
  background: linear-gradient(90deg, {SELL}, #C9D1D8 50%, {BUY}); }}
.marker {{ position: absolute; top: -6px; width: 22px; height: 22px; border-radius: 50%;
  background: #fff; border: 3px solid {INK}; transform: translateX(-50%); box-shadow: 0 1px 4px rgba(20,32,43,.25); }}
.meter-labels {{ display: flex; justify-content: space-between; color: {SLATE}; font-size: .8rem; }}
.stats {{ display: flex; gap: 2.2rem; margin: 1.4rem 0 1rem; flex-wrap: wrap; }}
.stat .v {{ font-size: 1.35rem; font-weight: 700; font-variant-numeric: tabular-nums; letter-spacing: -0.01em; }}
.stat .l {{ color: {SLATE}; font-size: .85rem; margin-top: .15rem; }}
.pill {{ display: inline-block; padding: .3rem .9rem; border-radius: 99px; font-size: .95rem; font-weight: 700; color: #fff; }}
/* factor cards */
.fcard {{ background: {CARD}; border: 1px solid {LINE}; border-radius: 14px; padding: .85rem 1.05rem; margin-bottom: .6rem; }}
.factor {{ display: grid; grid-template-columns: 110px 1fr; gap: .15rem 1rem; align-items: center; }}
.factor .n {{ font-weight: 700; }}
.bar {{ position: relative; height: 7px; background: #E6EBEF; border-radius: 99px; margin-top: .45rem; }}
.bar i {{ position: absolute; top: 0; height: 100%; border-radius: 99px; }}
.bar b {{ position: absolute; left: 50%; top: -3px; width: 1px; height: 13px; background: {SLATE}; opacity: .5; }}
.notes {{ grid-column: 2; color: {SLATE}; font-size: .88rem; margin-top: .25rem; }}
/* portfolio cards */
.prow {{ background: {CARD}; border: 1px solid {LINE}; border-radius: 14px; padding: .95rem 1.1rem; margin-bottom: .65rem; }}
.prow .top {{ display: flex; align-items: center; justify-content: space-between; gap: .8rem; flex-wrap: wrap; }}
.prow .t {{ font-weight: 700; font-size: 1.05rem; }}
.prow .vals {{ display: flex; gap: 1.4rem; align-items: baseline; font-variant-numeric: tabular-nums; }}
.prow .act {{ color: {SLATE}; font-size: .9rem; margin-top: .35rem; }}
.muted {{ color: {SLATE}; font-size: .85rem; }}
.fine {{ color: {SLATE}; font-size: .78rem; margin-top: 3rem; }}
.chart-card {{ background: {CARD}; border: 1px solid {LINE}; border-radius: 18px; padding: 1rem .8rem .4rem; margin-bottom: 1rem; }}
@media (max-width: 560px) {{
  .hero {{ padding: 1.1rem 1.1rem 1rem; border-radius: 15px; }}
  .hero-ticker {{ font-size: 2rem; }}
  .score-big {{ font-size: 1.6rem; }}
  .stats {{ gap: 1.3rem; }}
  .factor {{ grid-template-columns: 92px 1fr; }}
  .block-container {{ padding-top: 1.2rem; }}
}}
/* readability: bigger metrics, tabs and touch targets everywhere */
[data-testid="stMetricValue"] {{ font-size: 1.65rem; font-weight: 700; }}
.stTabs [data-baseweb="tab"] {{ font-size: 1.05rem; font-weight: 700; padding: .55rem .7rem; }}
.stButton > button, .stFormSubmitButton > button {{ min-height: 3rem; font-size: 1rem; }}
@media (max-width: 640px) {{
  html {{ font-size: 18px; }}
  .block-container {{ padding-left: .9rem; padding-right: .9rem; padding-top: 1.2rem; }}
  h1 {{ font-size: 1.7rem; }}
  [data-testid="stMetricValue"] {{ font-size: 1.45rem; }}
  .stat .v {{ font-size: 1.35rem; }}
  .stMarkdown p, .stMarkdown li {{ font-size: 1.06rem; line-height: 1.55; }}
  [data-testid="stSegmentedControl"] button {{ min-height: 3rem; font-size: 1.06rem; }}
  .hold-label {{ font-size: .95rem; }}
  .prow .t {{ font-size: 1.15rem; }}
}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ----------------------------- helpers ---------------------------------
@st.cache_data(ttl=900, show_spinner=False)
def run_analysis(ticker: str, days: int) -> dict:
    return engine.analyze(ticker, days)


def pill(rec: str) -> str:
    return f"<span class='pill' style='background:{REC_COLOR[rec]}'>{REC_TEXT[rec]}</span>"


def money(x: float) -> str:
    return f"${x:,.2f}" if x < 1000 else f"${x:,.0f}"


def headline(res: dict) -> tuple[str, str]:
    rec = res["recommendation"]
    verdict = {
        "STRONG BUY": "Strong case to buy",
        "BUY": "Leans buy",
        "HOLD": "Hold for now",
        "SELL": "Leans sell",
        "STRONG SELL": "Strong case to sell",
    }[rec]
    names = {"trend": "price trend", "momentum": "momentum", "valuation": "valuation",
             "quality": "business quality", "risk": "risk profile", "projection": "projected odds"}
    if res["type"] != "Stock":
        names["valuation"], names["quality"] = "low cost", "fund size"
    ranked = sorted(((v["score"], k) for k, v in res["factors"].items() if v["score"] is not None))
    if len(ranked) < 2:
        return verdict, "Not enough data for a full picture."
    strong = f"Strongest: {names[ranked[-1][1]]}."
    if ranked[0][0] > 0:
        return verdict, f"{strong} No clear weak spots."
    return verdict, f"{strong} Weakest: {names[ranked[0][1]]}."


def meter(composite: float) -> str:
    pos = max(0, min(100, (composite + 100) / 2))
    return (f"<div class='meter'><div class='marker' style='left:{pos}%'></div></div>"
            "<div class='meter-labels'><span>Sell</span><span>Hold</span><span>Buy</span></div>")


def factor_cards(res: dict) -> str:
    out = []
    for name, f in res["factors"].items():
        s = f["score"]
        if s is None:
            bar = "<div class='bar'><b></b></div>"
        else:
            w = abs(s) / 2 * 50
            left = 50 if s >= 0 else 50 - w
            color = BUY if s >= 0 else SELL
            bar = f"<div class='bar'><b></b><i style='left:{left}%;width:{w}%;background:{color}'></i></div>"
        notes = "; ".join(f["notes"]) if f["notes"] else "No data available"
        out.append(
            f"<div class='fcard'><div class='factor'><div class='n'>{name.title()}</div>{bar}"
            f"<div class='notes'>{notes}</div></div></div>")
    return "".join(out)


def fan_chart(res: dict) -> go.Figure:
    hist = res["history"].iloc[-180:]
    fan = res["projection"]["fan"]
    future = pd.bdate_range(hist.index[-1], periods=len(fan["p50"]) + 1)[1:]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hist.index, y=hist.values, line=dict(color=INK, width=2), name="Price"))
    fig.add_trace(go.Scatter(x=future, y=fan["p90"], line=dict(width=0), showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=future, y=fan["p10"], fill="tonexty", fillcolor="rgba(31,138,112,0.16)",
                             line=dict(width=0), name="Likely range"))
    fig.add_trace(go.Scatter(x=future, y=fan["p50"], line=dict(color=BUY, width=2, dash="dot"), name="Base case"))
    fig.add_hline(y=res["review_level"], line=dict(color=SELL, width=1, dash="dot"))
    fig.update_layout(
        height=320, margin=dict(l=0, r=0, t=8, b=0), showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False, showline=False, tickfont=dict(color=SLATE)),
        yaxis=dict(gridcolor="#E6EBEF", zeroline=False, tickfont=dict(color=SLATE), side="right"),
        font=dict(family="Schibsted Grotesk, sans-serif"),
    )
    return fig


def get_retirement() -> dict:
    try:
        return dict(st.secrets.get("retirement", {}))
    except Exception:
        return {}


@st.cache_data(ttl=3600, show_spinner=False)
def spark_data(tickers: tuple) -> dict:
    out = {}
    for t in tickers:
        try:
            s = engine.load_prices(t, period="3mo").dropna()
            out[t] = s.iloc[-60:]
        except Exception:
            out[t] = None
    return out


def sparkline_fig(s: pd.Series) -> go.Figure:
    up = s.iloc[-1] >= s.iloc[0]
    fig = go.Figure(go.Scatter(y=s.values, mode="lines",
                               line=dict(color=BUY if up else SELL, width=2)))
    fig.update_layout(height=46, margin=dict(l=2, r=2, t=4, b=2),
                      xaxis=dict(visible=False), yaxis=dict(visible=False),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      showlegend=False)
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def allocation_donut(positions: list, total: float, flag_tickers: set | None = None) -> go.Figure:
    alloc = sorted(positions, key=lambda x: -x["weight"])

    def _color(p, i):
        if p["weight"] >= 0.40 and (flag_tickers is None or p["ticker"] in flag_tickers):
            return SELL
        return SLICE_COLORS.get(p["ticker"], SLICE_FALLBACK[i % len(SLICE_FALLBACK)])

    fig = go.Figure(go.Pie(
        labels=[p["ticker"] for p in alloc],
        values=[p["value"] for p in alloc],
        hole=0.58, textinfo="percent", textposition="inside",
        textfont=dict(size=11, color="#fff"),
        marker=dict(colors=[_color(p, i) for i, p in enumerate(alloc)],
                    line=dict(color="#F3F6F8", width=2)),
        hovertemplate="%{label}: %{percent} (%{value:$,.0f})<extra></extra>"))
    fig.update_layout(
        height=290, margin=dict(l=8, r=8, t=8, b=8), showlegend=True,
        legend=dict(orientation="h", y=-0.15, font=dict(size=11)),
        paper_bgcolor="rgba(0,0,0,0)",
        annotations=[dict(
            text=f"{money(total)}<br><span style='font-size:11px;color:#5B6B7A'>total</span>",
            x=0.5, y=0.5, showarrow=False, font=dict(size=17))])
    return fig


def llm_keys() -> tuple[str | None, str | None]:
    """(claude_key, gemini_key) from session, app secrets, or environment."""
    claude = st.session_state.get("api_key") or os.getenv("ANTHROPIC_API_KEY")
    gemini = st.session_state.get("gemini_key") or os.getenv("GEMINI_API_KEY")
    if not gemini:
        try:
            gemini = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            gemini = None
    return claude, gemini


TICKER_ALIASES = {
    "NVDA": ("nvidia",), "MU": ("micron",), "SWLGX": ("schwab large cap growth",),
    "PLTR": ("palantir",), "AVGO": ("broadcom",), "QQQM": ("nasdaq 100", "nasdaq-100"),
    "SNXFX": ("schwab 1000",),
}


def _detect_ticker(ql: str) -> str | None:
    import re
    for t in HOLDINGS:
        if re.search(rf"\b{t.lower()}\b", ql):
            return t
    for t, names in TICKER_ALIASES.items():
        if any(n in ql for n in names):
            return t
    return None


def _closes(res: dict) -> list:
    hist = res.get("history")
    try:
        if hasattr(hist, "columns"):
            return [float(x) for x in hist["Close"].tolist()]
        return [float(x) for x in list(hist)]
    except Exception:
        return []


def compute_allocation(positions, res_map, amount):
    """Split `amount` across BUY/STRONG BUY holdings proportional to score,
    skipping any holding at 40%+ portfolio weight.
    Returns (rows, skipped): rows are dicts with ticker/rec/dollars/shares/score/reason."""
    cands, skipped = [], []
    for p in positions:
        r = res_map.get(p["ticker"])
        if r is None:
            continue
        if p["weight"] >= 0.40:
            skipped.append((p["ticker"], p["weight"]))
        elif r["recommendation"] in ("STRONG BUY", "BUY") and r["composite"] > 0:
            cands.append({"ticker": p["ticker"], "score": r["composite"],
                          "rec": r["recommendation"], "price": r["price"],
                          "reason": headline(r)[1]})
    if not cands:
        return [], skipped
    cands.sort(key=lambda c: -c["score"])
    total_score = sum(c["score"] for c in cands)
    alloc = [int(round(amount * c["score"] / total_score)) for c in cands]
    alloc[0] += amount - sum(alloc)
    rows = []
    for c, amt in zip(cands, alloc):
        if amt <= 0:
            continue
        rows.append({**c, "dollars": amt,
                     "shares": (amt / c["price"]) if c["price"] else 0})
    return rows, skipped


def smart_answer(q: str) -> str | None:
    """Data-backed answers that need no AI key: next-buy allocation, ticker
    outlook, and portfolio snapshot questions."""
    ql = q.lower()

    if "last question" in ql or "previous question" in ql or "earlier question" in ql:
        prev = [m["content"] for m in st.session_state.chat
                if m["role"] == "user" and m["content"] != q]
        meta = ("last question", "previous question", "earlier question")
        if prev and not any(w in prev[-1].lower() for w in meta):
            return smart_answer(prev[-1])
        if not prev:
            return ("This app starts a fresh chat on every visit, so I don't have your "
                    "earlier question here — it also can't see our conversations elsewhere. "
                    "Tap one of the instant-answer buttons above, or type the question itself "
                    "and I'll pull the live data.")

    def ensure_port():
        if st.session_state.port:
            return st.session_state.port
        built = build_portfolio(st.session_state.port_default, quiet=True)
        if built:
            st.session_state.port = built
        return built

    if any(w in ql for w in ("next buy", "allocate", "allocation", "where should i buy",
                             "what should i buy", "buy next", "invest next")):
        port = ensure_port()
        if not port:
            return None
        positions, summ, res_map = port
        import re as _re
        nums = [float(x.replace(",", "")) for x in _re.findall(r"\d[\d,]*", ql)]
        big = [n for n in nums if 100 <= n <= 1_000_000]
        amount = big[0] if big else 3000.0
        rows, skipped = compute_allocation(positions, res_map, amount)
        if not rows:
            return (f"**Next buy: hold off.** No holding currently rates BUY or better "
                    f"(or all are over the 40% line), so the plan keeps the {money(amount)} in cash for now.")
        lines = [f"**Where the next {money(amount)} goes** (split by engine score, "
                 "skipping anything at 40%+ of the portfolio):", ""]
        for c in rows:
            lines.append(f"- **{c['ticker']}** — {money(c['dollars'])} (~{c['shares']:.1f} shares) — "
                         f"score {c['score']:.0f}, {c['reason']}")
        for t, w in skipped:
            lines.append(f"- Skipped: **{t}** at {w:.0%} of the portfolio (concentration cap)")
        return "\n".join(lines)

    if any(w in ql for w in ("cost basis", "cost per share", "costs per share", "average cost",
                             "my cost", "what did i pay", "what i paid", "dollar cost")):
        try:
            saved_costs = {str(k).upper(): float(v)
                           for k, v in dict(st.secrets.get("costs", {})).items()}
        except Exception:
            saved_costs = {}
        try:
            saved = {str(k).upper(): float(v)
                     for k, v in dict(st.secrets.get("holdings", {})).items()}
        except Exception:
            saved = {}
        known = [t for t in saved if t in saved_costs]
        unknown = [t for t in saved if t not in saved_costs]
        lines = ["**Cost per share — your average cost from dollar-cost averaging**", ""]
        if known:
            lines.append("Already in the app, figured exactly from your Schwab purchase history:")
            lines += [f"- **{t}** — ${saved_costs[t]:,.2f} per share" for t in known]
            lines.append("")
        if unknown:
            lines.append("Still missing for **" + ", ".join(unknown) + "**. Those purchases predate the "
                         "24 months of Schwab history on file, so the exact figure lives in Schwab's "
                         "Gain/Loss tab — one screenshot of that tab and Bumble can load them all.")
            lines.append("")
        lines.append("Dollar-cost averaging doesn't change anything here: Schwab tracks every weekly "
                     "buy as its own lot, and the app uses your average cost (total dollars in ÷ shares). "
                     "Cost basis only drives the gain/loss display — ratings, the next-buy plan, and the "
                     "daily monitor all run on live prices.")
        return "\n".join(lines)

    t = _detect_ticker(ql)

    sell_words = ("sell", "trim", "exit", "dump", "get rid")
    act_words = sell_words + ("buy more", "buy", "add", "average down", "keep",
                              "should i hold", "hold or sell", "hold on")
    if t and any(w in ql for w in act_words):
        res = run_analysis(t, st.session_state.days)
        if res.get("error"):
            return None
        rec, comp = res["recommendation"], res["composite"]
        price = res["price"]
        port = ensure_port()
        weight, pvalue = None, None
        if port:
            for p in port[0]:
                if p["ticker"] == t:
                    weight, pvalue = p["weight"], p["value"]
        over = weight is not None and weight >= 0.40
        selling = any(w in ql for w in sell_words)
        if rec in ("SELL", "STRONG SELL"):
            stance = "TRIM or EXIT — the engine's case for this one is broken"
        elif over:
            stance = "HOLD, don't add — the risk is the position size, not the stock"
        elif rec in ("BUY", "STRONG BUY"):
            stance = "HOLD or ADD gradually — the data backs owning it"
        else:
            stance = "HOLD — no action; the score is neither a buy nor a sell signal"
        lines = [f"**{t} — direction: {stance}**", ""]
        lines.append(f"- **Rating:** {rec.title()} (score {comp:+.0f}, {res['confidence']} confidence) at {money(price)}.")
        fac = res.get("factors") or {}
        for group in ("trend", "momentum", "valuation", "quality"):
            notes = (fac.get(group) or {}).get("notes") or []
            if notes:
                lines.append(f"- **{group.title()}:** " + "; ".join(notes))
        if weight is not None:
            lines.append(f"- **Your weight:** {weight:.0%} of the brokerage ({money(pvalue)})"
                         + (" — over the 40% concentration line." if over else "."))
        try:
            costs = {str(k).upper(): float(v) for k, v in dict(st.secrets.get("costs", {})).items()}
        except Exception:
            costs = {}
        if t in costs:
            lines.append(f"- **Vs your cost:** {price / costs[t] - 1:+.1%} against your ${costs[t]:,.2f} average.")
        proj = res.get("projection") or {}
        if proj:
            lines.append(f"- **Base case:** {money(proj['base'])} over the next {proj.get('days', 30)} trading days "
                         f"(range {money(proj['bear'])}–{money(proj['bull'])}).")
        if port:
            rows, skipped = compute_allocation(port[0], port[2], 3000.0)
            mine = [r for r in rows if r["ticker"] == t]
            if mine:
                lines.append(f"- **Next-buy plan:** {t} gets {money(mine[0]['dollars'])} of a $3,000 buy.")
            elif any(s[0] == t for s in skipped):
                lines.append("- **Next-buy plan:** skipped — concentration cap.")
        lines.append("")
        if rec in ("SELL", "STRONG SELL"):
            lines.append("**Bottom line:** the data says reduce. How much and when is a judgment call — "
                         "this is a rules-based read, not a licensed advisor.")
        elif over:
            lines.append("**Bottom line:** selling here is a concentration decision, not a ratings decision. "
                         "If the size bothers you, trimming 10–15% of the position brings the weight down "
                         "without exiting a stock the data still likes.")
        elif selling and rec in ("BUY", "STRONG BUY"):
            lines.append("**Bottom line:** the data does not back selling this one right now.")
        elif rec in ("BUY", "STRONG BUY"):
            lines.append("**Bottom line:** keep feeding it through the normal DCA split — no lump move needed.")
        else:
            lines.append("**Bottom line:** leave it alone. New money ranks it below your BUY-rated holdings.")
        return "\n".join(lines)

    if any(w in ql for w in ("what should i do", "what do i do", "what next", "what's next",
                             "advice", "direction", "recommend", "guidance", "suggestions",
                             "help me decide", "what would you do", "should i sell", "should i buy")):
        return direction_answer()

    outlook_words = ("expected", "forecast", "outlook", "will it", "rise", "fall", "drop",
                     "recover", "bounce", "back up", "go up", "go down", "should i buy",
                     "should i sell", "buy more", "sell my", "hold or", "think",
                     "could", "project", "worth in", "in a year", "next year", "a year")
    if t and any(w in ql for w in outlook_words):
        days = 252 if any(w in ql for w in ("year", "12 month", "12-month")) else st.session_state.days
        res = run_analysis(t, days)
        if res.get("error"):
            return None
        price = res["price"]
        proj = res.get("projection") or {}
        fac = res.get("factors") or {}
        closes = _closes(res)
        lines = [f"**{t} at {money(price)} — {res['recommendation'].title()} "
                 f"(score {res['composite']:+.0f}, {res['confidence']} confidence)**", ""]
        moves = []
        if len(closes) >= 2:
            moves.append(f"{closes[-1] / closes[-2] - 1:+.1%} last session")
        if len(closes) >= 6:
            moves.append(f"{closes[-1] / closes[-6] - 1:+.1%} over the last 5 sessions")
        if moves:
            lines.append("Recent moves: " + " · ".join(moves) + ".")
        for group in ("trend", "momentum", "valuation", "quality"):
            notes = (fac.get(group) or {}).get("notes") or []
            if notes:
                lines.append(f"- **{group.title()}:** " + "; ".join(notes))
        if proj:
            horizon = ("One year (252 trading days)" if days == 252
                       else f"Next {proj.get('days', 30)} trading days")
            lines += ["",
                      f"**{horizon} — statistical range:** "
                      f"bear {money(proj['bear'])} · base {money(proj['base'])} · bull {money(proj['bull'])}. "
                      f"{proj.get('prob_up', 0):.0%} of simulations ended higher. "
                      "A probability range from past behavior, not a promise."]
        try:
            saved = dict(st.secrets.get("holdings", {}))
        except Exception:
            saved = {}
        shares = saved.get(t)
        if shares:
            lines += ["", f"Your position: {float(shares):,.4f} shares ≈ {money(float(shares) * price)}."]
        lines += ["", "_Nobody can know where a stock goes next — this is what the data says, not a prediction._"]
        return "\n".join(lines)

    if "portfolio" in ql and any(w in ql for w in ("how", "total", "worth", "value", "doing", "summary", "stand")):
        port = ensure_port()
        if not port:
            return None
        positions, summ, res_map = port
        top = max(positions, key=lambda p: p["value"])
        lines = ["**Portfolio snapshot**", "",
                 f"- Brokerage: **{money(summ['total_value'])}** across {len(positions)} holdings",
                 f"- Largest: **{top['ticker']}** at {money(top['value'])} ({top['weight']:.0%})"]
        ret = get_retirement()
        if ret and float(ret.get("total", 0)) > 0:
            grand = float(ret["total"]) + summ["total_value"]
            lines.append(f"- 457(b): **{money(float(ret['total']))}** — combined total **{money(grand)}**")
        if summ.get("flags"):
            lines.append("- Worth a look: " + " ".join(summ["flags"]))
        return "\n".join(lines)

    return None


def direction_answer() -> str | None:
    """Numbered direction from live portfolio data — the advice layer."""
    if st.session_state.port:
        port = st.session_state.port
    else:
        built = build_portfolio(st.session_state.port_default, quiet=True)
        if built:
            st.session_state.port = built
        port = built
    if not port:
        return None
    positions, summ, res_map = port

    def comp_of(tk):
        return (res_map.get(tk) or {}).get("composite", 0)

    lines = ["**Direction — what the data says to do next**", ""]
    n = 0
    rows, skipped = compute_allocation(positions, res_map, 3000.0)
    n += 1
    if rows:
        split = " · ".join(f"{r['ticker']} {money(r['dollars'])}" for r in rows)
        lines.append(f"{n}. **Next $3,000 buy:** {split}.")
    else:
        lines.append(f"{n}. **Next buy:** nothing qualifies right now — hold the cash.")
    top = max(positions, key=lambda p: p["weight"])
    if top["weight"] >= 0.40:
        n += 1
        r = res_map.get(top["ticker"], {})
        lines.append(f"{n}. **Biggest risk:** {top['ticker']} is {top['weight']:.0%} of the brokerage. Its rating is "
                     f"still {str(r.get('recommendation', '?')).title()} ({comp_of(top['ticker']):+.0f}), so trimming "
                     "would be a risk decision, not a ratings call — the buy plan already skips it.")
    weakest = min(positions, key=lambda p: comp_of(p["ticker"]))
    n += 1
    lines.append(f"{n}. **Weakest link:** {weakest['ticker']} — "
                 f"{str((res_map.get(weakest['ticker']) or {}).get('recommendation', '?')).title()} "
                 f"({comp_of(weakest['ticker']):+.0f}). If you wanted to raise cash or simplify, start here.")
    strongest = max(positions, key=lambda p: comp_of(p["ticker"]))
    n += 1
    lines.append(f"{n}. **Strongest:** {strongest['ticker']} ({comp_of(strongest['ticker']):+.0f}) — new money favors it.")
    ret = get_retirement()
    if ret and float(ret.get("total", 0)) > 0:
        n += 1
        lines.append(f"{n}. **457(b):** {money(float(ret['total']))} on snapshot — the $1,700/month keeps going "
                     "regardless; no change flagged.")
    lines += ["", "_The engine's read of live prices and scores — they move daily._"]
    return "\n".join(lines)


def advisor_context() -> str:
    lines = []
    try:
        saved = dict(st.secrets.get("holdings", {}))
    except Exception:
        saved = {}
    if saved:
        lines.append("Brokerage holdings (ticker: shares):")
        lines += [f"- {str(t).upper()}: {sh}" for t, sh in saved.items()]
    try:
        saved_costs = dict(st.secrets.get("costs", {}))
    except Exception:
        saved_costs = {}
    if saved_costs:
        lines.append("Cost basis per share (average cost paid):")
        lines += [f"- {str(t).upper()}: ${float(c):,.2f}" for t, c in saved_costs.items()]
    ret = get_retirement()
    if ret and float(ret.get("total", 0)) > 0:
        lines.append(
            f"457(b): ${float(ret['total']):,.0f} total — "
            f"{ret.get('russell_name', '')} {float(ret.get('russell_pct', 0)):.1%}, "
            f"{ret.get('target_name', '')} {float(ret.get('target_pct', 0)):.1%}. "
            f"Contributes ${float(ret.get('monthly', 0)):,.0f}/month.")
    if st.session_state.port:
        positions, summ, res_map = st.session_state.port
        lines.append("Latest engine scores:")
        for p in sorted(positions, key=lambda x: -x["weight"]):
            r = res_map.get(p["ticker"], {})
            lines.append(
                f"- {p['ticker']}: {r.get('recommendation', '?')} "
                f"(score {r.get('composite', 0):.0f}), {p['weight']:.1%} of brokerage, "
                f"value ${p['value']:,.0f}")
    lines.append("Monthly contributions: $3,000 to taxable brokerage (weekly DCA), $1,700 to 457(b).")
    return "\n".join(lines)


def consensus_view(res: dict):
    with st.spinner("Loading analyst consensus…"):
        try:
            cons = engine.analyst_consensus(res["ticker"])
        except Exception:
            cons = None
    if not cons:
        return
    price = cons["price"] or res["price"]
    mean = cons["mean"]
    up = mean / price - 1
    lo, hi = cons["low"], cons["high"]
    st.markdown("#### Analyst consensus — Wall Street's targets")
    st.markdown(
        "<div class='stats'>"
        f"<div class='stat'><div class='v'>{money(mean)} <span style='font-size:.9rem;color:{SLATE}'>{up:+.0%}</span></div><div class='l'>Average target vs price now</div></div>"
        + (f"<div class='stat'><div class='v'>{money(lo)} – {money(hi)}</div><div class='l'>Lowest to highest target</div></div>" if lo and hi else "")
        + (f"<div class='stat'><div class='v'>{cons['count']}</div><div class='l'>Analysts with targets</div></div>" if cons["count"] else "")
        + "</div>",
        unsafe_allow_html=True,
    )
    if cons["rec_key"]:
        st.markdown(f"<p class='muted'>Consensus rating: <b>{cons['rec_key']}</b>.</p>", unsafe_allow_html=True)
    sp = cons["split"]
    if sp:
        total = sum(sp.values())
        if total:
            st.markdown(
                f"<p class='muted'>Latest ratings: {sp.get('strongBuy', 0) + sp.get('buy', 0)} buy · "
                f"{sp.get('hold', 0)} hold · {sp.get('sell', 0) + sp.get('strongSell', 0)} sell "
                f"(of {total}).</p>",
                unsafe_allow_html=True)
        prev = cons["split_prev"]
        if prev and sum(prev.values()):
            now_buy = (sp.get("strongBuy", 0) + sp.get("buy", 0)) / total
            then_buy = (prev.get("strongBuy", 0) + prev.get("buy", 0)) / sum(prev.values())
            if abs(now_buy - then_buy) >= 0.05:
                direction = "cooled" if now_buy < then_buy else "warmed"
                st.markdown(
                    f"<p class='muted'>Sentiment has {direction} over the last two months: buys were "
                    f"{then_buy:.0%} of ratings then, {now_buy:.0%} now.</p>",
                    unsafe_allow_html=True)
    if lo and hi and price:
        spread = (hi - lo) / price
        if spread >= 0.5:
            st.markdown(
                f"<p class='muted'>Targets span {money(lo)} to {money(hi)} — a wide spread means analysts "
                "sharply disagree, and the average blends targets set at different times, some before "
                "recent news. Treat the average as the center of opinion, not a forecast.</p>",
                unsafe_allow_html=True)
    try:
        saved = dict(st.secrets.get("holdings", {}))
    except Exception:
        saved = {}
    shares = saved.get(res["ticker"])
    if shares and lo and hi:
        sh = float(shares)
        st.markdown(
            f"<p class='muted'>Your {sh:,.4f} shares at those targets: "
            f"low {money(sh * lo)} · average {money(sh * mean)} · high {money(sh * hi)}.</p>",
            unsafe_allow_html=True)
    with st.expander("How to read analyst targets"):
        st.markdown(
            "- A price target is one analyst's 12-month opinion, not a promise. Historically, targets "
            "are reached within a year only about half the time.\n"
            "- The average lags the news: an old target stays in the average until that analyst revises "
            "it, so right after big news the newest individual targets matter more than the average.\n"
            "- The low-to-high spread is the disagreement meter. A narrow spread means Wall Street "
            "roughly agrees; a wide one means it's arguing.\n"
            "- This panel is Wall Street's view. The score at the top of this page is this app's own "
            "rules-based screen, built from price and fundamentals. When the two disagree, that "
            "disagreement is itself information."
        )


def asset_view(res: dict, position: dict | None = None, ctx: str = "r"):
    p, rk = res["projection"], res["risk"]
    verdict, reason = headline(res)
    kind = res["type"] + (f" · {res['category']}" if res.get("category") else "")
    color = REC_COLOR[res["recommendation"]]
    st.markdown(
        f"<div class='hero' style='border-top-color:{color}'>"
        f"<div class='hero-top'><span class='hero-ticker'>{res['ticker']}</span>"
        f"<span class='hero-price'>{money(res['price'])}</span></div>"
        f"<div class='hero-name'>{res['name']} · {kind}</div>"
        f"<div class='hero-verdict'>{pill(res['recommendation'])}"
        f"<span class='score-big' style='color:{color}'>{res['composite']:+.0f}</span></div>"
        f"<div class='reason'>{verdict} — {reason} Confidence: {res['confidence'].lower()}.</div>"
        + meter(res["composite"]) + "</div>"
        + "<div class='stats'>"
        f"<div class='stat'><div class='v'>{money(p['base'])} <span style='font-size:.9rem;color:{SLATE}'>{p['exp_return']:+.1%}</span></div><div class='l'>Base case in {p['days']} trading days</div></div>"
        f"<div class='stat'><div class='v'>{money(p['bear'])} – {money(p['bull'])}</div><div class='l'>Likely range</div></div>"
        f"<div class='stat'><div class='v'>{p['prob_up']:.0%}</div><div class='l'>Chance of gain</div></div>"
        "</div>",
        unsafe_allow_html=True,
    )
    with st.container():
        st.markdown("<div class='chart-card'>", unsafe_allow_html=True)
        st.plotly_chart(fan_chart(res), width="stretch", config={"displayModeBar": False}, key=f"chart-{ctx}-{res['ticker']}")
        st.markdown("</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='muted'>Dotted red line: review level near {money(res['review_level'])}, where a drop is unusual enough to re-check your thesis.</div>", unsafe_allow_html=True)

    st.markdown("#### One-year outlook")
    with st.spinner("Projecting one year…"):
        res_yr = run_analysis(res["ticker"], 252)
    yp = res_yr.get("projection") or {}
    if yp and not res_yr.get("error"):
        y_price = res_yr["price"]
        st.markdown(
            "<div class='stats'>"
            f"<div class='stat'><div class='v' style='color:{SELL}'>{money(yp['bear'])}</div><div class='l'>Bear case ({yp['bear'] / y_price - 1:+.0%})</div></div>"
            f"<div class='stat'><div class='v'>{money(yp['base'])}</div><div class='l'>Base case ({yp['base'] / y_price - 1:+.0%})</div></div>"
            f"<div class='stat'><div class='v' style='color:{BUY}'>{money(yp['bull'])}</div><div class='l'>Bull case ({yp['bull'] / y_price - 1:+.0%})</div></div>"
            "</div>"
            f"<p class='muted'>{yp['prob_up']:.0%} of one-year simulations ended higher. A statistical "
            "range from the stock's own history — wider for jumpier stocks. Not a promise.</p>",
            unsafe_allow_html=True)

    consensus_view(res)

    if position:
        pl = position["unrealized_pl"]
        st.markdown(
            f"<div class='fcard' style='margin-top:1.1rem'><div style='font-weight:700;font-size:1.05rem'>Your position: {money(position['value'])}"
            + (f" ({pl:+.1%})" if pl is not None else "")
            + f"</div><div class='reason'>{position['action']}.</div></div>",
            unsafe_allow_html=True,
        )

    with st.expander("Why this call"):
        st.markdown(factor_cards(res), unsafe_allow_html=True)
        beta = rk["beta"]
        st.markdown(
            f"<div class='muted' style='margin-top:.8rem'>Volatility {rk['volatility']:.0%} a year · "
            f"worst drop {rk['max_drawdown']:.0%} · Sharpe {rk['sharpe']:.2f}"
            + (f" · beta {beta:.2f}" if beta is not None else "") + "</div>"
            if None not in (rk["volatility"], rk["max_drawdown"], rk["sharpe"]) else "",
            unsafe_allow_html=True,
        )

    key = f"report-{res['ticker']}-{p['days']}"
    btn_key = f"btn-{ctx}-{key}"
    if key in st.session_state.reports:
        st.markdown("#### Full report")
        st.markdown(st.session_state.reports[key])
    elif st.button("Write full report", key=btn_key):
        ck, gk = llm_keys()
        with st.spinner("Writing report..."):
            try:
                txt = engine.ai_asset_report(res, position, api_key=ck, gemini_key=gk)
            except Exception as e:
                txt = None
                st.error(f"Report failed: {e}")
        if txt:
            st.session_state.reports[key] = txt
            st.rerun()
        elif not (ck or gk):
            st.info("Add a free Gemini API key under Settings to write full reports.")


# ------------------------------- state ---------------------------------
for k, v in {"results": [], "reports": {}, "api_key": "", "gemini_key": "", "days": 30, "port": None,
             "hold_pick": None, "hold_pick_done": None, "chat": []}.items():
    st.session_state.setdefault(k, v)

# -------------------------------- header --------------------------------
top, gear = st.columns([5, 1])
with top:
    st.markdown("# Investment Advisor")
    st.markdown("<p class='sub'>Plain-English buy, hold and sell calls for stocks, ETFs and mutual funds.</p>", unsafe_allow_html=True)
with gear:
    with st.popover("Settings"):
        st.session_state.days = st.slider("Look ahead (trading days)", 10, 252, st.session_state.days)
        st.session_state.gemini_key = st.text_input(
            "Gemini API key (free)", type="password",
            value=st.session_state.gemini_key,
            help="Free at aistudio.google.com. Powers the Ask tab and written reports. Kept for this session.")
        st.session_state.api_key = st.text_input(
            "Anthropic API key (optional)", type="password",
            value=st.session_state.api_key or os.getenv("ANTHROPIC_API_KEY", ""),
            help="Paid alternative to Gemini. Kept for this session.")

tab_a, tab_p, tab_r, tab_q = st.tabs(["Research", "My portfolio", "My 457", "Ask"])

# -------------------------------- research -------------------------------
with tab_a:
    st.markdown("<div class='hold-label'>Your holdings — tap to analyze</div>", unsafe_allow_html=True)
    pick = st.segmented_control("Your holdings", HOLDINGS, selection_mode="single",
                               key="hold_pick", label_visibility="collapsed")
    if pick and st.session_state.hold_pick_done != pick:
        st.session_state.hold_pick_done = pick
        with st.spinner(f"Analyzing {pick}..."):
            try:
                st.session_state.results = [run_analysis(pick, st.session_state.days)]
            except Exception as e:
                st.error(f"Couldn't analyze {pick}: {e} Check the ticker symbol and try again.")

    sparks = spark_data(tuple(HOLDINGS))
    scols = st.columns(len(HOLDINGS))
    for c, t in zip(scols, HOLDINGS):
        with c:
            st.markdown(f"<div class='spark-t'>{t}</div>", unsafe_allow_html=True)
            s = sparks.get(t)
            if s is not None and len(s) > 1:
                st.plotly_chart(sparkline_fig(s), width="stretch",
                                config={"displayModeBar": False, "staticPlot": True},
                                key=f"spark-{t}")

    with st.form("search"):
        c1, c2 = st.columns([4, 1])
        raw = c1.text_input("Tickers", placeholder="AAPL, VTI, VFIAX", label_visibility="collapsed")
        go_btn = c2.form_submit_button("Analyze", type="primary", width="stretch")
    if go_btn and raw.strip():
        st.session_state.hold_pick_done = None
        results = []
        for t in [x.strip().upper() for x in raw.replace(";", ",").split(",") if x.strip()]:
            try:
                with st.spinner(f"Analyzing {t}..."):
                    results.append(run_analysis(t, st.session_state.days))
            except Exception as e:
                st.error(f"Couldn't analyze {t}: {e} Check the ticker symbol and try again.")
        st.session_state.results = results

    results = st.session_state.results
    if not results:
        st.markdown(
            f"<p class='muted' style='margin-top:1rem'>Tap one of your holdings above, or enter any ticker symbols separated by commas. "
            f"Try a stock like AAPL, an ETF like VTI or a mutual fund like VFIAX.</p>",
            unsafe_allow_html=True)
    elif len(results) == 1:
        asset_view(results[0])
    else:
        tabs = st.tabs([f"{r['ticker']}" for r in results])
        for t, r in zip(tabs, results):
            with t:
                asset_view(r)

# -------------------------------- portfolio ------------------------------
with tab_p:
    st.markdown("<p class='muted'>Enter what you own. Cost per share is your average price paid — if you only know the total you put in, use the helper under the table.</p>", unsafe_allow_html=True)
    if "port_default" not in st.session_state:
        try:
            saved = dict(st.secrets.get("holdings", {}))
        except Exception:
            saved = {}
        if saved:
            try:
                saved_costs = {str(k).upper(): float(v)
                               for k, v in dict(st.secrets.get("costs", {})).items()}
            except Exception:
                saved_costs = {}
            st.session_state.port_default = pd.DataFrame({
                "Ticker": [str(k).upper() for k in saved.keys()],
                "Shares": [float(v) for v in saved.values()],
                "Cost per share": [saved_costs.get(str(k).upper(), float("nan"))
                                   for k in saved.keys()]})
        else:
            st.session_state.port_default = pd.DataFrame({
                "Ticker": pd.Series(dtype=str), "Shares": pd.Series(dtype=float),
                "Cost per share": pd.Series(dtype=float)})
    df = st.data_editor(
        st.session_state.port_default,
        num_rows="dynamic", width="stretch", hide_index=True, key="port_editor")
    with st.expander("Don't know the cost per share? Enter the total you put in"):
        st.markdown(
            "<p class='muted'>Dollar-cost averaging means lots of small buys at different prices — you don't "
            "need any of them. If you know the total dollars you put into a holding, enter it here and the "
            "app works out your average cost per share (total ÷ shares).</p>", unsafe_allow_html=True)
        tickers_now = [str(t).strip().upper()
                       for t in st.session_state.port_default["Ticker"].dropna() if str(t).strip()]
        if tickers_now:
            hc1, hc2 = st.columns(2)
            h_tick = hc1.selectbox("Holding", tickers_now, key="cost_help_ticker")
            h_total = hc2.number_input("Total amount I put in ($)", min_value=0.0, step=100.0,
                                       key="cost_help_total")
            if st.button("Set cost from total", key="cost_help_apply"):
                rows = st.session_state.port_default
                match = rows[rows["Ticker"].astype(str).str.upper() == h_tick]
                sh = float(match.iloc[0]["Shares"]) if len(match) else 0.0
                if h_total > 0 and sh > 0:
                    st.session_state.setdefault("cost_overrides", {})[h_tick] = h_total / sh
                    st.session_state.port = None
                    st.session_state.port_tried = False
                    st.success(f"{h_tick}: {money(h_total)} ÷ {sh:,.4f} shares = "
                               f"${h_total / sh:,.2f} average cost per share — applied. "
                               "Tell Bumble in chat to make it permanent.")
                    st.rerun()
                else:
                    st.warning("Enter the total amount you put in first.")
        _ovr = st.session_state.get("cost_overrides") or {}
        if _ovr:
            st.markdown("Costs set from totals this visit: " + " · ".join(
                f"**{t}** ${c:,.2f}/sh" for t, c in _ovr.items()))
    def build_portfolio(frame, quiet=False):
        res_map, positions = {}, []
        for _, row in frame.dropna(subset=["Ticker", "Shares"]).iterrows():
            t = str(row["Ticker"]).strip().upper()
            if not t:
                continue
            try:
                if quiet:
                    res_map[t] = run_analysis(t, st.session_state.days)
                else:
                    with st.spinner(f"Analyzing {t}..."):
                        res_map[t] = run_analysis(t, st.session_state.days)
                cost = row["Cost per share"]
                ovr = (st.session_state.get("cost_overrides") or {}).get(t)
                use_cost = float(ovr) if ovr else (float(cost) if pd.notna(cost) else 0.0)
                positions.append(engine.position_view(res_map[t], float(row["Shares"]), use_cost))
            except Exception as e:
                st.error(f"Couldn't analyze {t}: {e} Check the ticker symbol and try again.")
        if positions:
            return (positions, engine.portfolio_summary(positions, res_map), res_map)
        return None

    if st.button("Review portfolio", type="primary"):
        built = build_portfolio(df)
        if built:
            st.session_state.port = built
    elif st.session_state.port is None and not st.session_state.get("port_tried"):
        st.session_state.port_tried = True
        with st.spinner("Loading your portfolio…"):
            built = build_portfolio(st.session_state.port_default, quiet=True)
        if built:
            st.session_state.port = built

    if st.session_state.port:
        positions, summ, res_map = st.session_state.port
        beta = summ["weighted_beta"]
        st.markdown(
            "<div class='stats'>"
            f"<div class='stat'><div class='v'>{money(summ['total_value'])}</div><div class='l'>Total value</div></div>"
            f"<div class='stat'><div class='v'>{'n/a' if beta is None else f'{beta:.2f}'}</div><div class='l'>Sensitivity to the market (beta)</div></div>"
            f"<div class='stat'><div class='v'>{len(positions)}</div><div class='l'>Holdings</div></div></div>",
            unsafe_allow_html=True)
        if st.button("↻ Refresh prices", key="port_refresh"):
            run_analysis.clear()
            st.session_state.port = None
            st.session_state.port_tried = False
            st.rerun()
        st.plotly_chart(allocation_donut(positions, summ["total_value"]),
                        width="stretch", config={"displayModeBar": False},
                        key="alloc-donut")
        for p in sorted(positions, key=lambda x: -x["weight"]):
            if p["weight"] >= 0.40:
                st.markdown(
                    f"<div class='conc'>⚠ {p['ticker']} is {p['weight']:.0%} of your portfolio — above the 40% concentration line.</div>",
                    unsafe_allow_html=True)
        for p in sorted(positions, key=lambda x: -x["value"]):
            pl = "" if p["unrealized_pl"] is None else f"{p['unrealized_pl']:+.1%}"
            st.markdown(
                f"<div class='prow'><div class='top'><span class='t'>{p['ticker']}</span>{pill(p['rec'])}</div>"
                f"<div class='top' style='margin-top:.35rem'><span class='vals'><span>{money(p['value'])} · {p['weight']:.0%}</span>"
                f"<span class='muted'>{pl}</span></span></div>"
                f"<div class='act'>{p['action']}</div></div>",
                unsafe_allow_html=True)
        if summ["flags"]:
            st.markdown("#### Worth a look")
            for f in summ["flags"]:
                st.markdown(f"- {f}")
        ret = get_retirement()
        if ret and float(ret.get("total", 0)) > 0:
            r_total = float(ret["total"])
            combined = [
                {"ticker": "457 · Russell All Cap",
                 "value": r_total * float(ret.get("russell_pct", 0)), "weight": 0.0},
                {"ticker": "457 · Target 2055",
                 "value": r_total * float(ret.get("target_pct", 0)), "weight": 0.0},
            ] + [{"ticker": p["ticker"], "value": p["value"], "weight": 0.0}
                 for p in positions]
            grand = r_total + summ["total_value"]
            for c in combined:
                c["weight"] = c["value"] / grand if grand else 0.0
            st.markdown("#### Total picture")
            st.plotly_chart(
                allocation_donut(combined, grand, flag_tickers={"NVDA", "MU", "PLTR", "AVGO"}),
                width="stretch", config={"displayModeBar": False}, key="alloc-total")
            nvda_w = next((c["weight"] for c in combined if c["ticker"] == "NVDA"), 0.0)
            st.markdown(
                f"<p class='muted'>Across everything tracked here, NVDA is {nvda_w:.0%} — "
                "the 457's index funds dilute the single-stock risk.</p>",
                unsafe_allow_html=True)
        st.markdown("#### Where should the next buy go?")
        buy_amt = st.number_input("Amount to allocate ($)", min_value=100, value=3000,
                                  step=100, key="buy_amt")
        alloc_rows, skipped = compute_allocation(positions, res_map, float(buy_amt))
        if not alloc_rows:
            st.markdown(
                "<p class='muted'>No buys right now — every holding is a Hold/Sell or above the "
                "40% concentration line. Sitting in cash until something earns a Buy is a valid move.</p>",
                unsafe_allow_html=True)
        else:
            for c in alloc_rows:
                st.markdown(
                    f"<div class='prow'><div class='top'><span class='t'>{c['ticker']}</span>{pill(c['rec'])}</div>"
                    f"<div class='top' style='margin-top:.35rem'><span class='vals'>"
                    f"<span>${c['dollars']:,.0f} → ~{c['shares']:.1f} shares</span></span></div>"
                    f"<div class='act'>Score {c['score']:.0f} — {c['reason']}</div></div>",
                    unsafe_allow_html=True)
            if skipped:
                st.markdown(
                    "<p class='muted'>Skipped (above 40% concentration): "
                    + ", ".join(f"{t} ({w:.0%})" for t, w in skipped) + ".</p>",
                    unsafe_allow_html=True)
        if "portfolio-report" in st.session_state.reports:
            st.markdown("#### Portfolio review")
            st.markdown(st.session_state.reports["portfolio-report"])
        elif st.button("Write portfolio review"):
            ck, gk = llm_keys()
            with st.spinner("Writing review..."):
                try:
                    txt = engine.ai_portfolio_report(positions, summ, res_map, api_key=ck, gemini_key=gk)
                except Exception as e:
                    txt = None
                    st.error(f"Review failed: {e}")
            if txt:
                st.session_state.reports["portfolio-report"] = txt
                st.rerun()
            elif not (ck or gk):
                st.info("Add a free Gemini API key under Settings to write reviews.")
        pick = st.selectbox("See details for", [p["ticker"] for p in positions])
        asset_view(res_map[pick], next(p for p in positions if p["ticker"] == pick), ctx="port")

# -------------------------------- 457 -----------------------------------
with tab_r:
    ret = get_retirement()
    if not ret or float(ret.get("total", 0)) <= 0:
        st.markdown("<p class='muted'>No 457 data saved yet.</p>", unsafe_allow_html=True)
    else:
        total = float(ret["total"])
        monthly = float(ret.get("monthly", 0))
        as_of = ret.get("as_of", "")
        r_name = ret.get("russell_name", "State Street Russell All Cap Index")
        t_name = ret.get("target_name", "CalPERS Target Retirement 2055")
        r_pct = float(ret.get("russell_pct", 0))
        t_pct = float(ret.get("target_pct", 0))
        st.markdown(
            "<div class='stats'>"
            f"<div class='stat'><div class='v'>{money(total)}</div><div class='l'>457 balance</div></div>"
            f"<div class='stat'><div class='v'>{money(monthly)}</div><div class='l'>Invested monthly</div></div>"
            f"<div class='stat'><div class='v'>{as_of}</div><div class='l'>Snapshot date</div></div></div>",
            unsafe_allow_html=True)
        slices457 = [
            {"ticker": "457 · Russell All Cap", "value": total * r_pct, "weight": r_pct},
            {"ticker": "457 · Target 2055", "value": total * t_pct, "weight": t_pct},
        ]
        st.plotly_chart(allocation_donut(slices457, total), width="stretch",
                        config={"displayModeBar": False}, key="ret-donut")
        for name, pct in ((r_name, r_pct), (t_name, t_pct)):
            st.markdown(
                f"<div class='prow'><div class='top'><span class='t' style='font-size:.95rem'>{name}</span></div>"
                f"<div class='top' style='margin-top:.35rem'><span class='vals'>"
                f"<span>{money(total * pct)} · {pct:.1%}</span></span></div>"
                f"<div class='act'>~{money(monthly * pct)}/mo at the current allocation</div></div>",
                unsafe_allow_html=True)
        st.markdown(
            "<p class='muted'>Values are a snapshot — they update when you update them. These are "
            "institutional funds with no public ticker, so the engine scores your brokerage holdings; "
            "the 457 is tracked for the full-picture view.</p>",
            unsafe_allow_html=True)

# -------------------------------- ask -------------------------------------
with tab_q:
    st.markdown(
        "<p class='muted'>Ask about your portfolio, a ticker, or where the next buy should go. "
        "Answers follow your advisor rules: structural thinking, exact numbers, risk-officer honesty.</p>",
        unsafe_allow_html=True)
    st.markdown("<p class='hold-label'>Tap for an instant answer</p>", unsafe_allow_html=True)
    for i, ex in enumerate(["What should I do next?", "Should I sell NVDA?",
                            "Will NVDA go back up?", "What could NVDA be in a year?",
                            "Where should my next buy go?", "How is my portfolio doing?"]):
        if st.button(ex, key=f"ask_ex_{i}", width="stretch"):
            with st.spinner("Checking the latest data…"):
                try:
                    a = smart_answer(ex)
                except Exception:
                    a = None
            if a:
                st.session_state.chat.append({"role": "user", "content": ex})
                st.session_state.chat.append({"role": "assistant", "content": a})
                st.rerun()
    for m in st.session_state.chat:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
    q = st.chat_input("Ask your advisor…", key="ask_box")
    if q:
        st.session_state.chat.append({"role": "user", "content": q})
        with st.chat_message("user"):
            st.markdown(q)
        ck, gk = llm_keys()
        with st.chat_message("assistant"):
            ans = None
            with st.spinner("Checking the latest data…"):
                try:
                    ans = smart_answer(q)
                except Exception:
                    ans = None
            if ans:
                st.markdown(ans)
            elif not (ck or gk):
                try:
                    ans = direction_answer()
                except Exception:
                    ans = None
                if ans:
                    st.markdown(ans)
                else:
                    ans = ("I couldn't pull your portfolio data just now. I answer best on your holdings — "
                           "tap a button above, or ask about a stock by name, like \"Should I sell NVDA?\"")
                    st.info(ans)
            else:
                with st.spinner("Thinking…"):
                    try:
                        ans = engine.ask_advisor(q, advisor_context(), api_key=ck, gemini_key=gk)
                    except Exception as e:
                        ans = None
                        st.error(f"Couldn't get an answer: {e}")
                if ans:
                    st.markdown(ans)
                else:
                    ans = "_No answer returned._"
        st.session_state.chat.append({"role": "assistant", "content": ans})

st.markdown(f"<div class='fine'>{engine.DISCLAIMER}</div>", unsafe_allow_html=True)

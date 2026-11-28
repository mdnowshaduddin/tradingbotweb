from datetime import datetime, timedelta, timezone
import random
from flask import Flask, render_template_string, request

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="bn">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Trading Signal Helper</title>
  <style>
    body {
      font-family: Arial, sans-serif;
      background: #111827;
      color: #f9fafb;
      padding: 20px;
    }
    .card {
      max-width: 500px;
      margin: auto;
      background: #1f2937;
      padding: 20px;
      border-radius: 12px;
    }
    h2 {
      margin-top: 0;
      margin-bottom: 12px;
    }
    label {
      display: block;
      margin-top: 12px;
      font-size: 14px;
      color: #d1d5db;
    }
    select, button {
      width: 100%;
      padding: 10px;
      margin-top: 6px;
      border-radius: 8px;
      border: 1px solid #374151;
      font-size: 15px;
    }
    select {
      background: #111827;
      color: #ffffff;
    }
    button {
      margin-top: 18px;
      background: #2563eb;
      color: #ffffff;
      border: none;
      font-weight: bold;
      cursor: pointer;
    }
    button:hover {
      background: #1d4ed8;
    }
    .signal-box {
      background: #111827;
      border: 1px solid #374151;
      border-radius: 8px;
      padding: 12px;
      margin-top: 12px;
    }
    .badge {
      display: inline-block;
      padding: 4px 10px;
      border-radius: 6px;
      font-weight: bold;
      margin-bottom: 6px;
    }
    .UP { background: #065f46; color: #6ee7b7; }
    .DOWN { background: #7f1d1d; color: #fca5a5; }
    .NO_TRADE { background: #78350f; color: #fcd34d; }
    .meta {
      font-size: 13px;
      color: #9ca3af;
      margin-top: 4px;
    }
    .note {
      font-size: 13px;
      color: #e5e7eb;
      margin-top: 8px;
      line-height: 1.45;
    }
  </style>
</head>
<body>
  <div class="card">
    <h2>Trading Signal Helper</h2>
    <form method="POST">
      <label>ব্রোকার সিলেক্ট করুন</label>
      <select name="broker">
        <option value="Quotex" {% if broker == "Quotex" %}selected{% endif %}>Quotex</option>
        <option value="Goldvest" {% if broker == "Goldvest" %}selected{% endif %}>Goldvest</option>
        <option value="Pocket Option" {% if broker == "Pocket Option" %}selected{% endif %}>Pocket Option</option>
      </select>

      <label>মার্কেট সিলেক্ট করুন (Real / OTC)</label>
      <select name="market_type">
        <option value="Real Market" {% if market_type == "Real Market" %}selected{% endif %}>Real Market</option>
        <option value="OTC Market" {% if market_type == "OTC Market" %}selected{% endif %}>OTC Market</option>
      </select>

      <label>সময় মোড (Time / Timer)</label>
      <select name="time_mode">
        <option value="Time" {% if time_mode == "Time" %}selected{% endif %}>Time (মার্কেট টাইম)</option>
        <option value="Timer" {% if time_mode == "Timer" %}selected{% endif %}>Timer (টাইমফ্রেম / কাউন্টডাউন)</option>
      </select>

      <label>টাইম জোন (BD / US)</label>
      <select name="market_zone">
        <option value="BD(UTC+6)" {% if market_zone == "BD(UTC+6)" %}selected{% endif %}>BD(UTC+6)</option>
        <option value="US(UTC-5)" {% if market_zone == "US(UTC-5)" %}selected{% endif %}>US(UTC-5)</option>
      </select>

      <label>টাইমফ্রেম / Timer সময়</label>
      <select name="timeframe">
        {% for tf in timeframes %}
          <option value="{{ tf }}" {% if timeframe == tf %}selected{% endif %}>{{ tf }}</option>
        {% endfor %}
      </select>

      <label>সিগন্যাল / অ্যানালাইসিস মোড</label>
      <select name="analysis_mode">
        <option value="Manual" {% if analysis_mode == "Manual" %}selected{% endif %}>Manual Signal</option>
        <option value="Auto Analyze" {% if analysis_mode == "Auto Analyze" %}selected{% endif %}>Auto Analyze (নোটসহ সাজেশন)</option>
      </select>

      <button type="submit">সিগন্যাল তৈরি করুন</button>
    </form>

    {% if signals %}
      <h3 style="margin-top: 20px;">ফলাফল</h3>
      {% for item in signals %}
        <div class="signal-box">
          <span class="badge {{ item.badge_class }}">{{ item.action }}</span>
          <div class="meta">ব্রোকার: {{ item.broker }} | মার্কেট: {{ item.market_type }} | মোড: {{ item.analysis_mode }}</div>
          <div class="meta">টাইমফ্রেম: {{ item.timeframe }} | {{ item.time_info }}</div>
          {% if item.note %}
            <div class="note">অ্যানালাইসিস নোট: {{ item.note }}</div>
          {% endif %}
        </div>
      {% endfor %}
    {% endif %}
  </div>
</body>
</html>
"""

TIMEFRAMES = ["5s", "10s", "15s", "30s", "35s", "40s", "45s", "50s", "55s", "1m", "2m", "5m"]

SECONDS_MAP = {
    "5s": 5,
    "10s": 10,
    "15s": 15,
    "30s": 30,
    "35s": 35,
    "40s": 40,
    "45s": 45,
    "50s": 50,
    "55s": 55,
    "1m": 60,
    "2m": 120,
    "5m": 300,
}

AUTO_NOTES = {
    "Real Market": {
        "UP": "Real Market-এ সাপোর্ট লেভেলের কাছাকাছি বাউন্স ও UP চাপের ইঙ্গিত—নিজের রিস্ক অনুযায়ী চার্ট যাচাই করুন।",
        "DOWN": "Real Market-এ রেজিস্ট্যান্স জোনের কাছাকাছি চাপ ও DOWN গতির ইঙ্গিত—নিজের এন্ট্রি ও রিস্ক যাচাই করুন।",
        "NO TRADE": "Real Market-এ দিক পরিষ্কার নয় বা সাইডওয়েজ মুভমেন্ট—এই সময় NO TRADE থাকাই নিরাপদ।"
    },
    "OTC Market": {
        "UP": "OTC Market-এ স্বল্পমেয়াদী সাপোর্ট থেকে UP বাউন্সের সম্ভাবনা—হঠাৎ স্পাইকের বিষয়ে সতর্ক থাকুন।",
        "DOWN": "OTC Market-এ ওপরের লেভেল থেকে DOWN পুলব্যাকের ইঙ্গিত—ছোট রিস্কে নিজের চার্ট যাচাই করুন।",
        "NO TRADE": "OTC Market-এ মুভমেন্ট অস্থির বা অস্পষ্ট—পরিষ্কার সেটআপ না পাওয়া পর্যন্ত NO TRADE থাকুন।"
    }
}


def get_current_zone_now(market_zone: str) -> datetime:
    utc_now = datetime.now(timezone.utc)
    if market_zone == "US(UTC-5)":
        return utc_now - timedelta(hours=5)
    return utc_now + timedelta(hours=6)


def get_time_label(time_mode: str, market_zone: str, timeframe: str) -> str:
    now = get_current_zone_now(market_zone)
    if time_mode == "Timer":
        sec = SECONDS_MAP.get(timeframe, 60)
        end_time = (now + timedelta(seconds=sec)).strftime("%H:%M:%S")
        return f"Timer ({timeframe}) — শুরু {now.strftime('%H:%M:%S')}, শেষ {end_time} [{market_zone}]"
    return f"Time [{market_zone}] — {now.strftime('%H:%M:%S')}"


@app.route("/", methods=["GET", "POST"])
def index():
    broker = "Quotex"
    market_type = "Real Market"
    time_mode = "Time"
    market_zone = "BD(UTC+6)"
    timeframe = "1m"
    analysis_mode = "Manual"
    signals = []

    if request.method == "POST":
        broker = request.form.get("broker", "Quotex")
        market_type = request.form.get("market_type", "Real Market")
        time_mode = request.form.get("time_mode", "Time")
        market_zone = request.form.get("market_zone", "BD(UTC+6)")
        timeframe = request.form.get("timeframe", "1m")
        analysis_mode = request.form.get("analysis_mode", "Manual")

        action = random.choice(["UP", "DOWN", "NO TRADE"])
        badge_class = "NO_TRADE" if action == "NO TRADE" else action
        time_info = get_time_label(time_mode, market_zone, timeframe)
        market_notes = AUTO_NOTES.get(market_type, AUTO_NOTES["Real Market"])
        note = market_notes[action] if analysis_mode == "Auto Analyze" else ""

        signals.append({
            "action": action,
            "badge_class": badge_class,
            "broker": broker,
            "market_type": market_type,
            "analysis_mode": analysis_mode,
            "timeframe": timeframe,
            "time_info": time_info,
            "note": note,
        })

    return render_template_string(
        HTML_TEMPLATE,
        broker=broker,
        market_type=market_type,
        time_mode=time_mode,
        market_zone=market_zone,
        timeframe=timeframe,
        timeframes=TIMEFRAMES,
        analysis_mode=analysis_mode,
        signals=signals,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

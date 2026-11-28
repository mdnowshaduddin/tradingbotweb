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
  <title>Signal Helper</title>
  <style>
    body {
      font-family: Arial, sans-serif;
      background: #111827;
      color: #f9fafb;
      padding: 20px;
    }
    .card {
      max-width: 480px;
      margin: auto;
      background: #1f2937;
      padding: 20px;
      border-radius: 12px;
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
    .BUY { background: #065f46; color: #6ee7b7; }
    .SELL { background: #7f1d1d; color: #fca5a5; }
    .WAIT { background: #78350f; color: #fcd34d; }
    .meta {
      font-size: 13px;
      color: #9ca3af;
      margin-top: 4px;
    }
    .note {
      font-size: 13px;
      color: #e5e7eb;
      margin-top: 6px;
    }
  </style>
</head>
<body>
  <div class="card">
    <h2>Trading Signal Helper</h2>
    <form method="POST">
      <label>সময় মোড (Time / Timer)</label>
      <select name="time_mode">
        <option value="Market Time" {% if time_mode == "Market Time" %}selected{% endif %}>Market Time (মার্কেট টাইম অনুযায়ী)</option>
        <option value="Timer" {% if time_mode == "Timer" %}selected{% endif %}>Timer (নিজে সিলেক্ট করা টাইমার)</option>
      </select>

      <label>Market Time জোন (Market Time সিলেক্ট করলে)</label>
      <select name="market_zone">
        <option value="BD (UTC+6)" {% if market_zone == "BD (UTC+6)" %}selected{% endif %}>BD (UTC+6)</option>
        <option value="UTC" {% if market_zone == "UTC" %}selected{% endif %}>UTC</option>
      </select>

      <label>Timer সময় (Timer সিলেক্ট করলে)</label>
      <select name="timer_duration">
        <option value="30s" {% if timer_duration == "30s" %}selected{% endif %}>30s</option>
        <option value="1m" {% if timer_duration == "1m" %}selected{% endif %}>1m</option>
        <option value="5m" {% if timer_duration == "5m" %}selected{% endif %}>5m</option>
        <option value="10m" {% if timer_duration == "10m" %}selected{% endif %}>10m</option>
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
          <span class="badge {{ item.action }}">{{ item.action }}</span>
          <div class="meta">মোড: {{ item.analysis_mode }} | {{ item.time_info }}</div>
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

AUTO_NOTES = {
    "BUY": "স্বল্পমেয়াদী সাপোর্ট লেভেলের কাছাকাছি বাউন্স ও ঊর্ধ্বমুখী চাপের ইঙ্গিত—নিজের রিস্ক অনুযায়ী যাচাই করুন।",
    "SELL": "রেজিস্ট্যান্স জোনের কাছাকাছি চাপ বা নিম্নমুখী গতি—নিজের এন্ট্রি ও রিস্ক ম্যানেজমেন্ট যাচাই করুন।",
    "WAIT": "মার্কেটে দিক পরিষ্কার নয় বা সাইডওয়েজ মুভমেন্ট—তাড়াহুড়ো না করে অপেক্ষা করাই নিরাপদ।"
}


def get_current_market_now(market_zone: str) -> datetime:
    utc_now = datetime.now(timezone.utc)
    if market_zone == "BD (UTC+6)":
        return utc_now + timedelta(hours=6)
    return utc_now


def get_time_label(time_mode: str, market_zone: str, timer_duration: str) -> str:
    now = get_current_market_now(market_zone)
    if time_mode == "Timer":
        seconds_map = {"30s": 30, "1m": 60, "5m": 300, "10m": 600}
        sec = seconds_map.get(timer_duration, 60)
        end_time = (now + timedelta(seconds=sec)).strftime("%H:%M:%S")
        return f"Timer ({timer_duration}) — শুরু {now.strftime('%H:%M:%S')}, শেষ {end_time}"
    return f"Market Time ({market_zone}) — {now.strftime('%H:%M:%S')}"


@app.route("/", methods=["GET", "POST"])
def index():
    time_mode = "Market Time"
    market_zone = "BD (UTC+6)"
    timer_duration = "1m"
    analysis_mode = "Manual"
    signals = []

    if request.method == "POST":
        time_mode = request.form.get("time_mode", "Market Time")
        market_zone = request.form.get("market_zone", "BD (UTC+6)")
        timer_duration = request.form.get("timer_duration", "1m")
        analysis_mode = request.form.get("analysis_mode", "Manual")

        action = random.choice(["BUY", "SELL", "WAIT"])
        time_info = get_time_label(time_mode, market_zone, timer_duration)
        note = AUTO_NOTES[action] if analysis_mode == "Auto Analyze" else ""

        signals.append({
            "action": action,
            "analysis_mode": analysis_mode,
            "time_info": time_info,
            "note": note,
        })

    return render_template_string(
        HTML_TEMPLATE,
        time_mode=time_mode,
        market_zone=market_zone,
        timer_duration=timer_duration,
        analysis_mode=analysis_mode,
        signals=signals,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

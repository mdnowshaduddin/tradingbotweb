from datetime import datetime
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
    body { font-family: Arial, sans-serif; background: #111827; color: #f9fafb; padding: 20px; }
    .card { max-width: 460px; margin: auto; background: #1f2937; padding: 20px; border-radius: 12px; }
    label { display: block; margin-top: 12px; font-size: 14px; color: #d1d5db; }
    select, input, button { width: 100%; padding: 10px; margin-top: 6px; border-radius: 8px; border: none; font-size: 15px; }
    select, input { background: #374151; color: #fff; }
    button { background: #10b981; color: #111827; font-weight: bold; margin-top: 18px; cursor: pointer; }
    .result { margin-top: 20px; background: #111827; padding: 15px; border-radius: 10px; border-left: 4px solid #10b981; }
    .note { margin-top: 14px; font-size: 12px; color: #9ca3af; }
  </style>
</head>
<body>
  <div class="card">
    <h2>মার্কেট সিগন্যাল ভিউয়ার</h2>
    <form method="POST">
      <label>প্ল্যাটফর্ম নির্বাচন করুন:</label>
      <select name="platform">
        <option value="Quotex" {% if platform == "Quotex" %}selected{% endif %}>Quotex</option>
        <option value="GoldVest" {% if platform == "GoldVest" %}selected{% endif %}>GoldVest</option>
        <option value="Pocket Option" {% if platform == "Pocket Option" %}selected{% endif %}>Pocket Option</option>
      </select>

      <label>মার্কেটের ধরন:</label>
      <select name="market_type">
        <option value="OTC Market" {% if market_type == "OTC Market" %}selected{% endif %}>OTC Market</option>
        <option value="Real Market" {% if market_type == "Real Market" %}selected{% endif %}>Real Market</option>
      </select>

      <label>নিজের পছন্দমতো মার্কেট / পেয়ার লিখুন বা বাছুন:</label>
      <input type="text" name="custom_market" value="{{ custom_market }}" placeholder="যেমন: EUR/USD, USD/BDT, BTC/USD" required />

      <label>কতটি সিগন্যাল চান (যেমন 5 বা 10):</label>
      <input type="number" name="count" min="1" max="20" value="{{ count }}" required />

      <button type="submit">সিগন্যাল তৈরি করুন</button>
    </form>

    {% if signals %}
      <div class="result">
        <strong>প্ল্যাটফর্ম:</strong> {{ platform }}<br>
        <strong>মার্কেট:</strong> {{ custom_market }} ({{ market_type }})<br><br>
        {% for item in signals %}
          <div>• {{ item.time }} — <strong>{{ item.signal }}</strong></div>
        {% endfor %}
      </div>
    {% endif %}

    <div class="note">
      এই পেজটি কেবল স্থানীয়/ডেমো সিগন্যাল গাইড হিসেবে কাজ করে; এটি অটো-ট্রেড করে না এবং লাভের নিশ্চয়তা দেয় না।
    </div>
  </div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    platform = "Quotex"
    market_type = "OTC Market"
    custom_market = "EUR/USD"
    count = 5
    signals = []

    if request.method == "POST":
        platform = request.form.get("platform", "Quotex")
        market_type = request.form.get("market_type", "OTC Market")
        custom_market = request.form.get("custom_market", "EUR/USD").strip() or "EUR/USD"
        count = int(request.form.get("count", 5) or 5)
        now_str = datetime.now().strftime("%I:%M:%S %p")
        choices = ["BUY", "SELL", "WAIT"]
        signals = [{"time": now_str, "signal": random.choice(choices)} for _ in range(count)]

    return render_template_string(
        HTML_TEMPLATE,
        platform=platform,
        market_type=market_type,
        custom_market=custom_market,
        count=count,
        signals=signals,
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

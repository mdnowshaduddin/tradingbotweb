from datetime import datetime
import time


def get_signal(prev_price, current_price):
  if current_price > prev_price:
    return "BUY"
  elif current_price < prev_price:
    return "SELL"
  else:
    return "WAIT"


def ask_yes_no(prompt_text):
  ans = input(prompt_text).strip().lower()
  return ans in ["1", "y", "yes", "হ্যাঁ", "on"]


def main():
  print("==========================================")
  print("     MULTI-PLATFORM TRADING SIGNAL BOT")
  print("==========================================")

  # ১. প্ল্যাটফর্ম অপশন
  print("প্ল্যাটফর্ম নির্বাচন করুন:")
  print("1. Quotex")
  print("2. GoldVest")
  print("3. Pocket Option")
  plat_choice = input("লিখুন (1, 2 অথবা 3): ").strip()

  if plat_choice == "1":
    platform = "Quotex"
  elif plat_choice == "2":
    platform = "GoldVest"
  elif plat_choice == "3":
    platform = "Pocket Option"
  else:
    platform = "Quotex"

  # ২. মার্কেট অপশন
  print("\nমার্কেট নির্বাচন করুন:")
  print("1. OTC Market")
  print("2. Real Market")
  market_choice = input("লিখুন (1 বা 2): ").strip()
  market = "OTC Market" if market_choice == "1" else "Real Market"

  # ৩. টাইম অপশন
  print("")
  show_time = ask_yes_no("সময় (Time) দেখাতে চান? (1 = হ্যাঁ, 2 = না): ")

  # ৪. টাইমার অপশন
  use_timer = ask_yes_no("টাইমার (Timer) চালু করতে চান? (1 = হ্যাঁ, 2 = না): ")
  wait_sec = 0
  if use_timer:
    try:
      wait_sec = int(input("টাইমার কত সেকেন্ড চলবে? (যেমন 10): ").strip())
    except ValueError:
      print("সঠিক সংখ্যা না দেওয়ায় ডিফল্ট ১০ সেকেন্ড ধরা হলো।")
      wait_sec = 10

  # ৫. দাম ইনপুট
  try:
    print("")
    prev_price = float(input("আগের দাম লিখুন (যেমন 100.50): ").strip())
    current_price = float(input("বর্তমান দাম লিখুন (যেমন 101.20): ").strip())
  except ValueError:
    print("সঠিক সংখ্যা লিখুন! বট বন্ধ করা হলো।")
    return

  print("\nবট চালু হয়েছে! বন্ধ করতে Ctrl + C চাপুন।\n")

  try:
    while True:
      signal = get_signal(prev_price, current_price)

      print("------------------------------------------")
      print(f"প্ল্যাটফর্ম : {platform}")
      print(f"মার্কেট   : {market}")

      if show_time:
        now_str = datetime.now().strftime("%I:%M:%S %p")
        print(f"সময়      : {now_str}")

      print(f"সিগন্যাল  : {signal}")

      if use_timer and wait_sec > 0:
        for sec in range(wait_sec, 0, -1):
          print(f"টাইমার    : {sec:02d} সেকেন্ড বাকি...", end="\r")
          time.sleep(1)
        print(" " * 42, end="\r")

      prev_price = current_price
      next_p = input(
          "নতুন দাম দিন (একই দাম রাখতে শুধু Enter চাপুন): "
      ).strip()
      if next_p != "":
        try:
          current_price = float(next_p)
        except ValueError:
          print("ভুল সংখ্যা লেখা হয়েছে, আগের দামই রাখা হলো।")

  except KeyboardInterrupt:
    print("\nবট বন্ধ করা হয়েছে।")


if __name__ == "__main__":
  main()
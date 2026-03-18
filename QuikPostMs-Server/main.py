import os
import time
import requests
from datetime import datetime

# ===== SETTINGS =====
FB_TOKEN = os.environ.get("FB_TOKEN", "")
FB_PAGE_ID = os.environ.get("FB_PAGE_ID", "")
OPENROUTER_KEY = os.environ.get("OPENROUTER_KEY", "")
CATEGORY = os.environ.get("CATEGORY", "Technology")
TONE = os.environ.get("TONE", "Professional")
LANGUAGE = os.environ.get("LANGUAGE", "Urdu")
POSTS_PER_DAY = int(os.environ.get("POSTS_PER_DAY", "2"))
# ====================

def generate_post():
    lang = "Write in Urdu only." if LANGUAGE == "Urdu" else "Write in English and Urdu both." if LANGUAGE == "Both" else "Write in English."
    prompt = f'Write a Facebook post about "{CATEGORY}". Tone: {TONE}. {lang} Keep it under 300 characters. Add relevant hashtags. Only output the post text.'

    res = requests.post("https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://quikpostms.netlify.app",
            "X-Title": "QuikPostMs"
        },
        json={
            "model": "meta-llama/llama-3-8b-instruct:free",
            "max_tokens": 300,
            "messages": [{"role": "user", "content": prompt}]
        }
    )
    return res.json()["choices"][0]["message"]["content"]

def post_to_facebook(text):
    res = requests.post(
        f"https://graph.facebook.com/{FB_PAGE_ID}/feed",
        json={"message": text, "access_token": FB_TOKEN}
    )
    return res.json()

def run():
    interval = (24 * 60 * 60) / POSTS_PER_DAY
    print(f"✅ QuikPostMs شروع ہو گیا!")
    print(f"📂 Category: {CATEGORY} | 🎭 Tone: {TONE} | 🌐 Language: {LANGUAGE}")
    print(f"📅 روزانہ {POSTS_PER_DAY} پوسٹس | ہر {interval/3600:.1f} گھنٹے میں")

    while True:
        try:
            print(f"\n⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - پوسٹ بنا رہے ہیں...")
            text = generate_post()
            print(f"✍️ پوسٹ: {text[:100]}...")
            result = post_to_facebook(text)
            if "id" in result:
                print(f"✅ Facebook پر Posted! ID: {result['id']}")
            else:
                print(f"❌ FB Error: {result}")
        except Exception as e:
            print(f"❌ Error: {e}")

        print(f"⏳ اگلی پوسٹ {interval/3600:.1f} گھنٹے میں...")
        time.sleep(interval)

if __name__ == "__main__":
    run()
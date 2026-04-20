import os
import sqlite3
import google.generativeai as genai
from dotenv import load_dotenv

# 1. Try to load the .env file
load_dotenv()

# 2. DEBUG: Check what was loaded
# We check both names just in case
api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

print(f"--- DEBUG INFO ---")
print(f"Current Directory: {os.getcwd()}")
if api_key:
    print(f"✅ Key Found: {api_key[:4]}...{api_key[-4:]}") # Shows only start/end for safety
else:
    print(f"❌ Key Found: None")
print(f"------------------")

if not api_key:
    print("FATAL ERROR: Your API key is missing. Please check your .env file.")
    exit()

# 3. SETUP AI
genai.configure(api_key=api_key)

# DEBUG: Print available models to find the right name
print("--- AVAILABLE MODELS ---")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)
print("------------------------")

# Use the most basic stable name
model = genai.GenerativeModel('models/gemini-flash-latest')
def analyze_data():
    conn = sqlite3.connect('behavior.db')
    cursor = conn.cursor()
    
    # Check if DB has data first
    cursor.execute("SELECT COUNT(*) FROM daily_logs")
    count = cursor.fetchone()[0]
    if count == 0:
        print("Wait! Your database is empty. Go to /docs and log some days first.")
        return

    cursor.execute("SELECT * FROM daily_logs WHERE completed = 0")
    failures = cursor.fetchall()
    cursor.execute("SELECT * FROM daily_logs WHERE completed = 1")
    successes = cursor.fetchall()
    conn.close()

    prompt = f"Analyze these logs for the habit 'Gym'. Fails: {failures}. Successes: {successes}. Identify the pattern."
    
    try:
        response = model.generate_content(prompt)
        print("\n--- DETECTIVE REPORT ---")
        print(response.text)
    except Exception as e:
        print(f"API Error: {e}")

if __name__ == "__main__":
    analyze_data()
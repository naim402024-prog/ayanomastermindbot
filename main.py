import os
import telebot
from flask import Flask, request
from openai import OpenAI

# 1. Setup Environment Variables
BOT_TOKEN = os.environ.get('BOT_TOKEN')
HF_TOKEN = os.environ.get('HF_TOKEN')
# This should be your Render URL (e.g., https://your-app-name.onrender.com)
RENDER_URL = os.environ.get('RENDER_URL') 

# 2. Initialize Clients
bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# Initialize Hugging Face Router via OpenAI client
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN,
)

# 3. Bot Logic
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Hello! I am your AI assistant powered by DeepSeek via Hugging Face. Ask me anything!")

@bot.message_handler(func=lambda message: True)
def echo_all(message):
    try:
        # Call the AI model
        chat_completion = client.chat.completions.create(
            model="deepseek-ai/DeepSeek-V4-Pro:novita",
            messages=[
                {"role": "user", "content": message.text},
            ],
        )
        
        # Get response content
        response_text = chat_completion.choices[0].message.content
        bot.reply_to(message, response_text)
        
    except Exception as e:
        print(f"Error: {e}")
        bot.reply_to(message, "Sorry, I encountered an error processing your request.")

# 4. Flask Routes for Render/Webhook
@app.route('/' + BOT_TOKEN, methods=['POST'])
def getMessage():
    json_string = request.get_data().decode('utf-8')
    update = telebot.types.Update.de_json(json_string)
    bot.process_new_updates([update])
    return "!", 200

@app.route("/")
def webhook():
    bot.remove_webhook()
    bot.set_webhook(url=RENDER_URL + '/' + BOT_TOKEN)
    return "Bot is running!", 200

if __name__ == "__main__":
    # Render provides the PORT environment variable automatically
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

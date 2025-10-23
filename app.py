from flask import Flask, request, jsonify
import hashlib
import hmac
import os

app = Flask(__name__)
BOT_TOKEN = "8333081199:AAF14fZgueap0PSc85wFbMZfdx1WCwbg-Pk"
BOT_USERNAME = "CarEvacuationAlertBot"

def verify_telegram_data(telegram_data):
    """Настоящая проверка хеша от Telegram"""
    try:
        received_hash = telegram_data.get('hash')
        if not received_hash:
            return False
        
        data_check = telegram_data.copy()
        del data_check['hash']
        
        data_check_string = "\n".join(
            f"{key}={value}" for key, value in sorted(data_check.items())
        )
        
        secret_key = hashlib.sha256(BOT_TOKEN.encode()).digest()
        computed_hash = hmac.new(
            secret_key, 
            data_check_string.encode(), 
            hashlib.sha256
        ).hexdigest()
        
        return computed_hash == received_hash
    except Exception as e:
        print(f"Ошибка проверки: {e}")
        return False

@app.route('/auth', methods=['POST'])
def auth():
    """Обработчик авторизации"""
    try:
        telegram_data = request.get_json()
        print("🎉 ПОЛУЧЕНЫ НАСТОЯЩИЕ ДАННЫЕ ОТ TELEGRAM:")
        print(telegram_data)
        
        if not telegram_data:
            return jsonify({"error": "No data received"}), 400
        
        if verify_telegram_data(telegram_data):
            print("✅ Хеш прошел проверку! Данные настоящие!")
            
            user_data = {
                "telegram_id": telegram_data.get('id'),
                "username": telegram_data.get('username'),
                "first_name": telegram_data.get('first_name'),
                "last_name": telegram_data.get('last_name'),
                "auth_date": telegram_data.get('auth_date'),
                "hash": telegram_data.get('hash')
            }
            
            print("📊 В нужном формате:")
            print(user_data)
            
            return jsonify({
                "status": "success", 
                "user": user_data,
                "message": "Настоящая авторизация успешна!"
            })
        else:
            print("❌ Хеш не прошел проверку!")
            return jsonify({"error": "Invalid authentication"}), 400
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/')
def home():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Telegram Auth</title>
        <style>
            body { font-family: Arial; max-width: 600px; margin: 50px auto; padding: 20px; text-align: center; }
        </style>
    </head>
    <body>
        <h1>🔐 Telegram Auth Test</h1>
        <p>Бот: @CarEvacuationAlertBot</p>
        
        <script async src="https://telegram.org/js/telegram-widget.js?22"
            data-telegram-login="CarEvacuationAlertBot"
            data-size="large"
            data-auth-url="https://your-domain.com/auth"
            data-request-access="write">
        </script>
        
        <p>После авторизации данные появятся в консоли</p>
    </body>
    </html>
    '''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
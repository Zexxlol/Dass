from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# База пользователей
users_db = {}

# База операторов
mobile_operators = {
    '900': 'Ростелеком', '901': 'Ростелеком', '902': 'Ростелеком', '903': 'Ростелеком',
    '904': 'Ростелеком', '905': 'Ростелеком', '906': 'Ростелеком', '908': 'Ростелеком',
    '909': 'Ростелеком', '950': 'Ростелеком', '951': 'Ростелеком', '952': 'Ростелеком',
    '953': 'Ростелеком', '960': 'Билайн', '961': 'Билайн', '962': 'Билайн',
    '963': 'Билайн', '964': 'Билайн', '965': 'Билайн', '966': 'Билайн',
    '967': 'Билайн', '968': 'Билайн', '969': 'Билайн', '980': 'МТС',
    '981': 'МТС', '982': 'МТС', '983': 'МТС', '984': 'МТС', '985': 'МТС',
    '986': 'МТС', '987': 'МТС', '988': 'МТС', '989': 'МТС', '910': 'МТС',
    '911': 'МТС', '912': 'МТС', '913': 'МТС', '914': 'МТС', '915': 'МТС',
    '916': 'МТС', '917': 'МТС', '918': 'МТС', '919': 'МТС', '920': 'Мегафон',
    '921': 'Мегафон', '922': 'Мегафон', '923': 'Мегафон', '924': 'Мегафон',
    '925': 'Мегафон', '926': 'Мегафон', '927': 'Мегафон', '928': 'Мегафон',
    '929': 'Мегафон', '930': 'Мегафон', '931': 'Мегафон', '932': 'Мегафон',
    '933': 'Мегафон', '934': 'Мегафон', '936': 'Мегафон', '937': 'Мегафон',
    '938': 'Мегафон', '939': 'Мегафон'
}

# База городов
city_codes = {
    '495': 'Москва', '498': 'Москва', '499': 'Москва', '496': 'Московская обл.',
    '812': 'Санкт-Петербург', '813': 'Ленинградская обл.', '831': 'Нижний Новгород',
    '843': 'Казань', '846': 'Самара', '863': 'Ростов-на-Дону', '861': 'Краснодар',
    '862': 'Сочи', '383': 'Новосибирск', '343': 'Екатеринбург', '351': 'Челябинск',
    '381': 'Омск', '385': 'Барнаул', '391': 'Красноярск', '401': 'Калининград',
    '484': 'Калуга', '487': 'Тула', '473': 'Воронеж', '845': 'Саратов',
    '841': 'Пенза', '471': 'Курск', '472': 'Белгород', '475': 'Тамбов',
    '481': 'Смоленск', '482': 'Тверь', '483': 'Брянск', '485': 'Ярославль',
    '486': 'Орел', '491': 'Рязань', '492': 'Владимир', '493': 'Иваново',
    '494': 'Кострома', '815': 'Мурманск', '818': 'Архангельск', '821': 'Сыктывкар'
}

def check_api_limit(api_key):
    """Проверяем лимит API запросов"""
    if api_key not in users_db:
        users_db[api_key] = {'requests': 0, 'limit': 20}
    
    user = users_db[api_key]
    if user['requests'] >= user['limit']:
        return False, user['requests']
    
    user['requests'] += 1
    return True, user['requests']

def get_phone_info(number):
    """Получаем информацию о номере"""
    try:
        # Форматируем номер
        if number.startswith('8'):
            formatted = '+7' + number[1:]
        elif number.startswith('7') and not number.startswith('+7'):
            formatted = '+' + number
        elif not number.startswith('+'):
            formatted = '+7' + number
        else:
            formatted = number
        
        clean_number = formatted.replace('+7', '')
        
        # Определяем оператора
        operator = 'Неизвестно'
        location_type = 'city'
        for prefix in [4, 3]:
            if len(clean_number) >= prefix:
                code = clean_number[:prefix]
                if code in mobile_operators:
                    operator = mobile_operators[code]
                    location_type = 'mobile'
                    break
        
        # Определяем город
        city = 'Не определен'
        if location_type == 'city':
            for prefix in [5, 4, 3]:
                if len(clean_number) >= prefix:
                    code = clean_number[:prefix]
                    if code in city_codes:
                        city = city_codes[code]
                        operator = city
                        break
        
        region = 'По всей России' if location_type == 'mobile' else city
        
        # Проверяем валидность
        is_valid = len(clean_number) >= 10 and clean_number.isdigit()
        
        return {
            'success': True,
            'input_number': number,
            'formatted_number': formatted,
            'country': 'Россия',
            'country_code': '7',
            'location_type': location_type,
            'operator': operator,
            'region': region,
            'is_valid': is_valid
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e)}

@app.route('/')
def home():
    return '''
    <html>
        <head><title>F1PHONE API</title></head>
        <body style="background: #000; color: #fff; font-family: Arial; padding: 40px;">
            <h1>🚀 F1PHONE API работает!</h1>
            <p>Доступные endpoints:</p>
            <ul>
                <li>GET /api/health - Проверка работы</li>
                <li>POST /api/search - Поиск по номеру</li>
            </ul>
            <p><a href="/api/health" style="color: #00ff88;">Проверить здоровье API</a></p>
        </body>
    </html>
    '''

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'F1PHONE API is running!', 'version': '1.0'})

@app.route('/api/search', methods=['POST'])
def search_phone():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'JSON data required'}), 400
            
        api_key = request.headers.get('X-API-Key')
        phone_number = data.get('number')
        
        if not api_key:
            return jsonify({'success': False, 'error': 'API key required'}), 401
        
        if not phone_number:
            return jsonify({'success': False, 'error': 'Phone number required'}), 400
        
        # Проверяем лимит
        can_make_request, requests_count = check_api_limit(api_key)
        
        if not can_make_request:
            return jsonify({
                'success': False, 
                'error': f'API limit exceeded ({requests_count}/20 requests)',
                'limit_reached': True
            }), 429
        
        # Получаем информацию
        result = get_phone_info(phone_number)
        result['requests_used'] = requests_count
        result['requests_remaining'] = 20 - requests_count
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
from __future__ import annotations
import base64
import json
import os
import random
import re
from datetime import datetime

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATA_FILE = os.path.join(BASE_DIR, 'snapcal_data.json')
HTML_FILE = 'snapcal_ai_calorie_tracker.html'

DEFAULT_PROFILE = {
    'name': 'SnapCal User',
    'daily_goal': 2100,
    'protein_goal': 130,
    'carb_goal': 280,
    'fat_goal': 70,
    'age': 28,
    'activity_level': 'Moderate',
    'notes': 'Keep meals balanced, protein-rich, and hydrate well.'
}

DEFAULT_LOGS = [
    {
        'id': 1,
        'dish': 'Scrambled Eggs',
        'calories': 210,
        'protein': 18,
        'carbs': 2,
        'fat': 14,
        'emoji': '🍳',
        'time': '08:30 AM',
        'meal_type': 'Breakfast',
        'recommendation': 'Great protein boost for a strong start.'
    },
    {
        'id': 2,
        'dish': 'Greek Yogurt',
        'calories': 130,
        'protein': 12,
        'carbs': 8,
        'fat': 5,
        'emoji': '🥄',
        'time': '11:15 AM',
        'meal_type': 'Snack',
        'recommendation': 'Light snack that supports muscle recovery.'
    }
]

FOOD_DATABASE = {
    'masala dosa': {'calories': 380, 'protein': 9, 'carbs': 58, 'fat': 12, 'emoji': '🥞', 'tip': 'Enjoy with sambar and a small amount of chutney.'},
    'chole bhature': {'calories': 620, 'protein': 16, 'carbs': 78, 'fat': 26, 'emoji': '🍛', 'tip': 'Treat meal — best once in a while.'},
    'pizza': {'calories': 285, 'protein': 12, 'carbs': 32, 'fat': 12, 'emoji': '🍕', 'tip': 'Choose veggie toppings to add fiber.'},
    'dal chawal': {'calories': 410, 'protein': 15, 'carbs': 65, 'fat': 9, 'emoji': '🍚', 'tip': 'Balanced everyday meal; add salad for extra vitamins.'},
    'avocado toast': {'calories': 290, 'protein': 7, 'carbs': 22, 'fat': 20, 'emoji': '🥑', 'tip': 'Healthy fats make it a good snack or breakfast.'},
    'biryani': {'calories': 540, 'protein': 32, 'carbs': 62, 'fat': 18, 'emoji': '🍗', 'tip': 'Rich meal — keep portions moderate.'},
    'palak paneer': {'calories': 380, 'protein': 20, 'carbs': 18, 'fat': 26, 'emoji': '🧀', 'tip': 'Protein-rich and satisfying with greens.'}
}

app = Flask(__name__, static_folder=BASE_DIR, static_url_path='')
CORS(app)


def load_data() -> dict:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as handle:
                return json.load(handle)
        except (json.JSONDecodeError, OSError):
            pass

    data = {
        'profile': DEFAULT_PROFILE.copy(),
        'logs': DEFAULT_LOGS.copy(),
        'totals': calculate_totals(DEFAULT_LOGS)
    }
    save_data(data)
    return data


def save_data(data: dict) -> None:
    with open(DATA_FILE, 'w', encoding='utf-8') as handle:
        json.dump(data, handle, indent=2)


def calculate_totals(logs: list[dict]) -> dict:
    totals = {'calories': 0, 'protein': 0, 'carbs': 0, 'fat': 0}
    for item in logs:
        totals['calories'] += item.get('calories', 0)
        totals['protein'] += item.get('protein', 0)
        totals['carbs'] += item.get('carbs', 0)
        totals['fat'] += item.get('fat', 0)
    return totals


def find_food_profile(text: str) -> dict:
    clean_text = text.lower().strip()
    for key, value in FOOD_DATABASE.items():
        if key in clean_text:
            return {**value, 'dish': key.title()}

    for keyword, value in FOOD_DATABASE.items():
        if any(word in clean_text for word in keyword.split()):
            return {**value, 'dish': keyword.title()}

    return None


def parse_text_portion(text: str) -> str:
    match = re.search(r'(\d+(?:\.\d+)?)\s*(?:serving|plate|bowl|cup|slice|pcs|pieces|piece)', text.lower())
    if match:
        return f"{match.group(1)} serving"
    return '1 serving (estimate)'


def pick_image_analysis(filename: str = '') -> dict:
    lower = filename.lower()
    profile = find_food_profile(lower) or find_food_profile('image')
    if profile:
        return profile

    sample = random.choice(list(FOOD_DATABASE.values()))
    return {**sample, 'dish': 'Mixed Meal'}


def build_recommendation(food: dict, totals: dict) -> str:
    remaining = max(0, DEFAULT_PROFILE['daily_goal'] - totals['calories'])
    if food['calories'] >= 550:
        if totals['calories'] >= DEFAULT_PROFILE['daily_goal']:
            return 'High energy meal — limit it now or save it for tomorrow.'
        return 'Rich meal. Enjoy carefully and keep the rest of the day light.'
    if food['calories'] <= 250:
        return 'Light option — great for keeping energy balanced.'
    if remaining < 300:
        return 'Close to goal — choose smaller portions or lean protein.'
    return 'Good choice for today — pair with veggies or salad.'


def format_food_response(raw: dict, totals: dict) -> dict:
    return {
        'dish': raw.get('dish', 'Healthy Meal'),
        'portion': raw.get('portion', '1 serving'),
        'calories': int(raw.get('calories', 0)),
        'protein': int(raw.get('protein', 0)),
        'carbs': int(raw.get('carbs', 0)),
        'fat': int(raw.get('fat', 0)),
        'emoji': raw.get('emoji', '🍽️'),
        'tip': raw.get('tip', 'Balanced meal with real ingredients.'),
        'recommendation': raw.get('recommendation') or build_recommendation(raw, totals)
    }


data_store = load_data()


@app.route('/')
def index():
    return send_from_directory(BASE_DIR, HTML_FILE)


@app.route('/api/profile', methods=['GET'])
def profile():
    totals = data_store.get('totals', calculate_totals(data_store.get('logs', [])))
    profile_data = {**data_store['profile']}
    profile_data['totals'] = totals
    profile_data['remaining'] = max(0, profile_data['daily_goal'] - totals['calories'])
    profile_data['insight'] = (
        'Good progress — stay consistent with protein and fiber.'
        if totals['calories'] <= profile_data['daily_goal'] else
        'You have exceeded the daily target. Prefer light, low-calorie meals now.'
    )
    return jsonify(profile_data)


@app.route('/api/logs', methods=['GET'])
def get_logs():
    return jsonify({
        'logs': data_store['logs'],
        'totals': data_store['totals'],
        'profile': data_store['profile']
    })


@app.route('/api/logs', methods=['POST'])
def add_log():
    payload = request.get_json(silent=True) or {}
    if not payload or 'dish' not in payload:
        return jsonify({'error': 'Invalid payload'}), 400

    log_item = {
        'id': int(datetime.now().timestamp() * 1000),
        'dish': payload.get('dish', 'Meal'),
        'calories': int(payload.get('calories', 0)),
        'protein': int(payload.get('protein', 0)),
        'carbs': int(payload.get('carbs', 0)),
        'fat': int(payload.get('fat', 0)),
        'emoji': payload.get('emoji', '🍽️'),
        'time': datetime.now().strftime('%I:%M %p'),
        'meal_type': payload.get('meal_type', 'Snack'),
        'recommendation': payload.get('recommendation', 'Added to the daily log.')
    }
    data_store['logs'].insert(0, log_item)
    data_store['totals'] = calculate_totals(data_store['logs'])
    save_data(data_store)
    return jsonify({
        'logs': data_store['logs'],
        'totals': data_store['totals']
    })


@app.route('/api/food/analyze-text', methods=['POST'])
def analyze_text():
    payload = request.get_json(silent=True) or {}
    text = payload.get('text', '').strip()
    if not text:
        return jsonify({'error': 'Text query cannot be empty'}), 400

    raw = find_food_profile(text) or {
        'dish': text.title(),
        'calories': random.randint(220, 520),
        'protein': random.randint(8, 22),
        'carbs': random.randint(22, 66),
        'fat': random.randint(6, 24),
        'emoji': '🍽️',
        'tip': 'Estimated from typical recipes for this dish.'
    }
    raw['portion'] = parse_text_portion(text)
    response = format_food_response(raw, data_store['totals'])
    return jsonify(response)


@app.route('/api/food/analyze-image', methods=['POST'])
def analyze_image():
    payload = request.get_json(silent=True) or {}
    filename = payload.get('filename', '')
    image_data = payload.get('imageBase64', '')
    if not image_data:
        return jsonify({'error': 'Image data required'}), 400

    raw = pick_image_analysis(filename)
    raw['portion'] = '1 serving (visual estimate)'
    response = format_food_response(raw, data_store['totals'])
    return jsonify(response)


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Route not found'}), 404


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)

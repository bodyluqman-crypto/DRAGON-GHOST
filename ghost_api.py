from flask import Flask, request, jsonify
from datetime import datetime
from utils import logger, APIValidator
from account_handler import SingleAccountPool
from config import Config

app = Flask(__name__)
account_pool = SingleAccountPool()

api_stats = {
    'start_time': datetime.now(),
    'total_requests': 0,
    'successful_ghost_attacks': 0,
    'failed_attacks': 0,
    'main_account': Config.MAIN_ACCOUNT_ID
}

@app.before_request
def before_request():
    api_stats['total_requests'] += 1
    
    if not APIValidator.check_api_status():
        return jsonify({
            'status': 'error',
            'message': 'API has expired. Please contact administrator.'
        }), 403

@app.route('/')
def home():
    return jsonify({
        'status': 'success',
        'message': '🚀 DRAGON Ghost API is running',
        'version': '2.0',
        'author': 'DRAGON',
        'account': Config.MAIN_ACCOUNT_ID,
        'uptime': str(datetime.now() - api_stats['start_time'])
    })

@app.route('/api/ghost/attack', methods=['POST'])
def ghost_attack():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'status': 'error',
                'message': 'No JSON data provided'
            }), 400
        
        team_code = data.get('team_code')
        ghost_name = data.get('ghost_name', 'DRAGON Ghost')
        
        if not team_code:
            return jsonify({
                'status': 'error',
                'message': 'Team code is required'
            }), 400
        
        if not APIValidator.validate_team_code(team_code):
            return jsonify({
                'status': 'error',
                'message': 'Invalid team code'
            }), 400
        
        success, message = account_pool.send_single_ghost_attack(team_code, ghost_name)
        
        if success:
            api_stats['successful_ghost_attacks'] += 1
            return jsonify({
                'status': 'success',
                'message': message,
                'team_code': team_code,
                'ghost_name': ghost_name,
                'account': Config.MAIN_ACCOUNT_ID
            })
        else:
            api_stats['failed_attacks'] += 1
            return jsonify({
                'status': 'error',
                'message': message
            }), 500
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({
            'status': 'error',
            'message': 'Internal server error'
        }), 500

@app.route('/api/status', methods=['GET'])
def status():
    return jsonify({
        'status': 'success',
        'stats': api_stats,
        'account': Config.MAIN_ACCOUNT_ID,
        'active': True
    })

if __name__ == '__main__':
    logger.info("🚀 Starting DRAGON Ghost API...")
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)
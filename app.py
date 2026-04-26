from flask import Flask, render_template, jsonify, request
import requests

app = Flask(__name__)

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "phi3" 

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_content/<int:level>')
def get_content(level):
    # Dynamic level logic: Level 1 = 1 char, Level 2 = 2 chars, etc.
    # Level 1-2: Home row focus
    # Level 3+: Full keyboard (lowercase)
    
    level_configs = {
        1: {"count": 20, "chars": "asdfjkl;", "desc": "single letters"},
        2: {"count": 15, "chars": "asdfjkl;qwertyuiop", "desc": "2-letter strings"},
        3: {"count": 12, "chars": "abcdefghijklmnopqrstuvwxyz", "desc": "3-letter strings"},
        4: {"count": 10, "chars": "abcdefghijklmnopqrstuvwxyz", "desc": "4-letter strings"}
    }
    
    config = level_configs.get(level, level_configs[4])
    char_len = level # Level 1 = 1, Level 2 = 2, etc.

    prompt = (
        f"Generate {config['count']} random strings. "
        f"Each string must be exactly {char_len} characters long. "
        f"Use only these characters: {config['chars']}. "
        f"STRICT RULE: All lowercase, no capital letters. "
        f"Separate each string with a single space."
    )
    
    try:
        response = requests.post(OLLAMA_URL, json={
            "model": MODEL_NAME,
            "prompt": f"System: Act as a typing tutor. Output only the requested strings. {prompt}",
            "stream": False
        }, timeout=15)
        
        # Ensure lowercase and clean spacing
        text = response.json().get('response', '').lower().strip()
        text = " ".join(text.split())
        return jsonify({"content": text})
    except:
        # Fallbacks follow the same rule: Level 1 (1 char), Level 2 (2 chars), etc.
        fallbacks = {
            1: "a s d f j k l s a d f j k l s a d f j k",
            2: "as df jk la qw er ty ui op as df jk la qw er",
            3: "cat dog bat fox hen pig sun run fly sky bin cup",
            4: "star moon fire wind rain land ship fish bird tree"
        }
        return jsonify({"content": fallbacks.get(level)})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
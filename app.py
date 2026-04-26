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
    # Mapping levels to specific teaching goals
    # Levels 1-3: Single letters by row (20 words each)
    # Levels 4-6: 2-letter combos by row (15 words each)
    # Levels 7+: Real words
    
    if level == 1:
        chars, length, count = "asdfghjkl", 1, 20  # Home Row
    elif level == 2:
        chars, length, count = "qwertyuiop", 1, 20 # Top Row
    elif level == 3:
        chars, length, count = "zxcvbnm", 1, 20    # Bottom Row
    elif level == 4:
        chars, length, count = "asdfghjkl", 2, 15  # Home Row Combo
    elif level == 5:
        chars, length, count = "qwertyuiop", 2, 15 # Top Row Combo
    elif level == 6:
        chars, length, count = "zxcvbnm", 2, 15    # Bottom Row Combo
    else:
        # Level 7 and above: Real English words
        chars, length, count = "abcdefghijklmnopqrstuvwxyz", "short", 15

    if level <= 6:
        prompt = (
            f"Generate {count} random strings. Each string must be exactly {length} characters long. "
            f"Use ONLY these characters: {chars}. Separate each with a space. Output ONLY the strings."
        )
    else:
        prompt = (
            f"Generate {count} simple, real English dictionary words for a child. "
            f"All lowercase. Separate with spaces. Output ONLY the words."
        )

    try:
        response = requests.post(OLLAMA_URL, json={
            "model": MODEL_NAME,
            "prompt": f"System: You are a typing tutor. {prompt}",
            "stream": False
        }, timeout=15)
        
        text = response.json().get('response', '').lower().strip()
        import re
        text = re.sub(r'[^a-z\s]', '', text) 
        return jsonify({"content": text})
    except:
        # Fallback logic to keep the game running if Ollama is slow
        fallbacks = {
            1: "a s d f g h j k l s d f g h j k l a s d",
            2: "q w e r t y u i o p q w e r t y u i o p",
            3: "z x c v b n m z x c v b n m z x c v b",
            4: "as df gh jk la sd fg hj kl as df gh jk la",
            5: "qw er ty ui op we rt yu io qe wr ty ui op",
            6: "zx cv bn nm xc vb bn nm zx cv bn nm xc vb"
        }
        return jsonify({"content": fallbacks.get(level, "apple ball cat dog egg fish goat")})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
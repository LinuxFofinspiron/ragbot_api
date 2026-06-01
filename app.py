from flask import Flask, request, jsonify
from flask_cors import CORS
import os

from rag.conversation import converse as rag_converse
from rag.conversation import delete_embeddings_for_file
from rag.ingestion import ingest_pdf

from bot.bot import *

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "./uploads"
METADATA_FILE = "./metadata.csv"

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Helper function to get documents for a specific botID
def get_documents_for_bot(botID):
    documents = []
    if os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, 'r') as meta_file:
            for line in meta_file:
                filename, associated_botID = line.strip().split('###')
                if associated_botID == botID:
                    documents.append(filename)
    return documents

# Welcome route
@app.route('/')
def index():
    return jsonify({
        "message": "Welcome to the DSTI RAGBot API v0.0.0"
    })


# Routes for managing bots

# Get all bots
@app.route('/bots', methods=['GET'])
def get_bots():
    bots = Bot.load_all()
    return jsonify({
        "success": True,
        "bots": bots
    }), 200

# Get a specific bot by ID
@app.route('/bots/<bot_id>', methods=['GET'])
def get_bot(bot_id):
    bot = Bot.load(bot_id)
    if bot:
        return jsonify({
            "success": True,
            "bot": bot
        }), 200
    else:
        return jsonify({
            "success": False,
            "error": "Bot not found"
        }), 404 

# Create a new bot
@app.route('/bots', methods=['POST'])
def create_bot():
    data = request.get_json()
    if not data:
        return jsonify({
            "success": False,
            "error": "Missing JSON body"
        }), 400
    try:
        Bot.from_json(data).add_bot()
        return jsonify({
            "success": True,
            "message": "Bot created successfully."
        }), 201
    except Exception as e:
        print(str(e))
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# Update a bot by ID
@app.route('/bots/<bot_id>', methods=['PUT'])
def update_bot(bot_id):
    data = request.get_json()
    if not data:
        return jsonify({
            "success": False,
            "error": "Missing JSON body"
        }), 400
    bot = Bot.load_bot_object(bot_id)
    if bot:
        try:
            bot.name = data.get("name", bot.name)
            bot.description = data.get("description", bot.description)
            bot.accentColor = data.get("accentColor", bot.accentColor)
            bot.logoDataURL = data.get("logoDataURL", bot.logoDataURL)
            bot.save()
            return jsonify({
                "success": True,
                "message": "Bot updated successfully."
            }), 200
        except Exception as e:
            print(str(e))
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    else:
        return jsonify({
            "success": False,
            "error": "Bot not found"
        }), 404

# Delete a bot by ID
@app.route('/bots/<bot_id>', methods=['DELETE'])
def delete_bot(bot_id):
    bot = Bot.load_bot_object(bot_id)
    if bot:
        try:
            bot.delete()
            return jsonify({
                "success": True,
                "message": "Bot deleted successfully."
            }), 200
        except Exception as e:
            print(str(e))
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    else:
        return jsonify({
            "success": False,
            "error": "Bot not found"
        }), 404
        
# Activate a bot by ID
@app.route('/bots/<bot_id>/activate', methods=['POST'])
def activate_bot(bot_id):
    bot = Bot.load_bot_object(bot_id)
    if bot:
        try:
            bot.activate()
            return jsonify({
                "success": True,
                "message": "Bot activated successfully."
            }), 200
        except Exception as e:
            print(str(e))
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    else:
        return jsonify({
            "success": False,
            "error": "Bot not found"
        }), 404
        
# Deactivate a bot by ID
@app.route('/bots/<bot_id>/deactivate', methods=['POST'])
def deactivate_bot(bot_id):
    bot = Bot.load_bot_object(bot_id)
    if bot:
        try:
            bot.status = "inactive"
            bot.save()
            return jsonify({
                "success": True,
                "message": "Bot deactivated successfully."
            }), 200
        except Exception as e:
            print(str(e))
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    else:
        return jsonify({
            "success": False,
            "error": "Bot not found"
        }), 404

# Routes for file upload, embedding deletion, and conversation

@app.route('/upload', methods=['POST'])
def upload():
    botID = request.form.get('botID')
    f = request.files.get('file')

    if not botID or not f:
        return jsonify({
            "success": False,
            "error": "Missing botID or file"
        }), 400

    try:
        # Save file
        filepath = os.path.join(UPLOAD_FOLDER, f.filename)
        f.save(filepath)

        # Store metadata
        with open(METADATA_FILE, 'a') as meta_file:
            meta_file.write(f'{filepath}###{botID}\n')

        # Ingest PDF
        ingest_result = ingest_pdf(filepath)

        if not ingest_result.get('success'):
            return jsonify({
                "success": False,
                "error": ingest_result.get('error')
            }), 500

        return jsonify({
            "success": True,
            "message": f"File {f.filename} uploaded and ingested successfully.",
            "botID": botID
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/delete_embeddings', methods=['DELETE'])
def delete_embeddings():
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "error": "Missing JSON body"
        }), 400

    print(data.get('botID'))
    filenames = get_documents_for_bot(data.get('botID'))
    print(filenames)
    for filename in filenames:
        result, status_code = delete_embeddings_for_file(filename)
        if status_code != 200:
            return jsonify({
                "success": False,
                "error": result
            }), status_code
    if not filenames:
        return jsonify({
            "success": False,
            "error": "No documents found for the specified botID"
        }), 400

    return jsonify(result), status_code


@app.route('/converse', methods=['POST'])
def converse_route():
    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "error": "Missing JSON body"
        }), 400

    question = data.get("question")
    botID = data.get("botID")
    history = data.get("history", [])

    if not question:
        return jsonify({
            "success": False,
            "error": "Missing question"
        }), 400

    try:
        print(get_documents_for_bot(botID))
        response = rag_converse(question, history, allowed_files=get_documents_for_bot(botID))

        return jsonify({
            "success": True,
            "response": response
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


if __name__ == '__main__':
    app.run(
        port=1997,
        host='0.0.0.0',
        debug=True
    )
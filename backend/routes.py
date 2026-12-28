"""Songs REST API backed by MongoDB."""
from . import app
import json
import os
from pathlib import Path
from flask import jsonify, request
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError, PyMongoError

# Use environment variables for deployment; never log credentials.
uri = os.getenv("MONGODB_URI")
if uri:
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
else:
    host = os.getenv("MONGODB_SERVICE", "localhost")
    options = {"serverSelectionTimeoutMS": 5000}
    if os.getenv("MONGODB_USERNAME") and os.getenv("MONGODB_PASSWORD"):
        options.update(username=os.environ["MONGODB_USERNAME"],
                       password=os.environ["MONGODB_PASSWORD"])
    client = MongoClient(host, int(os.getenv("MONGODB_PORT", "27017")), **options)
db = client[os.getenv("MONGODB_DATABASE", "songs")]
collection = db.songs
collection.create_index("id", unique=True)

# Load the starter data only for an empty collection. Never drop a database.
if os.getenv("SONGS_SEED", "1") == "1" and not collection.estimated_document_count():
    with (Path(__file__).parent / "data" / "songs.json").open(encoding="utf-8") as source:
        songs = json.load(source)
    if songs:
        collection.insert_many(songs)

@app.errorhandler(PyMongoError)
def database_error(error):
    return jsonify(message="Database unavailable"), 503

@app.get("/health")
def health():
    client.admin.command("ping")
    return jsonify(status="OK"), 200

@app.get("/count")
def count():
    return jsonify(length=collection.count_documents({})), 200

@app.get("/song")
def get_songs():
    return jsonify(songs=list(collection.find({}, {"_id": 0}).sort("id", 1))), 200

@app.get("/song/<int:id>")
def get_song(id):
    song = collection.find_one({"id": id}, {"_id": 0})
    if song is None:
        return jsonify(message="Song not found"), 404
    return jsonify(song), 200

@app.post("/song")
def create_song():
    song = request.get_json(silent=True)
    if not isinstance(song, dict) or type(song.get("id")) is not int:
        return jsonify(message="A numeric id is required"), 400
    song.pop("_id", None)
    if not isinstance(song.get("title"), str):
        return jsonify(message="A title is required"), 400
    try:
        collection.insert_one(song.copy())
    except DuplicateKeyError:
        return jsonify(message="Song already exists"), 409
    return jsonify(song), 201

@app.put("/song/<int:id>")
def update_song(id):
    changes = request.get_json(silent=True)
    if not isinstance(changes, dict):
        return jsonify(message="Invalid song"), 400
    changes.pop("_id", None)
    changes.pop("id", None)
    if changes:
        result = collection.update_one({"id": id}, {"$set": changes})
        if not result.matched_count:
            return jsonify(message="Song not found"), 404
    response, status = get_song(id)
    return response, 201 if status == 200 else status

@app.delete("/song/<int:id>")
def delete_song(id):
    result = collection.delete_one({"id": id})
    if not result.deleted_count:
        return jsonify(message="Song not found"), 404
    return "", 204

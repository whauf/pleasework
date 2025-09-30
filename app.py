from flask import Flask, request, jsonify
from models import SurveySubmission
from storage import append_json_line

app = Flask(__name__)

# Health check endpoint
@app.route("/ping", methods=["GET"])
def ping():
    return "pong", 200

# Main survey endpoint
@app.route("/v1/survey", methods=["POST"])
def submit_survey():
    try:
        # Validate incoming JSON against SurveySubmission model
        record = SurveySubmission(**request.json)

        # Convert to stored version (hashes email + age, adds metadata)
        stored = record.as_stored(request.remote_addr)

        # Save to JSONL file
        append_json_line(stored.dict())

        # Return success response
        return jsonify({"status": "ok"}), 201

    except Exception as e:
        # If validation fails, return 400 instead of 500
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(port=37231, debug=True)

from flask import Flask, request, Response
import requests
import tempfile
import whisper
from langchain_community.chat_models import ChatOllama
from langchain.prompts import ChatPromptTemplate

app = Flask(__name__)

# Load Whisper model (use "tiny" for less RAM)
model = whisper.load_model("tiny")

# Ollama model setup
llm = ChatOllama(model="phi")  # change if needed

@app.route("/voice", methods=["POST"])
def voice():
    response = """
    <Response>
        <Say voice="alice">Hello. Please speak after the beep. We are listening.</Say>
        <Record maxLength="5" action="/process" method="POST" />
    </Response>
    """
    return Response(response, mimetype="text/xml")

@app.route("/process", methods=["POST"])
def process_recording():
    recording_url = request.form["RecordingUrl"]

    # Download the recorded audio from Twilio
    audio_response = requests.get(recording_url + ".mp3")
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        f.write(audio_response.content)
        audio_path = f.name

    # Transcribe audio to text
    result = model.transcribe(audio_path)
    user_text = result["text"]

    # Generate LLM response
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful voice agent."),
        ("human", user_text)
    ])
    chain = prompt | llm
    response_text = chain.invoke({"input": user_text}).content

    # Twilio response
    twiml = f"""
    <Response>
        <Say voice="alice">{response_text}</Say>
        <Redirect>/voice</Redirect>
    </Response>
    """
    return Response(twiml, mimetype="text/xml")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)

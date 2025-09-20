from flask import Flask, request, Response
import html

app = Flask(__name__)

@app.route("/twiml")
def twiml():
    script = request.args.get('script', 'Hello, this is a test call.')
    safe_script = html.escape(script)

    response = f"""<?xml version="1.0" encoding="UTF-8"?>
    <Response>
        <Say voice="alice">{safe_script}</Say>
    </Response>"""

    return Response(response, mimetype='text/xml')

if __name__ == "__main__":
    app.run(port=5000)

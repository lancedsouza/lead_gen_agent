def make_call(to_number, script_text):
    encoded_script = quote_plus(script_text)
    
    # Internal Docker hostname
    url = f"http://flask:5000/twiml?script={encoded_script}"  # not localhost, use service name

    call = twilio_client.calls.create(
        to=to_number,
        from_=TWILIO_PHONE_NUMBER,
        url=url
    )
    return call.sid

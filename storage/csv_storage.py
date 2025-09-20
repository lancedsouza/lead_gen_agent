import csv
from outreach import make_call

def call_leads_from_csv(csv_path, twiml_base_url):
    """
    Read leads from CSV file and call each phone number with a message from TwiML server.
    
    Args:
        csv_path (str): Path to the CSV file containing leads.
        twiml_base_url (str): Base URL of your TwiML server (e.g. http://localhost:5000/twiml)
    """
    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for lead in reader:
            phone = lead.get('phone') or lead.get('Phone')  # be flexible with column name
            name = lead.get('name') or lead.get('Name') or "there"
            if phone:
                # Customize your call script/message here
                message = f"Hello {name}, this is a call from your Lead Generation team."
                message_url = f"{twiml_base_url}?script={message}"
                try:
                    call_sid = make_call(phone, message_url)
                    print(f"Calling {phone} ({name}), call SID: {call_sid}")
                except Exception as e:
                    print(f"Failed to call {phone}: {e}")
            else:
                print(f"Skipping lead with no phone number: {lead}")

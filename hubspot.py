import requests
from datetime import datetime, timedelta
import smtplib
from dotenv import load_dotenv
import os

load_dotenv()

ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
BASE_URL = "https://api.hubapi.com"

yesterday = datetime.now() - timedelta(days=1)
yesterday_timestamp = int(yesterday.timestamp() * 1000)

# Step 1: Get recently modified deals
search_url = f"{BASE_URL}/crm/v3/objects/deals/search"
headers = {
    "Authorization": f"Bearer {ACCESS_TOKEN}",
    "Content-Type": "application/json"
}

search_payload = {
    "filterGroups": [{
        "filters": [{
            "propertyName": "hs_lastmodifieddate",
            "operator": "GTE",
            "value": yesterday_timestamp
        }]
    }],
    "properties": ["dealname", "dealstage", "amount"]
}

response = requests.post(search_url, headers=headers, json=search_payload)
response = response.json()['results']

id_list = []
for item in response:
    id_list.append(item['id'])

# check change in deal stage
batch_url = f"{BASE_URL}/crm/v3/objects/deals/batch/read"

batch_payload = {
    "propertiesWithHistory": ["dealstage"],
    "inputs": [{"id": id} for id in id_list]
}

batch_response = requests.post(batch_url, headers=headers, json=batch_payload)
batch_response = batch_response.json()['results']
deals_with_recent_changes = [{"id": item['id'], "deal name": item['properties']['dealname'], "deal stage": item['propertiesWithHistory']['dealstage']} for item in batch_response]

recently_changed_deal_stages = []

for deal in deals_with_recent_changes:
    deal_id = deal['id']
    deal_name = deal['deal name']
    deal_stages = deal['deal stage']
    if len(deal_stages) > 0:
        for index, stage in enumerate(deal_stages):
            timestamp = stage.get('timestamp')  
            timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            timestamp = int(timestamp.timestamp() * 1000)
            if timestamp >= yesterday_timestamp:
                previouse_stage = deal_stages[index + 1]
                recently_changed_deal_stages.append({
                    "deal id": deal_id,
                    "deal name": deal_name,
                    "previous stage": previouse_stage['value'] if previouse_stage else None,
                    "new stage": stage['value'],
                })


sender = "ibangauwakmfon200@gmail.com"
receiver = "uwakmfonibanga3@gmail.com"
subject = f"HubSpot Deal Stage Changes - {datetime.now().strftime('%b %d, %Y')}"
message = f"Daily Deal Pipeline Email Digest {datetime.now().strftime('%Y-%m-%d')} \n  {len(recently_changed_deal_stages)} deals updated.\n\n {'\n'.join([f'Deal ID: {deal["deal id"]}\n Deal Name: {deal["deal name"]}\n Previous Stage: {deal["previous stage"]}\n New Stage: {deal["new stage"]}\n\n' for deal in 
recently_changed_deal_stages])}"

print(message)

text= f"subject: {subject}\n\n{message}"

server = smtplib.SMTP('smtp.gmail.com', 587)
server.starttls()

server.login(sender, "deny mgdv exaf vjim")


try:
    server.sendmail(sender, receiver, text)
    print("Email sent successfully")
except Exception as e:
    print(f"Failed to send email: {e}")
finally:
    server.quit()













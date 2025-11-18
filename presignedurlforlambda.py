import requests
import json

api_url = "https://g2n42beej6.execute-api.ap-south-1.amazonaws.com/dev/upload"
response = requests.post(api_url, json={"filename": "README.txt"})

try:
    data = response.json()
except Exception:
    print("Response is not JSON:", response.text)
    raise

print("Raw API response:", json.dumps(data, indent=2))

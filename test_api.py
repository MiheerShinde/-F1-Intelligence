
import requests

url = "https://api.openf1.org/v1/sessions"

response = requests.get(
    url,
    params={
        "year": 2025,
        "country_name": "United Kingdom",
        "session_name": "Race"
    },
    timeout=30
)

print("Status Code:", response.status_code)

if response.status_code == 200:
    print(response.json())
else:
    print(response.text)

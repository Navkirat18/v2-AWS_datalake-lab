import requests

url = "https://rahinfotechpvtltd.sharepoint.com/sites/CloudTeam/_api/web"

headers = {
    "Accept": "application/json;odata=verbose"
}

response = requests.get(url, headers=headers)

print("=" * 50)
print("Status Code :", response.status_code)
print("=" * 50)
print(response.text[:1000])
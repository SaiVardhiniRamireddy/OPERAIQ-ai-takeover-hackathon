import requests

auth_url = 'http://localhost:8000/api/v1/auth/login'
upload_url = 'http://localhost:8000/api/v1/invoices/upload'
file_path = 'C:/Users/saiva/.gemini/antigravity-ide/brain/b263c0f5-f0f2-4970-837d-ae2444532b95/sample_invoice_mockup_1783473790480.png'

print("Logging in...")
response = requests.post(auth_url, json={'email': 'admin@demo.com', 'password': 'demo1234'})
if response.status_code != 200:
    print('Login failed:', response.json())
    exit(1)

token = response.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}

print("Uploading invoice...")
with open(file_path, 'rb') as f:
    files = {'file': ('sample_invoice.png', f, 'image/png')}
    res = requests.post(upload_url, headers=headers, files=files)
    print('Upload response:', res.status_code, res.text)

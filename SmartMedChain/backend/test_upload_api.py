import requests

# 测试文档上传
url = "http://localhost:8000/api/documents/upload"
file_path = "documents/test_upload.txt"

with open(file_path, 'rb') as f:
    files = {'file': ('test_upload.txt', f, 'text/plain')}
    response = requests.post(url, files=files)

print(f"Status Code: {response.status_code}")
print(f"Response: {response.json()}")

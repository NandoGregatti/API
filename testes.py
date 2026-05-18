import requests

headers = {
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI3IiwiZXhwICI6MTc3NjE5NjE3Ni4yNDcyNTd9.17xp9DVP8naAgna8M_oFi13h7ychwenJg8605Y3yTj4"
}

requisicao = requests.get("http://127.0.0.1:8000/auth/refresh", headers=headers)
print(requisicao)
print(requisicao.json())
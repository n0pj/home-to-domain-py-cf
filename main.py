import os
import requests
from dotenv import load_dotenv

# .env ファイルから環境変数を読み込む
load_dotenv()

# IP を取得する API の URL
ip_api_url = "https://inet-ip.info/ip"

# Cloudflare の API トークンとゾーン ID
cloudflare_api_token = os.environ.get("CLOUDFLARE_API_TOKEN")
cloudflare_zone_id = os.environ.get("CLOUDFLARE_ZONE_ID")

# ドメイン名
domain_name = os.environ.get("DOMAIN_NAME")

# IP を取得
response = requests.get(ip_api_url)
ip_address = response.text.strip()

# Cloudflare API の共通ヘッダー
headers = {
    "Authorization": f"Bearer {cloudflare_api_token}",
    "Content-Type": "application/json",
}

# 既存の A レコードを検索
base_url = f"https://api.cloudflare.com/client/v4/zones/{cloudflare_zone_id}/dns_records"
list_response = requests.get(
    base_url,
    headers=headers,
    params={"name": domain_name, "type": "A"},
)
list_data = list_response.json()

record_data = {
    "type": "A",
    "name": domain_name,
    "content": ip_address,
    "ttl": 300,
    "proxied": False,
}

if list_data["success"] and len(list_data["result"]) > 0:
    # 既存レコードを更新
    record_id = list_data["result"][0]["id"]
    update_response = requests.put(
        f"{base_url}/{record_id}",
        headers=headers,
        json=record_data,
    )
    print(update_response.json())
else:
    # レコードが存在しない場合は新規作成
    create_response = requests.post(
        base_url,
        headers=headers,
        json=record_data,
    )
    print(create_response.json())

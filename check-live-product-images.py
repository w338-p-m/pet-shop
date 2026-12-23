import requests
r=requests.get("https://pet-shop-api-x13a.onrender.com/api/products?page=1&size=30",timeout=60).json()["data"]
for p in r["items"][:25]:
    print(p["id"], p["name"][:20], "|", p.get("main_image"))

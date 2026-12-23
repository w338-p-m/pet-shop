import requests, os
B="https://pet-shop-api-x13a.onrender.com"
d=requests.get(B+"/api/products?page=1&size=30",timeout=60).json()["data"]
items=sorted(d["items"], key=lambda x: x["id"])[:19]
out=r"C:\Users\21639\Desktop\pet-shop-repo\backend\static\products"
os.makedirs(out, exist_ok=True)
total=0
for i,it in enumerate(items,1):
    r=requests.get(B+it["main_image"],timeout=60); r.raise_for_status()
    p=os.path.join(out, "product-%02d.jpg" % i)
    open(p,"wb").write(r.content); total+=len(r.content)
print("saved", len(items), "images, total", total, "bytes")
print("ids -> names sample:", [(it["id"], it["name"]) for it in items[:3]])

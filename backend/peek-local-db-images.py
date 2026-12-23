import sqlite3
con=sqlite3.connect(r"C:\Users\21639\Desktop\pet-shop-repo\backend\pet_shop.db")
for r in con.execute("select id,name,main_image from products order by id limit 25"):
    print(r[0], r[1][:14], "|", r[2])
con.close()

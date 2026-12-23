from datetime import datetime

from sqlalchemy import func, select

from database import Base, SessionLocal, engine
from models import Category, Product, User
from security import hash_password


PRODUCT_IMAGE = "/static/products/product-placeholder.svg"
PRODUCT_IMAGE_DIR = "/static/products"


def seed_product_image(index: int) -> str:
    """商品 1–19 的实拍图（B 后台上传；来源/许可见 docs/IMAGE-CREDITS.md）。"""
    if 1 <= index <= 19:
        return f"{PRODUCT_IMAGE_DIR}/product-{index:02d}.jpg"
    return PRODUCT_IMAGE

CATEGORY_SEED = [
    {"id": 1, "name": "猫咪", "sort": 1, "icon": "cat"},
    {"id": 2, "name": "狗狗", "sort": 2, "icon": "dog"},
    {"id": 3, "name": "小宠", "sort": 3, "icon": "small-pet"},
    {"id": 4, "name": "水族", "sort": 4, "icon": "aquarium"},
    {"id": 5, "name": "用品", "sort": 5, "icon": "supplies"},
]

PRODUCT_SEED = [
    (1, 1, "猫咪成猫粮", "营养均衡，适合成年猫", 12900, 20, 8, "适合一岁以上成年猫的日常主粮。", 1),
    (2, 1, "猫咪幼猫粮", "帮助幼猫成长", 9900, 35, 15, "适合一岁以下幼猫的营养主粮。", 1),
    (3, 1, "猫砂盆", "空间宽敞，方便清理", 15900, 12, 5, "半封闭设计，减少猫砂飞溅。", 1),
    (4, 1, "猫抓板", "耐磨剑麻材质", 4900, 28, 13, "帮助猫咪磨爪并保护家具。", 1),
    (5, 2, "狗狗成犬粮", "高蛋白配方", 13900, 18, 11, "为成年犬提供日常所需营养。", 1),
    (6, 2, "宠物项圈", "轻便舒适", 3900, 50, 20, "可调节尺寸，适合小型犬。", 1),
    (7, 2, "宠物磨牙棒", "清洁牙齿", 2900, 45, 26, "适合日常磨牙和口腔清洁。", 1),
    (8, 2, "狗狗牵引绳", "结实耐用", 6900, 22, 9, "适合日常外出遛狗使用。", 1),
    (9, 3, "仓鼠笼", "双层活动空间", 18900, 8, 3, "包含跑轮和食盆的双层仓鼠笼。", 1),
    (10, 3, "兔子提摩西草", "自然牧草", 4900, 30, 9, "适合兔子日常食用的提摩西草。", 1),
    (11, 3, "小宠饮水器", "防漏水设计", 2900, 40, 7, "适合仓鼠、兔子和豚鼠。", 1),
    (12, 4, "鱼缸过滤器", "安静循环净水", 8900, 16, 7, "适用于小型淡水鱼缸。", 1),
    (13, 4, "鱼粮", "小型鱼日常饲料", 1900, 60, 31, "适合常见小型观赏鱼。", 1),
    (14, 4, "水草造景", "自然水族装饰", 3900, 18, 4, "适合小型鱼缸的水草装饰。", 1),
    (15, 5, "宠物饮水碗", "防滑易清洗", 3900, 40, 12, "底部防滑设计的宠物饮水碗。", 1),
    (16, 5, "宠物毛毯", "柔软保暖", 5900, 25, 6, "适合猫犬和小型宠物使用的毛毯。", 1),
    (17, 5, "宠物梳子", "去除浮毛", 2900, 36, 14, "适合猫犬日常梳理毛发。", 1),
    (18, 5, "宠物玩具球", "耐咬有趣", 1900, 55, 23, "适合猫咪和小型犬互动玩耍。", 1),
    (19, 5, "宠物便携包", "外出携带方便", 12900, 10, 2, "通风透气，适合小型宠物外出。", 1),
    (20, 5, "已下架商品测试", "用于验证下架状态", 100, 1, 0, "商品存在但下架，详情接口应返回 status=0。", 0),
]


def init_database() -> None:
    """Create tables and insert seed data only when the database is empty."""

    Base.metadata.create_all(bind=engine)
    # create_all skips existing tables, so create newly added indexes explicitly.
    for table in Base.metadata.sorted_tables:
        for index in table.indexes:
            index.create(bind=engine, checkfirst=True)

    with SessionLocal() as db:
        category_count = db.scalar(select(func.count(Category.id))) or 0
        if category_count == 0:
            # Let the database generate primary keys so PostgreSQL sequences
            # are advanced correctly for later admin-created records.
            db.add_all(
                Category(
                    name=item["name"],
                    sort=item["sort"],
                    icon=item["icon"],
                )
                for item in CATEGORY_SEED
            )
            db.commit()

        categories = db.scalars(select(Category)).all()
        category_id_map = {
            seed_item["id"]: next(
                category.id
                for category in categories
                if category.name == seed_item["name"]
            )
            for seed_item in CATEGORY_SEED
        }

        product_count = db.scalar(select(func.count(Product.id))) or 0
        if product_count == 0:
            # SQLite stores UTC timestamps without the timezone suffix.
            created_at = datetime.fromisoformat("2026-12-07T00:00:00+00:00")
            db.add_all(
                Product(
                    category_id=category_id_map[category_id],
                    name=name,
                    subtitle=subtitle,
                    price=price,
                    stock=stock,
                    sales=sales,
                    main_image=seed_product_image(index),
                    description=description,
                    status=status,
                    created_at=created_at,
                )
                for index, (
                    product_id,
                    category_id,
                    name,
                    subtitle,
                    price,
                    stock,
                    sales,
                    description,
                    status,
                ) in enumerate(PRODUCT_SEED, start=1)
            )
            db.commit()

        demo_user = db.scalar(select(User).where(User.username == "demo"))
        if demo_user is None:
            db.add(
                User(
                    username="demo",
                    password_hash=hash_password("123456"),
                    nickname="演示用户",
                    phone=None,
                    role="user",
                )
            )
            db.commit()

        team_user = db.scalar(select(User).where(User.username == "user1"))
        if team_user is None:
            db.add(
                User(
                    username="user1",
                    password_hash=hash_password("pass123"),
                    nickname="普通测试用户",
                    phone=None,
                    role="user",
                )
            )
            db.commit()

        admin_user = db.scalar(select(User).where(User.username == "admin"))
        if admin_user is None:
            db.add(
                User(
                    username="admin",
                    password_hash=hash_password("secret123"),
                    nickname="后台管理员",
                    phone=None,
                    role="admin",
                )
            )
            db.commit()

# 宠物商店统一后端

成员 A 的用户端接口与成员 C 的后台商品接口已合并到同一套
FastAPI、SQLAlchemy、SQLite 和 JWT 实现中。

## 启动

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

`uvicorn app:app --reload --port 8000` 也兼容，`app.py` 会导入同一个应用。

打开：

- Swagger UI：<http://127.0.0.1:8000/docs>
- OpenAPI：<http://127.0.0.1:8000/openapi.json>

如果 `/docs` 因外部 CDN 无法访问而白屏，使用 `/openapi.json` 导入 Apifox。

## 测试账号

| 用户名 | 密码 | 角色 |
|---|---|---|
| `admin` | `secret123` | admin |
| `user1` | `pass123` | user |
| `demo` | `123456` | user |

普通用户访问 `/api/admin/products` 返回 `403`；未登录或 token 无效返回 `401`。

## 联调回归

启动后端后执行：

```powershell
python tests/smoke_api.py
python -m unittest tests/order_state_test.py
python tests/query_performance_test.py
python tests/security_test.py
```

脚本覆盖健康检查、认证、商品分页筛选、购物车、后台 CRUD、权限、错误码和 CORS。
性能检查覆盖复合索引命中情况和固定查询次数；详见 [PERFORMANCE.md](./PERFORMANCE.md)。

重新导出最新接口契约：

```powershell
python scripts/export_openapi.py
```

## 用户端接口

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `PATCH /api/auth/me`（修改当前用户昵称、手机号）
- `GET /api/categories`
- `GET /api/products`
- `GET /api/products/{id}`
- `GET/POST/PATCH/DELETE /api/cart`
- `POST /api/orders`（条件扣库存、写订单、清空购物车）
- `GET /api/orders`、`GET /api/orders/{id}`
- `POST /api/orders/{id}/cancel`（回滚库存和销量）
- `POST /api/orders/{id}/pay`（模拟支付、写入 UTC `paid_at`）
- `GET /api/admin/orders`、`POST /api/admin/orders/{id}/ship`
- `GET /api/admin/users`（只读，不返回密码哈希）
- `POST /api/upload`（管理员图片上传，2 MB、真实图片校验、随机文件名）

购物车已持久化到 SQLite；同一用户和商品只有一条记录，重复加入会累加数量。

## 后台商品接口

- `GET /api/admin/products`
- `POST /api/admin/products`
- `PUT /api/admin/products/{id}`
- `PATCH /api/admin/products/{id}/status`
- `DELETE /api/admin/products/{id}`

完整字段和响应示例见 [API_CONTRACT.md](./API_CONTRACT.md)。

## 数据库

首次启动会在 `backend/pet_shop.db` 自动创建：

- `categories`
- `products`
- `users`
- `carts`
- `orders`
- `order_items`

并插入 5 个分类、20 个商品和上述测试账号。`pet_shop.db` 已被 `.gitignore` 忽略。

## 环境变量

复制仓库根目录的 `.env.example` 为 `.env`：

```text
JWT_SECRET=replace-with-a-random-secret
DATABASE_URL=sqlite:///./pet_shop.db
```

部署前必须替换开发用 JWT 密钥。

生产部署说明见仓库根目录的 [DEPLOYMENT.md](../DEPLOYMENT.md)。程序会同时支持
本地 SQLite 与 Render 的 PostgreSQL 连接串。

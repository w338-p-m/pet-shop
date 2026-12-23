# 宠物商店用户端接口清单

契约版本：`v1.10`（2026-12-23 个人资料与交付冻结）

服务版本：`1.10.0`

## 全局约定

- 基础地址：`http://127.0.0.1:8000`
- 数据格式：JSON
- 成功响应：`{code, message, data}`
- 成功业务码：`code = 0`
- 金额单位：分。前端显示金额时执行 `price / 100`
- 商品状态：`1` 上架，`0` 下架
- 时间格式：ISO 8601 UTC
- 需要登录的请求头：`Authorization: Bearer <token>`
- 前端 localStorage 统一使用键名：`token`
- 列表统一返回：`{items, total, page, size}`

## 错误响应

| HTTP 状态码 | 含义 |
|---|---|
| 401 | 未登录、token 失效或账号密码错误 |
| 403 | 已登录但没有权限 |
| 404 | 数据不存在 |
| 422 | 请求参数错误或业务参数不合法 |

错误响应示例：

```json
{
  "code": 404,
  "message": "商品不存在",
  "data": null
}
```

## 当前实现范围

- 商品和分类已经保存到 `backend/pet_store.db`，重启服务后数据仍然存在。
- 数据库首次启动时自动建表，并插入 5 个分类和 20 个商品。
- 20 个商品中 19 个上架，商品 ID `20` 用于测试下架状态。
- 用户保存在 SQLite 的 `users` 表中，密码只保存 bcrypt 哈希。
- 登录和注册都会签发带过期时间的 JWT，默认有效期为 24 小时。
- 系统首次启动时会创建演示账号 `demo / 123456` 和 `user1 / pass123`。
- 系统首次启动时会创建管理员账号 `admin / secret123`，角色为 `admin`。
- 购物车已保存到 SQLite 的 `carts` 表，服务重启后数据仍然存在。

以下接口已经连接到前端所需的页面。

### 健康检查

```http
GET /api/health
```

无需登录。

成功响应：

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "status": "ok"
  }
}
```

### 分类列表

```http
GET /api/categories
```

无需登录。对应首页的分类导航。

成功响应：

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 1,
        "name": "猫咪",
        "sort": 1,
        "icon": "cat"
      }
    ],
    "total": 1,
    "page": 1,
    "size": 1
  }
}
```

### 商品列表

```http
GET /api/products?page=1&size=10&category_id=1&keyword=猫粮
```

无需登录。对应首页商品列表和分类筛选。

查询参数：

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|
| page | 整数 | 否 | 1 | 页码，最小为 1 |
| size | 整数 | 否 | 10 | 每页数量，范围 1–50 |
| category_id | 整数 | 否 | 无 | 分类编号 |
| keyword | 字符串 | 否 | 无 | 匹配商品名称或副标题 |

响应中的 `data`：

```json
{
  "items": [],
  "total": 0,
  "page": 1,
  "size": 10
}
```

列表只返回 `status = 1` 的上架商品。

### 商品详情

```http
GET /api/products/{id}
```

无需登录。对应商品详情页面。

成功响应：

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "category_id": 1,
    "category_name": "猫咪",
    "name": "猫咪成猫粮",
    "subtitle": "营养均衡，适合成年猫",
    "price": 12900,
    "stock": 20,
    "sales": 8,
    "main_image": "/static/products/product-placeholder.svg",
    "description": "适合一岁以上成年猫的日常主粮。",
    "status": 1,
    "created_at": "2026-12-07T00:00:00Z"
  }
}
```

错误：

- 商品不存在：`404`
- 商品 ID 不是整数：`422`

商品存在但已下架时返回 `200` 和 `status = 0`，前端据此显示“商品已下架”。

### 注册

```http
POST /api/auth/register
```

无需登录。

请求体：

```json
{
  "username": "testuser",
  "password": "123456",
  "nickname": "测试用户",
  "phone": "13800138000"
}
```

规则：

- `username`：3–30 位，只允许字母、数字和下划线
- `password`：6–128 个字符，bcrypt 限制为 UTF-8 编码后不超过 72 字节
- `nickname`：可选，不传时使用 username
- `phone`：可选

注册成功会直接返回 JWT 和用户信息，响应结构与登录相同。

错误：

- 用户名已存在：`422`
- 用户名格式错误：`422`
- 密码太短：`422`
- 密码过长：`422`

### 登录

```http
POST /api/auth/login
```

无需登录。对应登录页面。

演示账号：

```json
{
  "username": "demo",
  "password": "123456"
}
```

成功响应：

```json
{
  "code": 0,
  "message": "success",
  "data": {
    "token": "JSON Web Token 字符串",
    "user": {
      "id": 1,
      "username": "demo",
      "nickname": "演示用户",
      "phone": null,
      "role": "user",
      "avatar": null
    }
  }
}
```

错误：

- 用户名或密码错误：`401`
- 缺少字段：`422`

前端登录成功后应执行：

```js
localStorage.setItem("token", response.data.data.token)
```

### 当前登录用户

```http
GET /api/auth/me
Authorization: Bearer <token>
```

用于页面刷新后恢复登录状态。

### 修改当前用户资料

```http
PATCH /api/auth/me
Authorization: Bearer <token>
```

只允许修改当前用户的可编辑字段：

```json
{
  "nickname": "新的昵称",
  "phone": "13900139000"
}
```

- `nickname` 最长 50 个字符，去除首尾空格后不能为空
- `phone` 最长 20 个字符，可传 `null` 清空
- `avatar` 可传已有图片地址
- 请求中出现 `username`、`password_hash`、`role` 等受保护字段时返回 `422`

### 查看购物车

```http
GET /api/cart
Authorization: Bearer <token>
```

响应中的 `data`：

```json
{
  "items": [
    {
      "id": 1,
      "product_id": 1,
      "product_name": "猫咪成猫粮",
      "product_image": "/static/products/product-placeholder.svg",
      "price": 12900,
      "quantity": 2,
      "subtotal": 25800,
      "stock": 20
    }
  ],
  "total": 1,
  "page": 1,
  "size": 1,
  "total_quantity": 2,
  "total_amount": 25800
}
```

### 加入购物车

```http
POST /api/cart
Authorization: Bearer <token>
```

请求体：

```json
{
  "product_id": 1,
  "quantity": 2
}
```

同一商品重复加入时会累加数量。

### 修改购物车数量

```http
PATCH /api/cart/{id}
Authorization: Bearer <token>
```

请求体：

```json
{
  "quantity": 3
}
```

这里的 `{cart_id}` 是购物车记录 ID，不是商品 ID。

### 删除购物车商品

```http
DELETE /api/cart/{id}
Authorization: Bearer <token>
```

## 后台商品接口

以下五个接口已经合并到统一后端。普通用户访问时返回 `403`。

管理员登录：

```json
{
  "username": "admin",
  "password": "secret123"
}
```

### 后台商品列表

```http
GET /api/admin/products?page=1&size=10&status=1&keyword=猫粮
Authorization: Bearer <admin-token>
```

与用户端商品列表不同，后台列表会同时返回上架和下架商品。`status` 是可选筛选条件。

### 新增商品

```http
POST /api/admin/products
Authorization: Bearer <admin-token>
```

```json
{
  "category_id": 1,
  "name": "猫咪成猫粮",
  "subtitle": "营养均衡，适合成年猫",
  "price": 12900,
  "stock": 20,
  "main_image": "/static/products/product-placeholder.svg",
  "description": "适合一岁以上成年猫的日常主粮。",
  "status": 1
}
```

新增成功返回完整商品数据。`price` 仍然使用整数“分”，`status` 只能是 `0` 或 `1`。

### 编辑商品

```http
PUT /api/admin/products/{id}
Authorization: Bearer <admin-token>
```

请求体与新增商品相同。

### 上架或下架

```http
PATCH /api/admin/products/{id}/status
Authorization: Bearer <admin-token>
```

```json
{
  "status": 0
}
```

### 删除商品

```http
DELETE /api/admin/products/{id}
Authorization: Bearer <admin-token>
```

## 订单

### 提交订单

```http
POST /api/orders
Authorization: Bearer <token>
```

请求体：

```json
{
  "receiver_name": "张三",
  "receiver_phone": "13800138000",
  "receiver_address": "上海市浦东新区示例路 1 号",
  "remark": "工作日送达"
}
```

后端会读取当前用户购物车，生成唯一订单号和订单明细快照，订单初始状态为：

```text
0 = 待支付
```

响应中的 `data` 包含订单信息及 `items`。商品名称、图片和价格保存在订单明细中，之后商品改价不会影响历史订单。

下单操作在同一个数据库事务中完成：

1. 读取当前用户购物车。
2. 使用带条件的 SQL 更新逐项扣减库存并增加销量。
3. 写入订单和订单明细快照。
4. 清空当前用户购物车。
5. 任一步失败则回滚全部库存和订单修改。

库存更新条件为：

```sql
UPDATE products
SET stock = stock - :quantity,
    sales = sales + :quantity
WHERE id = :product_id
  AND status = 1
  AND stock >= :quantity
```

影响行数不是 1 时返回 `422` 并回滚，因此两个用户同时购买最后一件商品时不会超卖。

购物车为空或包含下架商品时返回 `422`。

### 我的订单

```http
GET /api/orders?status=0&page=1&size=10
Authorization: Bearer <token>
```

只返回当前用户的订单，按最新订单优先。`status` 可选：

```text
0 待支付 / 1 已支付 / 2 已发货 / 3 已完成 / 4 已取消
```

列表统一返回 `{items, total, page, size}`。

### 订单详情

```http
GET /api/orders/{id}
Authorization: Bearer <token>
```

- 订单不存在：`404`
- 订单属于其他用户：`403`

### 取消订单

```http
POST /api/orders/{id}/cancel
Authorization: Bearer <token>
```

只能取消当前用户状态为 `0 待支付` 的订单。取消时在同一事务中恢复每件商品的库存并回减销量，然后设置订单状态为 `4 已取消`。

错误：

- 其他用户的订单：`403`
- 订单状态不是待支付：`422`
- 商品已删除、无法恢复库存：`422`

### 模拟支付

```http
POST /api/orders/{id}/pay
Authorization: Bearer <token>
```

只允许当前用户对“待支付”订单执行支付。成功后将订单状态改为 `1 已支付`，并写入 UTC 格式的 `paid_at`：

```json
{
  "code": 0,
  "message": "模拟支付成功",
  "data": {
    "id": 1,
    "order_no": "20261215120000123456ABCDEF",
    "total_amount": 12900,
    "status": 1,
    "paid_at": "2026-12-15T04:00:00Z"
  }
}
```

错误：

- 其他用户的订单：`403`
- 重复支付：`422`
- 已取消订单支付：`422`
- 已支付订单取消：`422`

### 订单状态机

```text
0 待支付 → 1 已支付 → 2 已发货 → 3 已完成
        ↘ 4 已取消
```

允许的迁移：

| 当前状态 | 允许迁移到 |
|---|---|
| 0 待支付 | 1 已支付、4 已取消 |
| 1 已支付 | 2 已发货 |
| 2 已发货 | 3 已完成 |
| 3 已完成 | 无 |
| 4 已取消 | 无 |

所有状态修改必须通过统一状态机；不允许从已完成或已取消状态继续迁移，也不允许已支付订单直接取消。

## 边界与错误校验

联调回归覆盖以下边界，所有错误都使用统一响应：

```json
{
  "code": 401,
  "message": "未登录",
  "data": null
}
```

- 缺少 token、token 格式错误或 token 无效：`401`
- 普通用户访问后台：`403`
- 用户读取、支付或取消其他用户的订单：`403`
- 商品、订单不存在：`404`
- 页码、路径参数、JSON 格式、注册字段或库存条件错误：`422`
- 参数校验错误时，`data.errors[].field` 返回可读字段名；整个 JSON 格式错误时字段名为 `body`
- 商品搜索无结果时返回 HTTP `200` 和空 `items`
- 并发注册相同用户名时只有一次成功，其余请求返回 `422`
- 多商品下单任一库存不足时，订单、库存和销量修改整体回滚

## 后台订单与用户

以下接口需要 `admin` 角色，普通用户返回 `403`。

### 后台订单列表

```http
GET /api/admin/orders?status=1&page=1&size=10
Authorization: Bearer <admin-token>
```

返回所有用户订单，并按订单 ID 倒序排列。每项包含订单明细快照，以及 `user_id`、`username`、`nickname`。

### 后台发货

```http
POST /api/admin/orders/{id}/ship
Authorization: Bearer <admin-token>
```

仅允许将“已支付”订单迁移为“已发货”。成功后状态为 `2`；待支付、已取消或重复发货都会返回 `422`。

### 后台用户列表

```http
GET /api/admin/users?page=1&size=10&keyword=&role=
Authorization: Bearer <admin-token>
```

只读返回用户资料，不包含 `password_hash`。列表同样使用 `{items, total, page, size}`。

## 图片上传

```http
POST /api/upload
Authorization: Bearer <admin-token>
Content-Type: multipart/form-data
```

表单字段：

```text
file: 图片文件
```

安全限制：

- 仅管理员可以上传
- 最大 2 MB
- 仅支持 JPG、PNG、WebP
- 同时检查扩展名、Content-Type、文件头和 Pillow 解码结果
- 图片会重新编码，剥离原始元数据和附加内容
- 最大边长 6000 像素、最大约 1200 万像素
- 文件名使用随机 UUID，不保留客户端文件名

成功响应：

```json
{
  "code": 0,
  "message": "上传成功",
  "data": {
    "url": "/uploads/随机文件名.png"
  }
}
```

格式错误、伪造图片、尺寸或体积超限统一返回 `422`；未登录 `401`，普通用户 `403`。

## 当前完成度

当前清单内的 P0 后端接口已经全部实现，M2 演示主流程可以通过：

```text
注册 → 登录 → 加入购物车 → 下单 → 模拟支付 → 管理员发货
```

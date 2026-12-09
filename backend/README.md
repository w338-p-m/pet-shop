# 后台商品接口（C 的第一个真实后端交付物）

按《12-接口契约》实现的 5 个后台接口。**独立可运行**，不依赖 A 的代码；
等 A 的模板来了，把 `routers/admin_products.py` 复制进他的项目、改两处 import 即可。

## 接口

| 方法 | 路径 | 说明 | 权限 |
| --- | --- | --- | --- |
| GET | `/api/admin/products` | 列表（page/size/keyword/status） | admin |
| POST | `/api/admin/products` | 新增 | admin |
| PUT | `/api/admin/products/{id}` | 编辑 | admin |
| PATCH | `/api/admin/products/{id}/status` | 上架/下架 | admin |
| DELETE | `/api/admin/products/{id}` | 删除 | admin |
| POST | `/api/auth/login` | 演示用登录（拿 token） | 公开 |

**约定**（和契约一致，别改）：
- 响应统一 `{code, message, data}`
- 金额 `price` 单位是**分**（整数）
- 字段 snake_case：`category_id`、`main_image`
- 无 token → **401**；普通用户 → **403**；不存在 → **404**

## 启动

```powershell
& $env:USERPROFILE\.venvs\petshop\Scripts\Activate.ps1
cd "C:\Users\21639\Desktop\宠物商店计划项目\C-后台脚手架（12-03用）\16-后台接口-fastapi"
uvicorn app:app --reload --port 8001
```

打开 <http://127.0.0.1:8001/docs>，或在 Apifox 里把前置 URL 换成 `http://127.0.0.1:8001` 直接点。

**为什么用 8001**：8000 被 mock 后端占着。真项目里 A 用 8000，这个演示版可以随时停。

## 账号

| 账号 | 密码 | 角色 | 用途 |
| --- | --- | --- | --- |
| `admin` | `secret123` | admin | 正常调用 |
| `user1` | `pass123` | user | 验证 403 |

## 30 秒自测

```powershell
$t = (Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8001/api/auth/login `
      -ContentType 'application/json' -Body '{"username":"admin","password":"secret123"}').data.token

# 列表
Invoke-RestMethod http://127.0.0.1:8001/api/admin/products -Headers @{Authorization="Bearer $t"} |
  Select-Object -ExpandProperty data | Select-Object total

# 新增
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8001/api/admin/products `
  -ContentType 'application/json' -Headers @{Authorization="Bearer $t"} `
  -Body '{"category_id":1,"name":"测试猫","price":10000,"stock":2}'

# 不带 token → 401
Invoke-RestMethod http://127.0.0.1:8001/api/admin/products
```

## 合并进 A 的项目时要改什么

1. 复制 `routers/admin_products.py` → A 的 `routers/` 下
2. 把它里面的 `from db import Product, get_db` 改成 A 的模型/会话导入
3. 把 `from security import require_admin` 改成 A 的鉴权依赖
4. 在 A 的 `main.py` 里 `app.include_router(admin_products.router)`
5. `db.py`、`security.py`、`app.py`、`schemas.py` **不要复制**——那是演示用的脚手架

## 和前端 B 的字段差异（重要）

B 的 `Home.vue` 用的是 `p.categoryId` 和 `p.price.toFixed(2)`（元）。本接口返回 `category_id` 和「分」。
**转换放在 `src/api/product.js` 一处**，B 的页面不用改：

```js
function toView(p) {
  return { ...p, categoryId: p.category_id, price: p.price / 100 }
}
```

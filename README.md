# 宠物商店 Web 项目

一个前后端分离的宠物商店演示项目：用户端可浏览商品、搜索、分页；管理端可登录、管理商品（增删改、上下架）。

> 课程项目 · 三人小组 · 2026 年秋季学期

## 当前进度

| 模块 | 状态 | 说明 |
| --- | --- | --- |
| 用户端 · 商品列表 | ✅ 已完成 | 分类筛选、关键词搜索、分页（当前为前端 mock 数据） |
| 用户端 · 登录 / 注册 | ✅ 基础完成 | 前端表单校验 + token 持久化（mock） |
| 用户端 · 商品详情 | 🚧 开发中 | 仅路由占位 |
| 用户端 · 购物车 / 订单 | ⬜ 待开发 | 计划 12 月中旬 |
| 管理端 · 登录 | ✅ 已完成 | 直连后端，JWT + 角色校验（非 admin 拒绝） |
| 管理端 · 商品管理 | ✅ 已完成 | 列表、搜索、分类筛选、分页、上下架、删除 |
| 管理端 · 新增 / 编辑弹窗 | 🚧 开发中 | 接口已就绪 |
| 管理端 · 订单 / 用户 / 统计 | ⬜ 占位页 | 计划 12 月中下旬 |
| 测试 | 🚧 进行中 | 55 条接口断言（Newman），后台接口 25 项自检 |

## 技术栈

| 层 | 选型 |
| --- | --- |
| 前端 | Vue 3 + Vite + Vue Router + Pinia + Element Plus + axios |
| 后端 | Python 3.11 + FastAPI + SQLAlchemy + SQLite |
| 鉴权 | JWT（HS256）+ bcrypt 密码哈希，`Authorization: Bearer <token>` |
| 接口 | REST + JSON，统一响应 `{code, message, data}` |
| 测试 | Apifox（接口调试）+ Newman（自动化断言） |

## 目录结构

```
pet-shop/
├── frontend/                  # Vue 3 前端
│   ├── src/
│   │   ├── api/               # 请求层（request / auth / product / admin）
│   │   ├── layouts/           # 布局（AdminLayout 后台）
│   │   ├── mock/              # 前端假数据 + USE_MOCK 开关
│   │   ├── router/            # 路由（前台 + 后台 + 守卫）
│   │   ├── stores/            # Pinia（user）
│   │   └── views/
│   │       ├── admin/         # 后台页面（登录 / 商品 / 占位）
│   │       ├── Home.vue
│   │       ├── ProductDetail.vue
│   │       ├── Cart.vue
│   │       └── Login.vue
│   ├── package.json
│   └── vite.config.js
├── backend/                   # FastAPI 后端
│   ├── app.py
│   ├── db.py                  # SQLAlchemy 模型
│   ├── schemas.py             # 请求体与统一响应
│   ├── security.py            # JWT / 依赖
│   ├── routers/
│   │   └── admin_products.py  # 后台商品接口
│   └── requirements.txt
└── docs/
    └── api/
        └── pet-shop-openapi.json   # 接口契约（OpenAPI 3.0）
```

## 本地启动

### 前端

```bash
cd frontend
npm install
npm run dev          # http://127.0.0.1:5173
```

`vite.config.js` 里已配置 `/api` 代理到后端，改 `server.proxy['/api'].target` 即可切换联调地址。

### 后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate           # Windows
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

打开 <http://127.0.0.1:8000/docs> 可看到自动生成的接口文档。

### 测试账号

| 账号 | 密码 | 角色 | 说明 |
| --- | --- | --- | --- |
| `admin` | `secret123` | admin | 可进入管理端 |
| `user1` | `pass123` | user | 只能使用用户端，调后台接口返回 403 |

## 接口约定

1. **统一响应**：`{code, message, data}`；HTTP 状态码语义要准（401 未登录 / 403 无权限 / 404 不存在 / 422 参数错）
2. **列表结构**：`{items, total, page, size}`
3. **token 位置**：请求头 `Authorization: Bearer <token>`，不放 URL
4. **金额单位**：`price` 一律用「分」存整数，前端展示时 ÷100
5. **字段命名**：后端 snake_case（`category_id`），前端在 api 层转 camelCase（`categoryId`）

完整契约见 `docs/api/pet-shop-openapi.json`（可导入 Apifox / Postman）。

## 测试

```bash
# 接口自动化（需先启动后端）
npx newman run docs/api/smoke.postman_collection.json
```

覆盖：登录成功/失败、401/403/404/422、分页边界、搜索、增删改、重复发货等。

## 团队分工

| 成员 | 负责 |
| --- | --- |
| A | 后端 · 用户端（注册登录、商品、购物车、订单） |
| B | 前端 · 用户端（首页、详情、购物车、订单页面） |
| C | 后台 · 质量（管理端接口与页面、测试、文档、部署） |

## 开发约定

- `main` 只放能跑的版本；各人开 `feat-xxx` 分支，做完提 PR
- 每天 23:30 前 push，哪怕只有 20 行
- 提交信息：`feat: 商品列表分页` / `fix: 未登录下单 500`
- 改接口字段：先改契约（docs/api），再改代码，群里 @ 一次

## 已知限制

- 用户端商品数据目前来自前端 mock，尚未接入真实接口
- 管理端的鉴权使用演示版用户表，联调后改为后端统一用户表
- 暂无自动化前端测试

## License

MIT

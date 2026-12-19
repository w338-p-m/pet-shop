# 宠物商店 Web 项目

一个前后端分离的宠物商店演示项目：用户端可浏览商品、搜索、分页；管理端可登录、管理商品（增删改、上下架）。

> 课程项目 · 三人小组 · 2026 年秋季学期

## 当前进度

| 模块 | 状态 | 说明 |
| --- | --- | --- |
| 用户端 · 商品列表 | ✅ 后端完成 | 分类筛选、关键词搜索、分页；前端 mock 开关待切换 |
| 用户端 · 登录 / 注册 | ✅ 后端完成 | SQLite 用户表、bcrypt、JWT；前端 mock 开关待切换 |
| 用户端 · 商品详情 | 🚧 开发中 | 仅路由占位 |
| 用户端 · 购物车 | ✅ 后端完成 | SQLite 持久化、数量合并、库存校验和合计 |
| 用户端 · 订单 | ✅ 后端主链路完成 | 下单、列表、详情、取消、模拟支付、状态机和防超卖 |
| 管理端 · 登录 | ✅ 已完成 | 直连后端，JWT + 角色校验（非 admin 拒绝） |
| 管理端 · 商品管理 | ✅ 已完成 | 列表、搜索、分类筛选、分页、上下架、删除 |
| 管理端 · 新增 / 编辑弹窗 | 🚧 开发中 | 五个后台商品接口已合并到 8000 后端 |
| 管理端 · 订单 / 用户 | ✅ 后端完成 | 订单列表、状态筛选、发货、只读用户列表 |
| 管理端 · 统计 | ⬜ 待开发 | 计划 12 月中下旬 |
| 测试 | 🚧 进行中 | 55 条接口断言（Newman），后台接口 25 项自检 |

## 技术栈

| 层 | 选型 |
| --- | --- |
| 前端 | Vue 3 + Vite + Vue Router + Pinia + Element Plus + axios |
| 后端 | Python 3.11+ + FastAPI + SQLAlchemy + SQLite |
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
├── backend/                   # 统一 FastAPI 后端
│   ├── main.py                # 应用入口
│   ├── app.py                 # 兼容旧启动命令
│   ├── database.py            # SQLAlchemy 会话
│   ├── models/                # 分类、商品、用户
│   ├── schemas/               # Pydantic 请求与响应
│   ├── routers/               # 认证、商品、购物车、后台商品
│   └── seed.py                # 初始化数据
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

生产部署配置见 [DEPLOYMENT.md](DEPLOYMENT.md)。仓库根目录的 `render.yaml`
会创建免费 Python Web Service 和 Render Postgres。

### 测试账号

| 账号 | 密码 | 角色 | 说明 |
| --- | --- | --- | --- |
| `admin` | `secret123` | admin | 可进入管理端 |
| `user1` | `pass123` | user | 只能使用用户端，调后台接口返回 403 |
| `demo` | `123456` | user | 前端演示账号 |

## 接口约定

1. **统一响应**：`{code, message, data}`；HTTP 状态码语义要准（401 未登录 / 403 无权限 / 404 不存在 / 422 参数错）
2. **列表结构**：`{items, total, page, size}`
3. **token 位置**：请求头 `Authorization: Bearer <token>`，不放 URL
4. **金额单位**：`price` 一律用「分」存整数，前端展示时 ÷100
5. **字段命名**：后端 snake_case（`category_id`），前端在 api 层转 camelCase（`categoryId`）

当前统一后端契约见 `backend/API_CONTRACT.md`；运行时完整 OpenAPI
可通过 <http://127.0.0.1:8000/openapi.json> 导入 Apifox / Postman。

## 测试

```bash
# 后端联调回归（需先启动后端）
python backend/tests/smoke_api.py
```

覆盖：登录注册、商品分页筛选、购物车与订单事务、支付/取消状态机、后台增删改、越权、401/403/404/422、并发防超卖和 CORS。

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

- 用户端商品、详情、登录和注册需要关闭前端 `USE_MOCK` 后连接真实接口
- 暂无自动化前端测试

## License

MIT

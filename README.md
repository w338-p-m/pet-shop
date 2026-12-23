# 宠物商店 Web 项目

一个前后端分离的宠物商店演示项目：用户端可浏览商品、搜索、分页；管理端可登录、管理商品（增删改、上下架）。

> 课程项目 · 三人小组 · 2026 年秋季学期

## 线上地址（Render，2026-12-23 上线）

| 服务 | 地址 |
| --- | --- |
| 前端（Static Site） | https://pet-shopet-shop-web.onrender.com |
| 后端（Web Service） | https://pet-shop-api-x13a.onrender.com（健康检查 `/api/health`，接口文档 `/docs`） |
| 数据库 | Render Postgres `pet-shop-db`（Singapore，免费版 2027-01-22 到期） |

> Render 免费实例闲置约 15 分钟会休眠，首次访问可能要等 30–50 秒。

## 当前进度（2026-12-23）

| 模块 | 状态 | 说明 |
| --- | --- | --- |
| 用户端 · 商品列表 | ✅ 已完成 | 分类筛选、关键词搜索、分页，已接真后端 |
| 用户端 · 登录 / 注册 | ✅ 已完成 | JWT + bcrypt，Pinia 持久化 |
| 用户端 · 个人中心 | ✅ 已完成 | 查看并修改昵称、手机号，禁止修改角色等受保护字段 |
| 用户端 · 商品详情 | ✅ 已完成 | 图文详情、库存/销量、加购 |
| 用户端 · 购物车 | ✅ 已完成 | Pinia + 本地持久化、数量增减、合计、导航角标 |
| 用户端 · 订单 | ✅ 已完成 | 确认页、下单、我的订单、详情、模拟支付、取消 |
| 管理端 · 登录 | ✅ 已完成 | 直连后端，JWT + 角色校验（非 admin 拒绝） |
| 管理端 · 商品管理 | ✅ 已完成 | 列表、搜索、分类筛选、分页、上下架、删除 |
| 管理端 · 新增 / 编辑弹窗 | ✅ 已完成 | 新增/编辑共用一个对话框，表单校验，价格元→分 |
| 管理端 · 商品图片上传 | ✅ 已完成 | 弹窗内「上传图片」：JPG/PNG/WebP ≤2MB，仅 admin，返回 /uploads/... 并预览 |
| 管理端 · 订单管理 | ✅ 已完成 | 状态筛选、分页、展开看明细、发货（仅已支付订单） |
| 管理端 · 用户管理 | ✅ 已完成 | 只读列表，关键词/角色筛选，分页 |
| 管理端 · 统计 | ✅ 已完成 | 商品数/在售/订单/待发货/销售额/用户数（用现有列表接口汇总） |
| 接口测试 | ✅ 68 项集成 + 3 项状态机 + 11 项安全 + 性能检查 | `backend/tests/` |
| 部署 | ✅ 已上线（Render 免费版） | 前端 https://pet-shopet-shop-web.onrender.com · 后端 https://pet-shop-api-x13a.onrender.com/api |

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

性能与索引检查：

```bash
python backend/tests/query_performance_test.py
python backend/tests/security_test.py
```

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

- 暂无自动化前端测试
- Render 免费实例闲置会休眠（首次访问慢）；上传的图片在重新部署后会丢失
- Render 免费 Web 的文件系统是临时的，上传图片需在演示前重新上传

## License

MIT

## 文档

| 文档 | 说明 |
| --- | --- |
| [docs/TEST-REPORT.md](docs/TEST-REPORT.md) | 测试报告定稿（15 条冒烟用例 + 线上回归 + 兼容性 + 7 条缺陷） |
| [docs/TEST-REPORT.pdf](docs/TEST-REPORT.pdf) | 测试报告 PDF（4 页） |
| [docs/宠物商店-答辩PPT.pptx](docs/宠物商店-答辩PPT.pptx) | 答辩 PPT · 10 页（真实截图 + 讲者备注） |
| [docs/screenshots/](docs/screenshots/) | 三端兼容性截图 20 张（Edge 14 · 手机 3 · Chrome 3） |
| [docs/api/pet-shop-api-docs.pdf](docs/api/pet-shop-api-docs.pdf) | 接口文档 PDF（21 路径 / 27 操作，8 页） |
| [docs/DEMO-SCRIPT.md](docs/DEMO-SCRIPT.md) | 5 分钟演示脚本（含可能被问到的问题） |
| [docs/VIDEO-SCRIPT.md](docs/VIDEO-SCRIPT.md) | **演示视频脚本**（16 段分镜 · 口播 · 字幕 · PPT 对应页） |
| [docs/VIDEO-SCRIPT-口播稿.txt](docs/VIDEO-SCRIPT-口播稿.txt) | 演示视频纯口播稿（提词器版） |
| [docs/宠物商店-演示视频PPT.pptx](docs/宠物商店-演示视频PPT.pptx) | **演示视频版 PPT · 16 页**（开发过程时间线 + 功能演示 + 讲者备注） |
| [docs/PPT-OUTLINE.md](docs/PPT-OUTLINE.md) | PPT 10 页大纲 |
| [docs/DEPLOY-RUNBOOK.md](docs/DEPLOY-RUNBOOK.md) | 部署 Runbook（Render / 公开仓库） |
| [docs/协作约定.md](docs/协作约定.md) | 分支 / 目录归属 / 合并注意 |
| [docs/api/pet-shop-openapi.json](docs/api/pet-shop-openapi.json) | 接口契约（OpenAPI 3.0） |
| [docs/IMAGE-CREDITS.md](docs/IMAGE-CREDITS.md) | 商品图片版权说明（Wikimedia Commons 来源 / 作者 / 许可） |

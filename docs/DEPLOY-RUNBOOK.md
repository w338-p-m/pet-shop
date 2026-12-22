# 部署 Runbook（公开仓库 → Render）

> 2026-12-20。适用状态：`main` 已包含前端全链路 + 后台页面。
> 前提：GitCode 仓库已设为**公开**（Render 的 Public Git Repository 只能读公开仓库）。

```
https://gitcode.com/gcw_3gI2grl4/pet-shop        （网页）
https://gitcode.com/gcw_3gI2grl4/pet-shop.git    （clone / Render 填这个）
```

---

## 第 0 步：GitCode 仓库设为公开（1 分钟）

仓库页 → 右上「设置」→「基本信息」→「可见性」→ **公开** → 保存。

验证：无痕窗口打开仓库页 → 不登录能看到代码。
（或命令行：`git clone https://gitcode.com/gcw_3gI2grl4/pet-shop.git` 不弹登录）

---

## 第 1 步：注册 Render（2 分钟）

<https://dashboard.render.com/register> → 用邮箱注册（或 GitHub 登录）→ 点验证邮件。

> 界面是英文的；下面所有字段名按英文写，括号里是中文说明。

---

## 第 2 步：建 Postgres（先建，因为要它的连接串）

Dashboard → **New → Postgres**

| 字段 | 填 |
| --- | --- |
| Name | `pet-shop-db` |
| Database | `pet_shop` |
| User | `pet_shop` |
| Region | **Singapore**（之后两个服务也选这个，内网才通） |
| Instance Type | **Free** |

→ Create → 等状态变成 **Available** → 复制 **Internal Database URL**（`postgresql://...` 开头）。

> 免费 Postgres 30 天到期（约 1/19），足够到 12/31 交付。**别复制成 External URL**（那要额外放行 IP，慢）。

---

## 第 3 步：建 Web Service（后端）

Dashboard → **New → Web Service** → 选 **Public Git Repository** 标签

| 字段 | 填 |
| --- | --- |
| Public Git Repository URL | `https://gitcode.com/gcw_3gI2grl4/pet-shop.git` → 点 Connect |
| Name | `pet-shop-api` |
| Region | Singapore |
| Branch | `main` |
| Root Directory | `backend` |
| Language / Runtime | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn app:app --host 0.0.0.0 --port $PORT` |
| Instance Type | Free |

**Advanced → Add Environment Variable**（4 个）：

| Key | Value |
| --- | --- |
| `DATABASE_URL` | 第 2 步复制的 **Internal Database URL** |
| `JWT_SECRET` | 随机长字符串（`python -c "import secrets;print(secrets.token_urlsafe(32))"` 生成一个） |
| `ALLOWED_ORIGINS` | 先填 `http://localhost:5175`（第 5 步再补线上域名） |
| `PYTHON_VERSION` | `3.11.9` |

Health Check Path：`/api/health`

→ **Create Web Service** → 等 deploy 变绿色 → 打开：

```
https://pet-shop-api.onrender.com/api/health
→ {"code":0,"message":"success","data":{"status":"ok"}}
```

> 名字被占用的话 Render 会给你的域名加后缀，以下统一用 `<后端域名>` 代替，按实际显示的填。

---

## 第 4 步：建 Static Site（前端）

Dashboard → **New → Static Site** → 同样选 **Public Git Repository**

| 字段 | 填 |
| --- | --- |
| Repository URL | 同上 → Connect |
| Name | `pet-shop-web` |
| Branch | `main` |
| Root Directory | `frontend` |
| Build Command | `npm install && npm run build` |
| Publish Directory | `dist` |

**Environment Variables** 加一条：

| Key | Value |
| --- | --- |
| `VITE_API_BASE` | `https://<后端域名>/api`（例：`https://pet-shop-api.onrender.com/api`） |

**Redirects/Rewrites**（Settings 里，或建站时 Advanced）：Add Rule

| Source | Destination | Action |
| --- | --- | --- |
| `/*` | `/index.html` | **Rewrite** |

→ **Create Static Site** → 等 build 成功 → 得到 `https://pet-shop-web.onrender.com`

> 没有这条 rewrite，直接刷新 `/admin/products` 或 `/orders` 会 404（SPA 路由靠它）。

---

## 第 5 步：回填 CORS 白名单

后端 service → **Environment** → `ALLOWED_ORIGINS` 改成：

```
https://pet-shop-web.onrender.com,http://localhost:5175,http://127.0.0.1:5175
```

→ Save changes（会自动 redeploy，约 1 分钟）。

---

## 第 6 步：验收（手机 4G）

- [ ] 手机用 4G 打开 `https://pet-shop-web.onrender.com` → 首页 19 条商品
- [ ] 点开一个商品 → 详情
- [ ] 注册 / 登录（`admin / secret123` 是管理员；`user1 / pass123` 是普通用户）
- [ ] 登录后台 `https://pet-shop-web.onrender.com/admin/login` → 商品列表 → 下架/上架
- [ ] 后台订单 → 订单一笔 → 发货
- [ ] `https://<后端域名>/api/health` → `{"code":0,...}`
- [ ] `https://<后端域名>/docs` 能打开
- [ ] 普通用户访问 `/admin/products` → 被踢回 `/admin/login`

---

## 第 7 步（可选）：更新 README 的线上地址

在 README 顶部加一行：

```
线上地址：https://pet-shop-web.onrender.com　后端：https://pet-shop-api.onrender.com
```

---

## 常见坑

| 现象 | 原因 | 解决 |
| --- | --- | --- |
| 第一次打开要等 30–60 秒 | Render Free 空闲 15 分钟会休眠 | 正常。演示前 1 分钟先点开预热 |
| 页面出来但接口 CORS 报错 | `ALLOWED_ORIGINS` 没加前端域名 | 回第 5 步，注意是 https 开头、无尾部斜杠 |
| 刷新 `/admin/products` 404 | 缺 rewrite | 第 4 步那条 `/* → /index.html (Rewrite)` |
| 页面白屏、请求打到自己的 `/api` | `VITE_API_BASE` 没设（或设了没重新 build） | 第 4 步环境变量；保存后点 Manual Deploy 重新 build |
| Build 报 Node 版本不够 | Render 默认 Node 版本低于 Vite 8 要求 | Static Site 加 `NODE_VERSION=22` |
| 后端 deploy 失败，日志 `could not translate host name` | 数据库和 Web Service 不是同一个 Region | Postgres 必须在 Singapore，与 Web Service 一致 |
| 后端 500，日志 `psycopg` 相关 | 没装 `psycopg[binary]` | `requirements.txt` 里已有；确认 Build 用的是 `pip install -r requirements.txt` |
| 想更新代码 | Public Git Repository **不支持自动部署** | Render 页面 → Manual Deploy → Deploy latest commit。push 新代码后手动点一下 |
| 免费 Postgres 到期 | 30 天（约 1/19） | 够用到 12/31；之后换个库或重建 |
| 上传图片重启后消失 | Render 免费 Web 文件系统为临时存储 | 仅影响上传图片；演示前重新上传，长期使用需持久磁盘/对象存储 |

---

## 关于 render.yaml

仓库根目录的 `render.yaml`（Blueprint）只有在你用 **GitHub/GitLab/Bitbucket 连接** 时才会被读取。
走 **Public Git Repository** 方式时它不会生效，按本文件的 2–5 步手动建即可。
`DEPLOYMENT.md` 是早期写的方案说明（含 Render 蓝图步骤），第 2–5 步以本文件为准。

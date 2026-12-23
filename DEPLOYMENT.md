# 后端部署说明（Render）

## 部署方案

- Web 服务：Render Free
- Python：3.11.9
- 数据库：Render Free Postgres
- 启动入口：`uvicorn app:app --host 0.0.0.0 --port $PORT`
- 健康检查：`/api/health`

Render Blueprint 位于仓库根目录的 `render.yaml`。

Render Free Web 的本地文件系统是临时的，因此线上不能使用本地 SQLite
保存正式数据。Blueprint 会同时创建免费的 Postgres 并将连接串注入
`DATABASE_URL`。免费 Postgres 从创建起有效 30 天，足够覆盖本项目
2026-12-31 的交付日期，但不能当作长期生产数据库。

## 部署前准备

1. 创建一个 Render 账号：<https://dashboard.render.com/>
2. Render 原生支持 GitHub、GitLab 和 Bitbucket。AtomGit 仓库需要：
   - 将代码镜像到上述平台之一，使用私人仓库；或
   - 在 AtomGit 仓库公开后，以 Render 的 Public Git Repository 方式部署。
3. 推送本分支的 `render.yaml`、`backend/Procfile` 和 PostgreSQL 兼容代码。
4. 准备前端最终访问域名。它必须加入后端 `ALLOWED_ORIGINS`，不要使用 `*`
   搭配凭据。

## 使用 Blueprint 部署

1. 登录 Render Dashboard。
2. 选择 **New → Blueprint**。
3. 连接包含仓库的 GitHub、GitLab 或 Bitbucket 账号。
4. 选择项目仓库与 `feat-backend-user-api` 分支，或在代码合并后选择 `main`。
5. Render 会读取仓库根目录的 `render.yaml`。
6. 按提示填写 `ALLOWED_ORIGINS`，多个前端域名用英文逗号分隔，例如：

   ```text
   https://你的前端域名.vercel.app
   ```

7. 点击部署，等待 Web Service 和 `pet-shop-db` 都显示可用。

如果 Render 要求手动配置：

| 配置 | 值 |
|---|---|
| Root Directory | `backend` |
| Build Command | `python -m pip install -r requirements.txt` |
| Start Command | `uvicorn app:app --host 0.0.0.0 --port $PORT` |
| Health Check Path | `/api/health` |
| Python Version | `3.11.9` |
| JWT_SECRET | 由 Render 随机生成 |
| DATABASE_URL | 指向 `pet-shop-db` |
| ALLOWED_ORIGINS | 前端公开域名 |

## 上线后验证

```text
https://你的后端域名/api/health
https://你的后端域名/openapi.json
```

健康检查应返回：

```json
{"code":0,"message":"success","data":{"status":"ok"}}
```

在前端 Vercel 环境变量中配置：

```text
VITE_API_BASE=https://你的后端域名/api
VITE_USE_MOCK=false
```

修改环境变量后需要重新构建前端。

后端返回的 `main_image` 可能是 `/static/...` 相对地址。前端 API 适配层会
根据 `VITE_API_BASE` 自动转换到后端域名；本地开发则由 Vite 代理
`/api`、`/static` 和 `/uploads` 到 `http://127.0.0.1:8000`。

## 免费实例限制

- 免费 Web 实例空闲后会休眠，首次请求可能需要几十秒冷启动。
- 免费 Postgres 有 1 GB 存储限制，创建 30 天后失效。
- Render 免费 Web 文件系统是临时的，上传到 `backend/uploads` 的图片会在
  重启或重新部署后丢失。长期使用需挂载持久磁盘或接入对象存储。
- 项目交付前如需更长时间保存数据，应在 Render 升级数据库；不要把
  免费数据库写进“长期运行”的说明。

## 安全要求

- `JWT_SECRET` 必须由 Render 随机生成或手动填写随机长字符串。
- `.env`、数据库连接串、密码和 token 不得提交到 Git。
- `ALLOWED_ORIGINS` 只填写实际前端域名。
- 默认管理员和演示账号密码只用于课程演示，不应视为生产安全配置。

## 前端部署（Vercel）与 SPA 回退

1. Vercel 新建项目 → Root Directory 选 `frontend`；
2. Build Command `npm run build`，Output Directory `dist`；
3. 环境变量：`VITE_API_BASE=https://你的后端域名/api`、`VITE_USE_MOCK=false`；
4. 仓库已带 `frontend/vercel.json`，把所有非静态文件路径回退到 `/index.html`——
   否则刷新 `/cart`、`/products/1` 这类前端路由会 404；
5. 部署完成后把 Vercel 域名填进后端 `ALLOWED_ORIGINS`，重新部署后端。

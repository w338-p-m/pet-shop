# 测试报告 · 宠物商店 Web 项目

| 项 | 内容 |
| --- | --- |
| 被测版本 | `main` @ `2d2cd3e`（2026-12-23，已部署上线） |
| 测试负责人 | C（后台 · 质量） |
| 线上地址 | 前端 https://pet-shopet-shop-web.onrender.com · 后端 https://pet-shop-api-x13a.onrender.com |
| 本地环境 | Windows 11 · Python 3.11.9 · Node 26.13.1 · FastAPI 0.165 · SQLAlchemy 2.1 · SQLite |
| 线上环境 | Render Singapore · Web Service（Python 3.11.9）· Static Site · PostgreSQL 18.7 |
| 运行方式 | 后端 `uvicorn main:app --port 8000`；前端 `npm run dev`（5175，代理 `/api`） |
| 测试账号 | `admin / secret123`（管理员）、`user1 / pass123`（普通用户）、`demo / 123456` |
| 报告状态 | **定稿（2026-12-23）** |

## 一、测试范围

- 用户端：注册 / 登录 / 登录守卫、商品列表（分类、搜索、分页）、商品详情、购物车、下单、我的订单、订单详情、模拟支付、取消订单、个人中心
- 管理端：后台登录与角色校验、商品管理（列表 / 新增 / 编辑 / 上下架 / 删除 / **图片上传**）、订单管理（筛选 / 明细 / 发货）、用户列表、数据统计
- 接口：认证、商品、购物车、订单、上传、后台共 6 组，30+ 个接口
- 非功能：CORS、未登录 401、越权 403、参数校验 422、并发防超卖、索引与 N+1、上传安全（类型 / 大小 / 伪装 / 权限）

## 二、测试方法

| 类型 | 工具 / 位置 | 数量 | 结果 |
| --- | --- | --- | --- |
| 后端集成测试 | `backend/tests/smoke_api.py` | **68 项** | ✅ 全部通过 |
| 订单状态机单元测试 | `backend/tests/order_state_test.py` | 3 项 | ✅ 通过 |
| 性能、索引和 N+1 检查 | `backend/tests/query_performance_test.py` | 1 项综合检查 | ✅ 通过 |
| 上传与 CORS 安全检查 | `backend/tests/security_test.py` | 11 项 | ✅ 通过 |
| 前端构建 | `npm run build` | 1700+ 模块 | ✅ 通过 |
| 接口契约 | `docs/api/pet-shop-openapi.json`（OpenAPI 3.0） | 23 个操作 | 已随代码更新 |
| 冒烟测试集 | `docs/api/smoke.postman_collection.json` | 23 请求 / 55 断言 | 已随代码更新 |
| 手工冒烟 | 见下表 | 15 条 | 通过（接口层已验） |
| 线上浏览器回归 | 无头 Edge / Chrome（puppeteer-core） | 见第六节 | ✅ 通过 |
| 兼容性测试 | Edge · Chrome · 手机视口 390×844 | 见第七节 | ✅ 通过 |

> 2026-12-23 全量回归：`smoke 68` + `state 3` + `security 11` + `perf 1` = **83 项自动化检查全部通过**，`npm run build` 通过。
> 小提示：若本机开启了加速器/系统代理（WinINET），跑 urllib 的 smoke 前先设 `NO_PROXY=127.0.0.1,localhost`（本次回归踩过，设后 68/68 通过）。

## 三、冒烟用例（15 条核心）

| 编号 | 模块 | 用例 | 步骤 / 输入 | 预期 | 结果 |
| --- | --- | --- | --- | --- | --- |
| TC-01 | 账号 | 注册新用户 | 注册页填 用户名/密码/昵称 | 200，返回 token + 用户信息 | 通过 |
| TC-02 | 账号 | 错误密码登录 | user1 / wrongpass | 401 + 提示「用户名或密码错误」 | 通过（BUG-05 修复后） |
| TC-03 | 账号 | 未登录访问购物车 | 清 token → 访问 /cart | 跳 /login?redirect=… | 通过 |
| TC-04 | 商品 | 列表分页 | 首页第 1 页 | 每页 6 条，共 19 条 | 通过 |
| TC-05 | 商品 | 关键词搜索 | 搜「猫」 | 只出现名称含「猫」的商品 | 通过 |
| TC-06 | 商品 | 分类筛选 | 点「水族」 | 只显示水族分类商品 | 通过 |
| TC-07 | 商品 | 商品详情 | 点商品卡片 | 详情页显示名称/价格/库存/销量 | 通过 |
| TC-08 | 购物车 | 加入购物车 | 详情页加入购物车 ×1 | 导航角标 +1，购物车多一行 | 通过 |
| TC-09 | 购物车 | 改数量 / 删除 | 购物车改 2 件 / 删除 | 合计同步变化、行消失 | 通过 |
| TC-10 | 订单 | 提交订单 | 结算页填收货人/手机/地址 → 提交 | 生成订单，跳订单详情，购物车清空 | 通过（BUG-01 修复后，线上实测） |
| TC-11 | 订单 | 模拟支付 | 订单详情点「模拟支付」 | 状态 待支付 → 已支付 | 通过 |
| TC-12 | 订单 | 取消订单 | 待支付订单点「取消」 | 状态 → 已取消，库存回滚 | 通过 |
| TC-13 | 后台 | 未登录访问后台 | 直接访问 /admin/products | 跳 /admin/login?redirect=… | 通过 |
| TC-14 | 后台 | 普通用户进后台 | user1 登录后访问 /admin | 被守卫拦回登录页；直调后台接口 403 | 通过 |
| TC-15 | 后台 | 商品增/改/上下架/删 | 弹窗新增 → 编辑 → 下架 → 删除 | 每一步列表立刻刷新 | 通过 |

## 四、自动化覆盖的补充用例（节选）

| 类别 | 检查 | 结果 |
| --- | --- | --- |
| 权限 | 无 token 调后台 → 401；普通用户 → 403；admin → 200 | ✅ |
| 参数 | 缺字段 / 负库存 / price 非整数 → 422 | ✅ |
| 库存 | 两个人并发抢最后一件，只能成功一个；库存不为负 | ✅ |
| 事务 | 多商品订单中一件库存不足 → 整单回滚，库存不变 | ✅ |
| 状态机 | 待支付→已支付→已发货→已完成；非法迁移 422；取消回滚库存 | ✅ |
| 幂等 | 重复发货 → 422；重复取消 → 422 | ✅ |
| 安全 | 后台用户列表不返回 password_hash；订单越权 403 | ✅ |
| 上传 | 未登录 401 / 普通用户 403 / 伪装图 422 / 非法扩展名 422 / >2MB 422 / 合法 PNG 200 + 随机文件名 | ✅（`security_test.py` 11 项） |
| 性能 | 订单/商品索引命中，列表查询次数固定（无 N+1） | ✅ |
| CORS | 白名单预检 200（含线上域名）；非白名单来源被拒 | ✅ |

## 五、缺陷记录

| 编号 | 发现日期 | 现象 | 根因 | 级别 | 状态 |
| --- | --- | --- | --- | --- | --- |
| BUG-01 | 12-20 | 前端加购后点「提交订单」→ 422「购物车为空」 | 前端购物车是 Pinia+localStorage，从未调后端 `/api/cart`；而后端 `POST /api/orders` 按**服务端购物车**下单 | **P0** | ✅ 已修（`014fac7`）：Checkout 提交前先把本地购物车同步到 `/api/cart` |
| BUG-02 | 12-09 | 后台用 admin/secret123 登录失败 | `api/auth.js` 被 `USE_MOCK=true` 接管，`mockLogin` 只认 `admin/123456` | P1 | ✅ 已修：后台登录走独立的 `adminLogin()` 直连后端 |
| BUG-03 | 12-20 | 合并 A/B 分支后 `api/product.js`、`mock/products.js` 冲突 | 两边各自加了字段映射 | P1 | ✅ 已修：统一 `normalizeProduct`（B 的页面字段 + A 的资产地址解析） |
| BUG-04 | 12-06 | Apifox 导入后查询参数丢失、断言失败 | Postman 字符串 URL 的 query 被 Apifox 丢弃 | P2 | ✅ 已修：导入文件改用 query 数组 |
| BUG-05 | 12-23 | 登录输错密码看不到「用户名或密码错误」，反被当"登录已过期" | 401 拦截器把登录/注册接口的 401 也当成会话过期处理 | P1 | ✅ 已修（`72adeb6`）：登录/注册的 401 走正常错误提示；已上线验证 |
| BUG-06 | 12-23 | 线上部署启动失败：`password authentication failed for user "pet_shop"` | Render 环境变量 `DATABASE_URL` 粘贴时被折行，多了 2 个换行符（98 字符 vs 正确 95） | P1（部署） | ✅ 已修：重新填入无换行的 Internal Database URL，部署成功 |
| BUG-07 | 12-23 | 线上刷新 `/orders` 等前端子路由 404 | Render Static Site 没有 SPA 回退规则 | P1 | ✅ 已修：加 Rewrite `/* → /index.html`（200）；另提交 `frontend/vercel.json`（Vercel 用） |

**未解决缺陷：无（当前 P0/P1 全部关闭）。**

> 平台限制（非缺陷）：Render「Public Git Repository」不支持 auto-deploy —— push 后在服务页点 **Manual Deploy → Deploy latest commit**。2026-12-23 已手动部署 `2d2cd3e`。

## 六、线上回归记录（2026-12-23，无头浏览器跑生产环境）

| # | 场景 | 结果 |
| --- | --- | --- |
| 1 | 首页 19 件商品 / 4 页 | ✅ |
| 2 | 登录 `user1 / pass123` → 跳首页、token 写入 | ✅ |
| 3 | 错误密码 → 提示「用户名或密码错误」 | ✅（BUG-05 修复验证） |
| 4 | 商品详情 → 加入购物车 → 购物车页 | ✅ |
| 5 | 去结算 → 填收货人/手机/地址 → 提交订单 → `/orders/2` 下单成功·待支付 | ✅ |
| 6 | 我的订单 / 订单详情 / 个人中心 | ✅ |
| 7 | 后台登录 `admin / secret123` → `/admin/products` | ✅ |
| 8 | 商品管理 / 新增商品弹窗 / 订单管理 / 用户管理 / 数据统计 | ✅ |
| 9 | 直接刷新 `/orders` → 200（SPA rewrite 生效） | ✅ |
| 10 | CORS 预检：`Origin: https://pet-shopet-shop-web.onrender.com` → 200 + 正确 ACAO | ✅ |
| 11 | `GET /api/health` → `{"code":0,"message":"success","data":{"status":"ok"}}` | ✅ |

## 七、兼容性测试（12-23）

| 端 | 环境 | 检查 | 结果 | 截图 |
| --- | --- | --- | --- | --- |
| Edge（Chromium） | Edge 159 · Windows 11 · 1440×1000 | 首页 / 详情 / 登录 / 购物车 / 结算 / 订单 / 后台 | ✅ 正常 | `docs/screenshots/01-…14-…` |
| Chrome | Chrome for Testing 159.0.8154.112 · Windows 11 · 1440×1000 | 首页 / 详情 / 登录 → 登录成功 | ✅ 正常 | `docs/screenshots/18-chrome-home.png`；19-chrome-product.png；20-chrome-login.png |
| 手机 | 390×844 视口（iPhone UA） | 首页 / 商品详情 / 登录 | ✅ 响应式正常（导航换行、单列卡片） | `docs/screenshots/15-…17-mobile-…` |

> 三端均通过线上站点（https://pet-shopet-shop-web.onrender.com）实测并截图留证。

## 八、结论

- 核心链路「注册 → 浏览 → 详情 → 加购 → 下单 → 支付 → 后台发货」**全部通过**，且已在 **Render 线上环境**验证。
- 越权 / 未登录 / 非法状态 / 库存边界 / 上传安全 / CORS 等异常路径均有自动化覆盖。
- 12-23 全量回归 83 项自动化检查通过；线上回归 11 项通过；三端兼容性通过。
- 已知未实现（P0 以外）：自动化 UI 测试（本次为 puppeteer 一次性脚本，未入库为 CI）。
- **建议发布版本：`main` @ `2d2cd3e`（2026-12-23）**。
- 线上限免说明：Render 免费实例闲置约 15 分钟休眠，首次访问需 30–50 秒；上传图片在重新部署后会丢失；免费 Postgres 2027-01-22 到期。

---

附：一键复跑的步骤

```powershell
# 1) 后端
cd backend
python -m uvicorn main:app --port 8000
# 2) 另一个终端（开了系统代理时先 $env:NO_PROXY='127.0.0.1,localhost'）
python tests/smoke_api.py
python -m unittest tests/order_state_test.py
python tests/query_performance_test.py
python tests/security_test.py
```

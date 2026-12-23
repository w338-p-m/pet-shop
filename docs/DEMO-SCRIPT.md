# 5 分钟演示脚本（定稿 · 2026-12-23）

> **主用线上**：<https://pet-shopet-shop-web.onrender.com>
> 免费实例闲置约 15 分钟会休眠 → **答辩前先打开首页等它醒来**（30–50 秒）
> **备用本地**：后端 8000 + 前端 5175（`cd backend && uvicorn main:app --port 8000`；`cd frontend && npm run dev`）
> 账号：管理员 `admin / secret123` · 普通用户 `user1 / pass123` · `demo / 123456`
> 后台入口：`/admin/login`

---

## 0 · 开场（20 秒）

> "我们的宠物商店是前后端分离的 Web 项目：Vue 3 + Element Plus 前端，FastAPI + SQLAlchemy 后端，JWT 鉴权，共 6 张表。我负责后台和测试。"

## 1 · 用户端：浏览 → 搜索 → 详情（60 秒）

1. 打开线上首页 —— 19 件商品、分类、分页（每页 6 条）
2. 点分类「水族」→ 只剩水族；搜「猫」→ 猫咪相关
3. 点任意商品 → 详情页（库存、销量、描述）

## 2 · 用户端：加购 → 下单 → 支付（90 秒）

4. 详情页点 **「加入购物车」** → 右上角购物车角标 +1
5. 点购物车 → 改数量 → 合计跟着变
6. 点 **去结算** → 填收货人 / 手机 / 地址 → **提交订单**
   > "这里我修过一个 P0：前端购物车在 Pinia+localStorage，后端下单读的是 /api/cart —— 提交前先把本地购物车同步到服务端。"
7. 订单详情 → **模拟支付** → 状态「已支付」
8. （可选）右上角昵称 → **个人中心**，改昵称 → 保存

## 3 · 管理端：登录 + 商品管理（70 秒）

9. 打开 <https://pet-shopet-shop-web.onrender.com/admin/login>，先试 **user1 / pass123** → 被拒（只有 admin 角色能进）
   > "角色校验：普通用户进不了后台；直接调后台接口也是 403。"
10. 换 **admin / secret123** → 商品管理
11. 点 **新增商品** → 弹窗填写 → 点 **「上传图片」** 选一张图（预览出现）→ 新增成功 → 列表多一条
12. 编辑 / 下架 / 删除 任选一个演示

## 4 · 管理端：订单 → 发货（60 秒）

13. 点 **订单管理** → 状态筛选「已支付」→ 展开行看明细（收货人 + 商品）
14. 点 **发货** → 状态变「已发货」；再点一次 → 422（口述：重复发货被拒）

## 5 · 管理端：用户 / 统计 / 权限守卫（30 秒）

15. **用户管理** → 只读列表（含 role）
16. **数据统计** → 商品 / 订单 / 待发货 / 销售额 / 用户数
17. 右上角 **退出登录** → 直接访问 `/admin/products` → 被弹回登录页（路由守卫）
18. （可选）随便输个错误地址 → 404 页

## 6 · 收尾（20 秒）

> "测试：83 项自动化检查全过（68 集成 + 3 状态机 + 11 安全 + 1 性能）；15 条冒烟用例；7 个缺陷全部关闭（含 1 个 P0）。
> 已部署在 Render 线上：前端 Static Site、后端 Web Service、PostgreSQL。
> 分工：A 用户端后端、B 用户端前端、C 后台 + 测试。"

---

## 可能被问到的问题 · 一句话答

| 问题 | 答 |
| --- | --- |
| 为什么用 JWT 不用 session | 前后端分离 + 无状态，前端放 `localStorage`，请求头 `Authorization: Bearer` |
| 401 和 403 的区别 | 401 没登录 / token 无效；403 登录了但没权限（普通用户调后台） |
| 登录接口的 401 呢 | 那是"账号密码错误"，和会话过期的 401 是两回事（BUG-05 修过） |
| 怎么防超卖 | 事务里 `UPDATE products SET stock=stock-? WHERE id=? AND stock>=?`，影响行数 0 则回滚 |
| 金额为什么用分 | 避免浮点误差，前端展示时 ÷100 |
| 怎么保证前端字段对得上 | 后端 snake_case，前端在 `api/*.js` 一层做 camelCase + 分→元转换 |
| 订单为什么要快照 | 商品改价不影响历史订单（order_items 存 product_name/price） |
| 你们测了多少 | 83 项自动化 + 15 条冒烟 + 11 项线上回归 + 三端兼容（见 TEST-REPORT.md / .pdf） |
| 后台怎么防越权 | 路由守卫查 `user.role === 'admin'`，后端依赖 `require_admin` 兜底（403） |
| 上传怎么保证安全 | 仅 admin；扩展名 + Content-Type + PIL 解码校验；重编码去元数据；≤2MB；随机文件名 |
| 怎么上线的 | Render：Static Site + Web Service + Postgres；CORS 白名单；SPA rewrite `/* → /index.html` |
| 部署踩了什么坑 | `DATABASE_URL` 粘贴折行带换行→认证失败；Public Git Repo 不支持自动部署→手动 Manual Deploy |

## 演示前 2 分钟自检

```powershell
# 1) 先打开线上首页预热（等免费实例醒来，30–50s）
curl https://pet-shop-api-x13a.onrender.com/api/health   # {"code":0,...}
# 2) 确认首页 19 件商品、能登录
# 3) 若线上迟迟不醒 → 切本地 5175（先起 8000 + 5175）
# 4) 准备一张 <2MB 的 jpg/png 用来演示上传
```

> 线上前端：https://pet-shopet-shop-web.onrender.com
> 线上后端：https://pet-shop-api-x13a.onrender.com （`/api/health`、`/docs`）

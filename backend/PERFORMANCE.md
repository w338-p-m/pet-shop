# 后端性能加固（2026-12-21）

## 复合索引

| 表 | 索引 | 用途 |
|---|---|---|
| products | `ix_products_status_category_id(status, category_id)` | 用户商品列表按上架状态和分类筛选 |
| orders | `ix_orders_user_status(user_id, status)` | 当前用户按状态查看订单 |
| orders | `ix_orders_status_id(status, id)` | 后台按状态筛选并倒序显示订单 |

外键字段原有的单列索引继续保留。已有数据库启动时会自动补建缺失索引。

## N+1 检查

关系数据通过批量加载或 JOIN 查询，不按主记录逐条查询：

- 商品列表：`joinedload(Product.category)`
- 购物车：`joinedload(Cart.product)`
- 用户订单：`selectinload(Order.items)`
- 后台订单：`joinedload(Order.user)` + `selectinload(Order.items)`

自动化查询计数结果：

```text
商品列表：2 条 SELECT（统计总数 + 商品与分类 JOIN）
购物车：1 条 SELECT（购物车项与商品 JOIN）
用户订单：3 条 SELECT（总数 + 订单 + 批量明细）
后台订单：3 条 SELECT（总数 + 订单与用户 JOIN + 批量明细）
```

这些次数与订单明细数量无关，不存在 N+1。

运行检查：

```powershell
python tests/query_performance_test.py
```

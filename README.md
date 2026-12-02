# 印正 · 体育馆球拍拍面贴纸校角复印

风岬体育馆课务室给旧教学拍重印非比赛用记号。班长用一张纸记横纵贴偏，弯缘校角和纸膜库存另记一张，试切失败后余量容易算错。这里把拍面模板、两轴偏移、纸卷实际发料和报废核对相连。拍面和全部测量采用合成示例。

```sh
cp .env.example .env
docker compose up -d --build --wait
curl -fsS http://127.0.0.1:18485/health
docker compose exec -T backend python -m scripts.seed_demo
```

网关 18485，API 19485，数据库 17985。契约见 `/openapi.json`。三个账号均在 `/auth/login` 换 JWT。

| 账号 | 演示密码 | 工作 |
|---|---|---|
| operator | operator-hexin-demo | 填拍面及压合条件、领取贴纸转移条 |
| admin | admin-hexin-demo | 录入历史偏差、测量实际贴偏并办结 |
| viewer | viewer-hexin-demo | 查询模板、印次和卷料去向 |

1. 08:30 查 `/face-patterns/HEAD-230`，宽 230 mm。
2. 调用 `POST /reprints`。本次压力档 5，模拟倾角 2°。
3. 查 worker 结果中的两轴补偿与边缘限度。裁条按当次估偏连同同卷最近废条的额外偏差（两轴取实测残差减裁切补偿和当时估偏，无废条按预测）合成最终补偿，越边缘限度只停该卷发料。
4. 向 `/cut-strip` 提交卷号。190 mm 卷不够宽，换 240 mm。整单同时只发一条待测。
5. 主管提交 `/transfer-strips/{id}/measure` 横纵残差。横向 1.7 mm 的转移条记废耗到原卷，原印次允许重切；换压力或倾角走 `POST /reprints/{id}/recut` 重新估偏，推算失败重试不重复记废。
6. 实测横向 0.2 mm、纵向 -0.3 mm 后，印次和贴纸一起结项。领用、废耗与每条的补偿、实测按印次回查。

四个输入为跨度、弯缘、压力挡和倾角。使用三成分 PLS 拟合横纵偏差，末六条留样报告各自 MAE，再用全量重拟合。补偿和实际测量分别记录。五服务为 API 网关、FastAPI、Python worker、PostgreSQL、Redis。迁移和状态在 `backend/migrations` 与 `backend/domain`。本地可用 Compose 启 db、redis，在 backend 安装依赖后分别运行 `uvicorn main:app` 与 `python -m core.queue_worker`。配置见 `.env.example`，许可见 LICENSE。

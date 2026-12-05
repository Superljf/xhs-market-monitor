# 小红书股市债券舆论监测

可复用的静态监测页，加上通过**已签约的官方或付费数据接口**更新快照的采集脚本。

本页是舆论观察，不是投资建议。当前内嵌的是 2026-12-05（亚洲/上海）收集与扩充的约 84 条公开笔记样本，不是某个板块的全量数据。

本项目**不会**爬取 xiaohongshu.com 网页，也不会绕过登录或反爬。

## 本地打开监测页

需要 Python 3.10+。

```bash
python scripts/serve.py
```

浏览器打开 http://127.0.0.1:4173/ 。也可以把 `web/` 目录部署到 GitHub Pages（仓库设置里 Pages 的源选 `web` 文件夹）。

页面上可以按主题、情绪筛选，或搜索标题和作者，并跳转到原帖链接。本地服务下点「刷新最新」会调用 `POST /api/refresh`，按 `.env` 里配置的通用 HTTPS 接口拉最新快照并写回 `data/notes.json`、`web/snapshot.js`。纯静态托管（如 GitHub Pages）没有该接口，需本地 `serve.py` 或先跑采集脚本。电脑网页有时打不开原帖，手机 App 通常可以。

## 用官方或付费接口更新数据

1. 复制 `.env.example` 为 `.env`。
2. 按你签约后拿到的接口文档，填写 `XHS_API_BASE_URL`、`XHS_API_KEY` 等。
3. 如有需要，再改 `XHS_API_PATH`、请求参数或 `collectors/paid_api.py` 里的字段映射。
4. 安装依赖并采集：

```bash
python -m pip install -r requirements.txt
python scripts/collect.py
```

脚本会写入 `data/notes.json` 和 `web/snapshot.js`，刷新监测页即可看到新快照。可先加 `--dry-run` 只检查接口，不写文件。

官方开放平台入口可参考：

- [小红书开放平台](https://open.xiaohongshu.com/)
- [聚光营销平台](https://ad.xiaohongshu.com/)
- [蒲公英](https://pgy.xiaohongshu.com/)

这些平台通常覆盖商家、广告或达人投放数据。具体能取哪些字段，以你签约的接口文档为准。

## 目录

```
data/notes.json          快照数据
web/                     监测页（GitHub Pages 源目录）
collectors/paid_api.py   官方或付费 HTTP 接口采集
scripts/collect.py       更新快照
scripts/serve.py         本地预览
```

不要把 `.env` 或密钥提交到 Git。

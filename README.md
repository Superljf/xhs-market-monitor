# 小红书股市债券舆论监测

本地舆论观察页：用已签约的官方或付费接口刷新快照。不是投资建议，也不是全量数据。

本项目**不会**爬取 xiaohongshu.com 网页，也不会绕过登录或反爬。

## 本地使用

需要 Python 3.10+。

1. 复制 `.env.example` 为 `.env`，填入签约后的 `XHS_API_BASE_URL`、`XHS_API_KEY` 等。
2. 安装依赖并启动：

```bash
python -m pip install -r requirements.txt
python scripts/serve.py
```

3. 浏览器打开 http://127.0.0.1:4173/  
   点「刷新」会调用本地 `POST /api/refresh`，按 `.env` 拉最新数据并写回 `data/notes.json`、`web/snapshot.js`。

也可不启服务，只跑采集：

```bash
python scripts/collect.py
```

可加 `--dry-run` 只检查接口，不写文件。

## 目录

```
data/notes.json          快照数据
web/                     监测页
collectors/paid_api.py   官方或付费 HTTP 接口采集
scripts/collect.py       命令行更新快照
scripts/serve.py         本地服务（页面 + 刷新接口）
```

不要把 `.env` 或密钥提交到 Git。

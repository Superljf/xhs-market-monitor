# 小红书股市债券舆论监测

本地舆论观察页：用**样板快照**演示社区在聊的股市、债券话题（主题词、情绪、热议帖）。不是投资建议，不是全量真实抓取。

本项目**不会**爬取 xiaohongshu.com 网页，也不会绕过登录或反爬。

## 本地使用

需要 Python 3.10+。

```bash
python scripts/serve.py
```

浏览器打开 http://127.0.0.1:4173/  

- 页面展示「社区在聊什么」与笔记列表  
- 点「刷新」会在本地**追加**一批样板（默认约 15 条），保留已有数据并写回 `data/notes.json`、`web/snapshot.js`（不访问外网，不需要 `.env`）

也可命令行生成：

```bash
python scripts/collect.py
```

## 目录

```
data/notes.json             快照数据
web/                        监测页
collectors/sample_data.py   本地样板生成
collectors/paid_api.py      预留：签约接口采集（当前刷新未使用）
scripts/collect.py          命令行更新样板
scripts/serve.py            本地服务（页面 + 刷新）
```

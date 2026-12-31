# InsightBase

**带权限、引用与评测的多租户 RAG 知识库。**

> 公开构建中 · 目标关卡 F6 · README 会随每一层交付更新。

## 当前状态

- F1–F3：AI Chat 全栈基础（鉴权、流式、持久化、限流、CI、部署）
- F4–F6：文档接入、混合检索、重排、引用、RBAC、离线评测

## 计划范围

- 上传 Markdown / HTML / PDF；文档版本、租户与权限元数据
- 全文 + 向量检索、RRF、重排、基于证据的回答
- 证据不足时拒答；引用可核验
- 评测集覆盖检索与生成指标，并接入回归测试
- Docker / CI / 部署 / trace

## 本地环境与 API 连通性检查

`.env` 已被 `.gitignore` 忽略；不要提交密钥或把密钥贴到聊天里。

```bash
cd github/projects/insightbase
cp .env.example .env
# 编辑 .env：填入 DeepSeek / 百炼的真实 key、百炼业务空间 Base URL 和模型 ID
python3 scripts/check_providers.py
```

脚本只打印调用状态、耗时和简短回复，不会打印密钥。百炼 API Key 按地域绑定；请使用北京地域 Key 与对应 Base URL，并以百炼控制台显示的模型 ID 为准。

> 只编辑 `.env`，不要把自己的真实 Key 填进受 Git 跟踪的 `.env.example`。  
> 百炼的 `model` 参数要填字符串模型 ID（如 `qwen4-max` 或 `qwen3.8-flash`），不要填控制台的数字编号；数字编号会返回 `404 model_not_found`。

**本项目不会使用任何公司数据或用户数据。**

作品集：[hanzhongshuai.github.io/ai](https://hanzhongshuai.github.io/ai/)

---

### English summary

A multi-tenant RAG knowledge base with permissions, citations and evals. Building in public; target gate F6. No company or user data is used.

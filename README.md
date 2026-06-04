# Lecture Agent（课程教学智能体）

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Service-green)
![RAG](https://img.shields.io/badge/Architecture-RAG-orange)
![FAISS](https://img.shields.io/badge/VectorStore-FAISS-purple)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

Lecture Agent 是一个面向课程教学场景的自部署智能体系统。它采用“教师端 FastAPI 服务 + 多学生访问”的结构，支持课程资料问答、实践/研究建议生成、学生问题记录和教师端分析。

这个项目更适合课程演示、课堂内网部署、GitHub 展示和简历项目说明；它不是多租户 SaaS 平台。

## 功能特性

- 基于课程资料的 RAG 问答
- 按章节构建 FAISS 向量库
- 基于章节画像的 Router 路由检索
- 学生端 JWT 登录
- API Key 保护学生接口
- Teacher Key 保护教师管理接口
- 教师控制台：`/teacher/ui`
- 学生 Web 入口：`/student/ui`
- MySQL 记录学生账号和提问日志
- 提问日志支持本地 JSONL fallback
- 支持开发/教学环境自签名 HTTPS 证书生成

## 系统结构

```text
学生浏览器 / 学生客户端
        |
        |  /auth/login
        |  /student/qa
        |  /student/practice
        v
教师端 FastAPI 服务
        |
        |-- Router：选择相关章节
        |-- Retriever：按章节 FAISS 检索
        |-- LLM：OpenAI-compatible Chat API
        |-- MySQL：学生账号与提问日志
        |-- Teacher Console：/teacher/ui
        |-- Student Portal：/student/ui
```

## 项目目录

```text
agent/
  auth/                 密码哈希与 JWT
  db.py                 MySQL 连接与 student_questions 建表
  db_students.py        students 建表与学生账号操作
  llm.py                OpenAI 兼容 LLM 调用
  retriever.py          向量库构建与检索
  router.py             章节路由
server/
  server.py             FastAPI 主应用与学生接口
  auth_api.py           学生登录
  teacher_admin_api.py  学生导入与账号管理
  teacher_analytics_api.py
  teacher_ui.py         教师控制台
  student_ui.py         学生 Web 页面
client/
  client.py             学生命令行客户端
  student_run.sh        Linux 启动脚本
  student_run.bat       Windows 启动脚本
scripts/
  init_mysql.py         初始化数据库和表
  teacher_run_http.bat
  teacher_run_https.bat
  generate_dev_certs.ps1
data/
  ch01/, ch02/, ...     课程文本资料
```

## 环境要求

- Python 3.10+
- MySQL 8.x 或兼容版本
- OpenSSL，仅在需要生成开发证书时使用
- OpenAI 兼容的 Chat Completion 接口，例如 DeepSeek、OpenAI、智谱或兼容网关

安装服务端依赖：

```bash
pip install -r requirements.txt
```

学生命令行客户端依赖：

```bash
cd client
pip install -r requirements.txt
```

## 配置

复制配置模板：

```bash
cp .env.example .env
```

核心配置示例：

```env
OPENAI_API_KEY=replace_me
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_MODEL_ID=deepseek-chat

MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=course_agent
MYSQL_PASSWORD=your_password
MYSQL_DB=course_agent

LECTURE_AGENT_API_KEY=replace_me
LECTURE_AGENT_API_KEY_HEADER=X-API-Key

JWT_SECRET=please_change_me
TEACHER_API_KEY=change_me
```

不要提交 `.env`、真实 API Key、数据库密码、学生名单、生成的证书和向量库文件。

## 首次运行

1. 填写 `.env`。

2. 初始化 MySQL：

```bat
scripts\init_mysql.bat
```

也可以运行：

```bash
python scripts/init_mysql.py
```

3. 准备课程资料：

```text
data/ch01/*.txt
data/ch02/*.txt
data/ch03/*.txt
```

4. 构建向量库：

```bash
python agent/retriever.py
```

构建后会生成：

```text
vector_store/chXX/index.faiss
vector_store/chXX/docs.pkl
vector_store/chXX/kb_profile.npy
```

5. 启动服务。

HTTP 联调用：

```bat
scripts\teacher_run_http.bat
```

HTTPS 部署用：

```bat
scripts\generate_dev_certs.bat
scripts\teacher_run_https.bat
```

6. 打开教师控制台：

```text
https://<teacher-ip>:8000/teacher/ui
```

7. 初始化学生表并导入学生 CSV。

CSV 格式：

```csv
student_no,display_name,password,is_active
20250001,Alice,InitPass123,1
20250002,Bob,InitPass123,1
```

## 学生端使用

推荐使用浏览器入口：

```text
https://<teacher-ip>:8000/student/ui
```

也可以使用 Linux 命令行客户端：

```bash
cd client
chmod +x student_run.sh
./student_run.sh
```

Windows 命令行客户端：

```bat
client\student_run.bat
```

如果 HTTPS 使用项目生成的私有 CA，需要把 `certs/ca.crt` 下发给学生，并在学生端配置：

```env
REQUESTS_CA_BUNDLE=ca.crt
```

## API 概览

健康检查：

```http
GET /healthz
```

学生登录：

```http
POST /auth/login
```

```json
{
  "student_no": "20250001",
  "password": "InitPass123"
}
```

课程问答：

```http
POST /student/qa
```

需要 API Key 和 Bearer Token。

```json
{
  "question": "认证流程在什么时候启动？",
  "top_k": 3,
  "session_id": "optional-session-id"
}
```

实践/研究建议：

```http
POST /student/practice
```

```json
{
  "topic": "隐私保护通信",
  "session_id": "optional-session-id"
}
```

教师端接口需要同时携带：

```text
X-API-Key: <LECTURE_AGENT_API_KEY>
X-Teacher-Key: <TEACHER_API_KEY>
```

常用教师接口：

```text
GET  /teacher/students
POST /teacher/students/init
POST /teacher/students/import_csv
GET  /teacher/questions
POST /teacher/cluster
```

## HTTPS 证书

生成开发证书：

```bat
scripts\generate_dev_certs.bat
```

可在 `.env` 中配置：

```env
CERT_COMMON_NAME=192.168.1.10
CERT_DNS_NAMES=localhost
CERT_IP_ADDRESSES=127.0.0.1,192.168.1.10
CERT_DAYS=825
```

如果学生通过校园网访问，请把教师机局域网 IP 写入 `CERT_IP_ADDRESSES`。如果教师机 IP 改变，需要重新生成证书。

## GitHub 提交注意事项

以下内容应保持未提交状态：

- `.env`
- `client/student.env`
- `certs/` 中生成的证书和私钥
- `vector_store/`
- `data/question_logs.jsonl`
- 学生名单 CSV，例如 `students.csv` 或 `test.csv`
- `__pycache__/`、`.idea/`、虚拟环境目录

`.gitignore` 已经覆盖这些内容。提交前建议运行：

```bash
git status --short
```

确认没有密钥、证书、学生名单或运行产物被加入暂存区。

## 已知限制

- MySQL 是学生登录和教师分析的必需组件。
- JSONL fallback 只用于提问日志，不用于学生登录。
- 向量库重建目前通过脚本完成，尚未内置 Web 按钮。
- 自签名 HTTPS 适合教学/内网部署，正式公网部署建议使用可信 CA。

## Roadmap

- 教师控制台增加一键重建向量库
- 教师控制台提供示例 CSV 和 CA 证书下载
- 增加按章节统计的教学分析
- 优化学生 Web 端的答案复制、导出和历史会话

## Author

Sunny / Sunnyw1nd

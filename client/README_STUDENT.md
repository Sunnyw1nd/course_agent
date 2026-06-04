# Lecture Agent 学生端说明

学生可以使用浏览器页面，也可以使用轻量命令行客户端。

## 浏览器入口

打开：

```text
https://<teacher-ip>:8000/student/ui
```

需要填写：

- 教师提供的 API Key
- 学号
- 密码

如果教师端使用自签名或私有 CA 证书，浏览器需要先信任教师下发的 CA 证书，否则可能出现证书警告。

## Linux 命令行客户端

```bash
cd client
python3 -m venv .venv
source .venv/bin/activate
chmod +x student_run.sh
./student_run.sh
```

首次运行会提示填写：

- Server URL
- API Key
- Student No
- Password
- 是否使用 `ca.crt`

如果使用 HTTPS 且教师端采用私有 CA，请把教师下发的 `ca.crt` 放在：

```text
client/ca.crt
```

也可以手动创建 `student.env`：

```env
LECTURE_AGENT_SERVER_URL=https://<teacher-ip>:8000
LECTURE_AGENT_API_KEY=replace_me
LECTURE_AGENT_API_KEY_HEADER=X-API-Key
REQUESTS_CA_BUNDLE=ca.crt
STUDENT_NO=20250001
STUDENT_PASSWORD=InitPass123
```

如果只是 HTTP 联调，可以改成：

```env
LECTURE_AGENT_SERVER_URL=http://<teacher-ip>:8000
```

并删除：

```env
REQUESTS_CA_BUNDLE=ca.crt
```

## Windows 命令行客户端

双击运行：

```text
student_run.bat
```

## 常见问题

- `401`：API Key、学号或密码错误。
- `503`：教师端 MySQL 未配置或无法连接。
- SSL 证书错误：确认 `ca.crt` 是否存在，并且是否和教师端当前证书匹配。
- 连接超时：检查教师机 IP、端口 `8000`、防火墙和校园网访问策略。

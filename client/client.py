import os
import uuid
import requests
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "student.env"))

API_KEY = os.getenv("LECTURE_AGENT_API_KEY", "").strip()
API_KEY_HEADER = os.getenv("LECTURE_AGENT_API_KEY_HEADER", "X-API-Key").strip()
SERVER_URL = os.getenv("LECTURE_AGENT_SERVER_URL", "https://127.0.0.1:8000").rstrip("/")

SESSION_ID = os.getenv("SESSION_ID") or str(uuid.uuid4())
TOKEN = None


def _read_detail(resp: requests.Response) -> str:
    """尽量从 FastAPI JSON 错误体里读 detail；否则读文本。"""
    try:
        j = resp.json()
        if isinstance(j, dict):
            return str(j.get("detail") or j)
        return str(j)
    except Exception:
        return (resp.text or "").strip()[:500]


def _is_token_related_401(detail: str) -> bool:
    """
    判断 401 是否更像 token 过期/缺 token/鉴权头问题，而不是账号密码错。
    只在 token 相关时才自动重登一次。
    """
    d = (detail or "").lower()
    keywords = [
        "token", "jwt", "expired", "invalid token",
        "not authenticated", "authentication",
        "bearer", "signature", "decode"
    ]
    return any(k in d for k in keywords)


def _friendly_http_error(resp: requests.Response) -> str:
    """将常见错误转成用户可操作的提示。"""
    detail = _read_detail(resp)
    d = (detail or "").lower()

    if resp.status_code == 401:
        # APIKey 问题（你后端 detail 里通常会提到 header 名称）
        if "api key" in d or "x-api-key" in d or "provide header" in d:
            return (
                "401：API Key 缺失或错误。\n"
                f"- 请检查 student.env 里的 LECTURE_AGENT_API_KEY\n"
                f"- 并确认服务端要求的 header 名称（默认 {API_KEY_HEADER}）\n"
                f"详情：{detail}"
            )

        # 账号密码/禁用
        if "credential" in d or "password" in d or "inactive" in d or "disabled" in d:
            return (
                "401：学号/密码错误，或账号已被禁用。\n"
                "- 请联系老师确认账号信息（或重新导入学生表）。\n"
                f"详情：{detail}"
            )

        # token 相关但最终仍失败
        if _is_token_related_401(detail):
            return (
                "401：登录态失效（token 过期/无效）。已尝试自动重登仍失败。\n"
                f"详情：{detail}"
            )

        return f"401 未授权：{detail}"

    if resp.status_code == 503:
        return (
            "503：服务不可用（常见原因：MySQL 未配置/不可连接，或服务端正在启动）。\n"
            f"详情：{detail}"
        )

    if resp.status_code >= 400:
        return f"{resp.status_code}：请求失败。\n详情：{detail}"

    return detail


def _login() -> str:
    url = f"{SERVER_URL}/auth/login"

    headers = {}
    if API_KEY:
        headers[API_KEY_HEADER] = API_KEY

    no = os.getenv("STUDENT_NO")
    pw = os.getenv("STUDENT_PASSWORD")
    if not no or not pw:
        raise RuntimeError("Missing STUDENT_NO / STUDENT_PASSWORD. Please set them in student.env.")

    resp = requests.post(
        url,
        json={"student_no": no, "password": pw},
        headers=headers,
        timeout=30,
    )

    if resp.status_code >= 400:
        raise RuntimeError(_friendly_http_error(resp))

    data = resp.json()
    token = data.get("access_token")
    if not token:
        raise RuntimeError(f"Login failed: missing access_token in response: {data}")
    return token


def _post(path: str, payload: dict) -> dict:
    global TOKEN
    url = f"{SERVER_URL}{path}"

    def _do_request() -> requests.Response:
        headers = {}
        if API_KEY:
            headers[API_KEY_HEADER] = API_KEY
        if TOKEN:  # 只有 token 不为空才加 Authorization
            headers["Authorization"] = f"Bearer {TOKEN}"
        return requests.post(url, json=payload, headers=headers, timeout=120)

    # 1) 没 token：先登录
    if TOKEN is None:
        TOKEN = _login()

    resp = _do_request()

    # 2) 401：只在 token 相关时自动重登一次；否则给出明确提示
    if resp.status_code == 401:
        detail = _read_detail(resp)

        if _is_token_related_401(detail):
            TOKEN = None
            TOKEN = _login()
            resp = _do_request()

            if resp.status_code >= 400:
                raise RuntimeError(_friendly_http_error(resp))
        else:
            raise RuntimeError(_friendly_http_error(resp))

    if resp.status_code >= 400:
        raise RuntimeError(_friendly_http_error(resp))

    return resp.json()


def main() -> None:
    print("===== Lecture Agent（学生端 Client）=====")
    print(f"Server: {SERVER_URL}")
    print(f"session_id: {SESSION_ID}")
    print("1) 输入问题 -> /student/qa")
    print("2) 输入：practice: 研究主题 -> /student/practice")
    print("输入 quit 退出\n")

    while True:
        user_input = input(">>> ").strip()
        if user_input.lower() == "quit":
            break
        if not user_input:
            continue

        try:
            if user_input.startswith("practice:"):
                topic = user_input.replace("practice:", "").strip()
                if not topic:
                    print("\n[Input Error] practice: 后面请跟主题\n")
                    continue

                data = _post("/student/practice", {
                    "topic": topic,
                    "session_id": SESSION_ID
                })
                print("\n【实践指导】")
                print(data.get("guide", ""))

            else:
                data = _post("/student/qa", {
                    "question": user_input,
                    "top_k": 3,
                    "session_id": SESSION_ID
                })
                print("\n【智能体回答】")
                print(data.get("answer", ""))

                sources = data.get("sources")
                if sources:
                    print("\n【参考来源】")
                    for i, s in enumerate(sources, 1):
                        src = s.get("source", "")
                        content = s.get("content")
                        if content:
                            print(f"{i}. {src} | {content}")
                        else:
                            print(f"{i}. {src}")

            print("\n" + "-" * 50 + "\n")

        except RuntimeError as e:
            # 业务/鉴权/服务端提示（更友好）
            print(f"\n[Error] {e}\n")

        except requests.RequestException as e:
            # 真正网络层错误：DNS/连接失败/SSL/超时
            print(f"\n[Network Error] {e}\n")


if __name__ == "__main__":
    main()

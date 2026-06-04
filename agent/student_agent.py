from agent.question_store import log_question
from agent.router import route
from agent.retriever import retrieve_multi
from agent.llm import call_llm
from agent.prompts import STUDENT_QA_PROMPT, PRACTICE_GUIDE_PROMPT


"""
    本代码为本地运行，是非多端的旧代码，但仍可以使用，可用于验证非多端通讯代码是否跑通，也可以作为用户个人体验工具
    """

def answer_question(question, top_k=3):
    """
    基于课程资料的教学问答（RAG）
    """
    # 1. 检索相关文档
    kbs = route(question, top_n=2)
    retrieved_docs = retrieve_multi(
        question,
        kbs=kbs,
        top_k_each=max(1, top_k // max(1, len(kbs))),
        top_k_total=top_k,
    )

    # 2. 拼接上下文
    context_text = ""
    for doc in retrieved_docs:
        context_text += f"【来源：{doc['source']}】\n{doc['content']}\n\n"

    # 3. 构造 Prompt
    prompt = STUDENT_QA_PROMPT.format(
        context=context_text.strip(),
        question=question
    )

    # 4. 调用大模型
    messages = [
        {"role": "user", "content": prompt}
    ]

    response = call_llm(messages)
    try:
        log_question(
            mode="qa",
            question=question,
            answer=response,
            sources=retrieved_docs,
            student_id=None,  # 未来接登录再填
            session_id=None
        )
    except Exception:
        pass
    return response


def generate_practice_guide(topic):
    """
    生成研究实践指导框架
    """
    prompt = PRACTICE_GUIDE_PROMPT.format(topic=topic)

    messages = [
        {"role": "user", "content": prompt}
    ]

    response = call_llm(messages)
    try:
        log_question(
            mode="practice",
            question=topic,  # 或者 "practice: {topic}"
            answer=response,
            sources=None
        )
    except Exception:
        pass
    return response


# =========================
# 命令行演示（可直接用）
# =========================

if __name__ == "__main__":
    print("===== 课程教学智能体（学生端）=====")
    print("1. 输入问题，进行课程问答")
    print("2. 输入：practice: 研究主题  → 生成实践指导")
    print("输入 quit 退出\n")

    while True:
        user_input = input(">>> ").strip()

        if user_input.lower() == "quit":
            break

        if user_input.startswith("practice:"):
            topic = user_input.replace("practice:", "").strip()
            result = generate_practice_guide(topic)
        else:
            result = answer_question(user_input)

        print("\n【智能体回答】")
        print(result)
        print("\n" + "-" * 50 + "\n")
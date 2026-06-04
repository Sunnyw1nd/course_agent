from agent.llm import call_llm
from agent.prompts import TEACHER_CLUSTER_PROMPT
from agent.question_store import fetch_questions_local


"""
    本代码为本地运行，是非多端的旧代码，但仍可以使用，可用于验证非多端通讯代码是否跑通，也可以作为用户个人体验工具
    """

def cluster_student_questions(questions):
    """
    对学生问题进行主题聚类分析
    """
    questions_text = "\n".join(
        f"- {q}" for q in questions
    )

    prompt = TEACHER_CLUSTER_PROMPT.format(
        questions=questions_text
    )

    messages = [
        {"role": "user", "content": prompt}
    ]

    response = call_llm(messages)
    return response


# =========================
# 命令行演示（教师端）
# =========================

if __name__ == "__main__":
    print("===== 课程教学智能体（教师端）=====")

    # 你可以用真实文件，也可以直接写死
    try:
        from agent.question_repository import fetch_questions
        questions = fetch_questions(limit=200)
        if not questions:
            raise RuntimeError("No questions in DB")
    except Exception:
        questions = fetch_questions_local()
        if not questions:
            print("您似乎还没有本地的问题文件")
            questions = [
                "NAS 认证流程在什么时候启动？",
                "认证失败后系统会如何处理？",
                "区块链隐蔽通信的基本思想是什么？",
                "一次一密相比传统加密方案有什么优势？"
            ]

    result = cluster_student_questions(questions)

    print("\n【问题聚类分析结果】")
    print(result)
import json
from agent.teacher_agent import cluster_student_questions


def main():
    print("===================================")
    print("   课程教学智能体 - 教师端 Demo")
    print("===================================")
    print("演示内容：")
    print("- 学生问题主题聚类分析")
    print("-----------------------------------")

    try:
        with open("data/questions.json", "r", encoding="utf-8") as f:
            questions = json.load(f)
    except FileNotFoundError:
        print("未找到 data/questions.jsonl，使用默认示例问题")
        questions = [
            "NAS 认证流程在什么时候启动？",
            "认证失败后系统会如何处理？",
            "区块链隐蔽通信的基本思想是什么？",
            "一次一密相比传统加密方案有什么优势？"
        ]

    print("\n【学生问题列表】")
    for q in questions:
        print("-", q)

    print("\n【开始进行问题聚类分析...】\n")
    result = cluster_student_questions(questions)

    print("【聚类分析结果】")
    print(result)
    print("\n" + "=" * 40 + "\n")


if __name__ == "__main__":
    main()
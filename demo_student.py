from agent.student_agent import answer_question, generate_practice_guide


def main():
    print("===================================")
    print("   课程教学智能体 - 学生端 Demo")
    print("===================================")
    print("功能说明：")
    print("1. 普通输入：进行课程问答")
    print("2. practice: <研究主题>  → 生成实践指导")
    print("3. 输入 quit 退出")
    print("-----------------------------------")

    while True:
        user_input = input(">>> ").strip()

        if user_input.lower() == "quit":
            print("退出学生端 Demo")
            break

        if user_input.startswith("practice:"):
            topic = user_input.replace("practice:", "").strip()
            print("\n【生成实践指导中...】\n")
            result = generate_practice_guide(topic)
        else:
            print("\n【查询课程资料中...】\n")
            result = answer_question(user_input)

        print("【智能体回答】")
        print(result)
        print("\n" + "=" * 40 + "\n")


if __name__ == "__main__":
    main()
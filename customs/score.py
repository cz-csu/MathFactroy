# def count_possible_scores(total_questions, correct_score, no_answer_score, wrong_score):
#     possible_scores = set()
    
#     # 我们需要遍历答对、不答、答错的题目数的所有可能组合
#     from itertools import product
    
#     for answers in product([correct_score, no_answer_score, wrong_score], repeat=total_questions):
#         total = sum(answers)
#         if total < 0:
#             total = 0
#         possible_scores.add(total)
    
#     return len(possible_scores)


def count_possible_scores(total_questions, correct_score, no_answer_score, wrong_score):
    possible_scores = set()

    for a in range(total_questions + 1):  # 答对的题数
        for b in range(total_questions - a + 1):  # 不答的题数
            c = total_questions - a - b  # 答错的题数
            total = correct_score * a + no_answer_score * b + wrong_score * c
            if total < 0:
                total = 0
            possible_scores.add(total)

    return len(possible_scores)


if __name__ == "__main__":
    # print(count_possible_scores(10, 4, 0, -1))
    # print(count_possible_scores(12, 4, 1, -2))
    print(count_possible_scores(15, 4, -1, -2))

    # 问题：
    # 某次数学竞赛共有10道选择题，每道题答对得4分，不答得0分，答错扣1分。当总分出现负值时，阅卷系统将自动把总分归为零分，则共有多少种不同的总分？

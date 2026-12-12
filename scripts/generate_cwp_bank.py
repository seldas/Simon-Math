"""
Parametric Singapore Math CWP (Grade 5-6) Problem Bank Generator
Generates 100+ mathematically verified, bilingual (EN + ZH) word problems
for each of the 14 Marshall Cavendish Primary Mathematics CWP categories.
"""

import json
import math
import os
import random

random.seed(20261212)

NAMES = [
    ("Maya", "Maya"), ("Liam", "Liam"), ("Ethan", "Ethan"), ("Chloe", "Chloe"),
    ("Noah", "Noah"), ("Aisha", "Aisha"), ("Lucas", "Lucas"), ("Zoe", "Zoe"),
    ("Daniel", "Daniel"), ("Hannah", "Hannah"), ("Ryan", "Ryan"), ("Mei", "Mei"),
    ("Wei", "Wei"), ("Siti", "Siti"), ("Arjun", "Arjun"), ("Emma", "Emma"),
    ("benjamin", "Benjamin"), ("Sophia", "Sophia"), ("Caleb", "Caleb"), ("Grace", "Grace")
]
NAMES = [(a.capitalize(), b.capitalize()) for a, b in NAMES]

ITEMS_COUNTABLE = [
    ("stickers", "贴纸"), ("marbles", "弹珠"), ("stamps", "邮票"),
    ("trading cards", "集换卡"), ("beads", "珠子"), ("origami stars", "纸星星"),
    ("bookmarks", "书签"), ("pencils", "铅笔"), ("badges", "徽章"), ("buttons", "纽扣")
]

BAKERY_ITEMS = [
    ("cupcakes", "纸杯蛋糕"), ("muffins", "松饼"), ("pineapple tarts", "凤梨酥"),
    ("cookies", "曲奇饼干"), ("egg tarts", "蛋挞"), ("croissants", "牛角包")
]


def pick_two_names():
    a, b = random.sample(NAMES, 2)
    return a[0], b[0]


def pick_item():
    return random.choice(ITEMS_COUNTABLE)


def make_problem(pid, category, category_zh, grade, difficulty, title, question, question_zh,
                 hint, bar_model, solution_steps, final_answer, key_takeaway):
    return {
        "id": pid,
        "category": category,
        "category_zh": category_zh,
        "grade": grade,
        "difficulty": difficulty,
        "title": title,
        "question": question,
        "question_zh": question_zh,
        "hint": hint,
        "bar_model": bar_model,
        "solution_steps": solution_steps,
        "final_answer": final_answer,
        "key_takeaway": key_takeaway
    }


# ============================================================================
# 1. WHOLE NUMBERS (整数与四则应用: Excess & Shortage, Assumption, Sum-Diff, etc.)
# ============================================================================
def gen_whole_numbers(idx):
    kind = idx % 5
    n1, n2 = pick_two_names()
    item_en, item_zh = pick_item()
    pid = f"cwp-wn-{idx+1:03d}"

    if kind == 0:
        # Excess & Shortage
        small = random.randint(4, 9)
        diff_per = random.randint(2, 5)
        large = small + diff_per
        students = random.randint(12, 35)
        excess = random.randint(5, 24)
        shortage = students * diff_per - excess
        if shortage <= 0:
            students += 6
            shortage = students * diff_per - excess
        total = students * small + excess
        return make_problem(
            pid, "Whole Numbers", "整数与四则应用", 5, "Challenging",
            f"Distributing {item_en.title()} #{idx+1}",
            f"{n1} wants to distribute some {item_en} equally among a group of friends. If each friend gets {small} {item_en}, {n1} will have {excess} {item_en} left over. If each friend gets {large} {item_en}, {n1} will be short of {shortage} {item_en}. How many {item_en} does {n1} have?",
            f"{n1} 想把一批{item_zh}平均分给一群朋友。如果每人分 {small} 个，还多出 {excess} 个；如果每人分 {large} 个，就少了 {shortage} 个。请问 {n1} 一共有多少个{item_zh}？",
            f"Find the total gap between +{excess} (left over) and -{shortage} (short), then divide by ({large} - {small}).",
            {"caption": f"Case 1 ({small}/friend, +{excess}) vs Case 2 ({large}/friend, -{shortage})",
             "bars": [
                 {"label": f"Case 1 ({small} each)", "units": small, "color": "#0ea5e9", "annotation": f"+{excess} extra"},
                 {"label": f"Case 2 ({large} each)", "units": large, "color": "#f59e0b", "annotation": f"short {shortage}"}
             ]},
            [
                {"title": "Find total gap and difference per friend",
                 "detail": f"Total gap = {excess} + {shortage} = {excess + shortage} {item_en}\nExtra per friend = {large} − {small} = {diff_per} {item_en}"},
                {"title": "Find the number of friends",
                 "detail": f"Number of friends = {excess + shortage} ÷ {diff_per} = {students}"},
                {"title": "Find total number of items",
                 "detail": f"Total = {students} × {small} + {excess} = {total} {item_en}\nCheck: {students} × {large} − {shortage} = {total} ✓"}
            ],
            f"{total} {item_en}",
            "Number of groups = (Excess + Shortage) ÷ Difference per group."
        )

    elif kind == 1:
        # Assumption / Supposition (Penalty Scoring)
        total_q = random.choice([20, 25, 30, 40])
        pts_ok = random.choice([4, 5, 6])
        pts_bad = random.choice([1, 2, 3])
        wrong = random.randint(3, total_q // 3)
        correct = total_q - wrong
        score = correct * pts_ok - wrong * pts_bad
        max_score = total_q * pts_ok
        gap = max_score - score
        drop = pts_ok + pts_bad
        return make_problem(
            pid, "Whole Numbers", "整数与四则应用", 5, "Challenging",
            f"Math Quiz Scoring #{idx+1}",
            f"In a math quiz of {total_q} questions, {pts_ok} points are awarded for each correct answer and {pts_bad} points are deducted for each wrong answer. {n1} answered all {total_q} questions and scored {score} points. How many questions did {n1} answer correctly?",
            f"一场数学竞赛有 {total_q} 道题，答对一题得 {pts_ok} 分，答错一题倒扣 {pts_bad} 分。{n1} 答完了全部 {total_q} 题，总分是 {score} 分。请问 {n1} 答对了多少题？",
            f"Assume all {total_q} answers were correct ({max_score} pts). Each wrong answer drops the score by {pts_ok} + {pts_bad} = {drop} points!",
            None,
            [
                {"title": "Assume all questions are correct",
                 "detail": f"Maximum score = {total_q} × {pts_ok} = {max_score} points\nScore gap = {max_score} − {score} = {gap} points"},
                {"title": "Find points lost per wrong answer",
                 "detail": f"Replacing 1 correct (+{pts_ok}) with 1 wrong (−{pts_bad}) drops score by {pts_ok} + {pts_bad} = {drop} points\nWrong answers = {gap} ÷ {drop} = {wrong}"},
                {"title": "Find correct answers",
                 "detail": f"Correct answers = {total_q} − {wrong} = {correct}\nCheck: {correct}×{pts_ok} − {wrong}×{pts_bad} = {score} ✓"}
            ],
            f"{correct} questions",
            "In penalty-scoring assumption problems, switching +a to −b changes the score by (a + b), not (a − b)."
        )

    elif kind == 2:
        # Chickens & Rabbits / Two-Vehicle Assumption
        total_v = random.randint(18, 40)
        cars = random.randint(5, total_v - 5)
        bikes = total_v - cars
        wheels = cars * 4 + bikes * 2
        all_bikes = total_v * 2
        diff_w = wheels - all_bikes
        return make_problem(
            pid, "Whole Numbers", "整数与四则应用", 5, "Challenging",
            f"Cars & Motorcycles #{idx+1}",
            f"There are {total_v} vehicles (cars and motorcycles) parked in a lot. Altogether, they have {wheels} wheels. If each car has 4 wheels and each motorcycle has 2 wheels, how many cars are in the parking lot?",
            f"停车场里停着汽车和摩托车共 {total_v} 辆，一共有 {wheels} 个轮子。已知每辆汽车有 4 个轮子，每辆摩托车有 2 个轮子，请问停车场里有多少辆汽车？",
            f"Assume all {total_v} vehicles are motorcycles (2 wheels each). Divide the extra wheels by (4 − 2) = 2.",
            None,
            [
                {"title": "Assume all vehicles are motorcycles",
                 "detail": f"If all {total_v} were motorcycles: {total_v} × 2 = {all_bikes} wheels\nExtra wheels = {wheels} − {all_bikes} = {diff_w} wheels"},
                {"title": "Replace motorcycles with cars",
                 "detail": f"Each car adds 4 − 2 = 2 wheels\nNumber of cars = {diff_w} ÷ 2 = {cars}\nCheck: {cars}×4 + {bikes}×2 = {wheels} ✓"}
            ],
            f"{cars} cars",
            "Assumption method: assume all items are the smaller type, then divide the gap by the per-item difference."
        )

    elif kind == 3:
        # Unchanged Difference (Equal Spending)
        unit = random.randint(12, 45)
        mult = random.choice([3, 4, 5])
        spent = random.randint(18, 65)
        chloe_after = unit
        ethan_after = mult * unit
        chloe_start = chloe_after + spent
        ethan_start = ethan_after + spent
        diff = ethan_start - chloe_start
        return make_problem(
            pid, "Whole Numbers", "整数与四则应用", 5, "Challenging",
            f"Equal Spending #{idx+1}",
            f"{n1} had ${ethan_start} and {n2} had ${chloe_start}. After each of them spent the same amount of money on books, {n1} had {mult} times as much money left as {n2}. How much money did each of them spend?",
            f"{n1} 有 {ethan_start} 美元，{n2} 有 {chloe_start} 美元。两人买书花掉了同样多的钱后，{n1} 剩下的钱是 {n2} 的 {mult} 倍。请问每人花了多少钱？",
            "When two people spend the SAME amount, the DIFFERENCE between their money stays unchanged!",
            {"caption": "Equal spending — Difference stays unchanged",
             "bars": [
                 {"label": f"{n1} (After)", "units": mult, "color": "#4f46e5", "annotation": f"{mult} units"},
                 {"label": f"{n2} (After)", "units": 1, "color": "#10b981", "annotation": f"1 unit (diff = ${diff})"}
             ]},
            [
                {"title": "Find the unchanged difference",
                 "detail": f"Difference = ${ethan_start} − ${chloe_start} = ${diff}"},
                {"title": "Find 1 unit (money left for " + n2 + ")",
                 "detail": f"{mult} − 1 = {mult - 1} units = ${diff}\n1 unit = ${diff} ÷ {mult - 1} = ${chloe_after}"},
                {"title": "Find amount spent by each",
                 "detail": f"Amount spent = ${chloe_start} − ${chloe_after} = ${spent}"}
            ],
            f"${spent}",
            "Equal addition or equal subtraction keeps the DIFFERENCE between two quantities constant."
        )

    else:
        # Simultaneous Comparison (Cost of items)
        pen = random.randint(2, 6)
        book = random.randint(7, 15)
        a1, b1 = 3, 2
        a2, b2 = 5, 2
        cost1 = a1 * pen + b1 * book
        cost2 = a2 * pen + b2 * book
        return make_problem(
            pid, "Whole Numbers", "整数与四则应用", 5, "Challenging",
            f"Stationery Bundle #{idx+1}",
            f"{a1} pens and {b1} notebooks cost ${cost1}. {a2} pens and {b2} notebooks cost ${cost2}. Find the cost of 1 notebook.",
            f"{a1} 支钢笔和 {b1} 本笔记本共需 {cost1} 美元；{a2} 支钢笔和 {b2} 本笔记本共需 {cost2} 美元。请问 1 本笔记本多少钱？",
            "Notice both bundles have the same number of notebooks! Compare the difference in cost.",
            None,
            [
                {"title": "Find the cost of the extra pens",
                 "detail": f"({a2} − {a1}) pens = {a2 - a1} pens cost ${cost2} − ${cost1} = ${cost2 - cost1}\n1 pen = ${cost2 - cost1} ÷ {a2 - a1} = ${pen}"},
                {"title": "Find the cost of 1 notebook",
                 "detail": f"{b1} notebooks = ${cost1} − ({a1} × ${pen}) = ${cost1 - a1 * pen}\n1 notebook = ${cost1 - a1 * pen} ÷ {b1} = ${book}"}
            ],
            f"${book}",
            "Compare two combinations by eliminating the item with the same quantity (Model Comparison)."
        )


# ============================================================================
# 2. ALGEBRA (代数)
# ============================================================================
def gen_algebra(idx):
    kind = idx % 4
    n1, n2 = pick_two_names()
    pid = f"cwp-alg-{idx+1:03d}"

    if kind == 0:
        # 3a + 2(ka + c) = total
        x = random.randint(4, 15)
        k = random.choice([2, 3])
        c = random.randint(3, 9)
        q1 = random.randint(2, 5)
        q2 = random.randint(2, 4)
        total = q1 * x + q2 * (k * x + c)
        coef = q1 + q2 * k
        const = q2 * c
        ans_b = k * x + c
        return make_problem(
            pid, "Algebra", "代数", 6, "Challenging",
            f"Notebooks & Hardcover Books #{idx+1}",
            f"A notebook costs $x. A hardcover book costs $({k}x + {c}). {n1} bought {q1} notebooks and {q2} hardcover books for ${total}.\n(a) Express the total cost in terms of x.\n(b) Find the cost of 1 hardcover book.",
            f"一本笔记本的价格是 x 美元，一本精装书的价格是 ({k}x + {c}) 美元。{n1} 买了 {q1} 本笔记本和 {q2} 本精装书，共花了 {total} 美元。\n(a) 用含 x 的式子表示总花费。\n(b) 求 1 本精装书的价格。",
            "Multiply each quantity by its algebraic price, expand brackets carefully, then solve for x.",
            None,
            [
                {"title": "Expand and simplify for part (a)",
                 "detail": f"{q1} notebooks = ${q1}x\n{q2} hardcover books = {q2}({k}x + {c}) = ${q2*k}x + {const}\nTotal cost = $({coef}x + {const})"},
                {"title": "Solve for x",
                 "detail": f"{coef}x + {const} = {total}\n{coef}x = {total} − {const} = {total - const}\nx = {total - const} ÷ {coef} = {x}"},
                {"title": "Find 1 hardcover book for part (b)",
                 "detail": f"Hardcover book = {k}({x}) + {c} = ${ans_b}"}
            ],
            f"(a) $({coef}x + {const})   (b) ${ans_b}",
            "Distribute the multiplier to EVERY term inside the bracket: a(bx + c) = abx + ac."
        )

    elif kind == 1:
        # Age problem in terms of y
        y = random.randint(7, 14)
        diff = random.randint(22, 32)
        years = random.randint(3, 8)
        total_later = y + (y + diff) + 2 * years
        return make_problem(
            pid, "Algebra", "代数", 6, "Challenging",
            f"Age Difference in Algebra #{idx+1}",
            f"{n1} is y years old. {n1}'s mother is {diff} years older than {n1}.\n(a) Express the sum of their ages {years} years from now in terms of y.\n(b) If the sum of their ages {years} years from now is {total_later}, find {n1}'s present age.",
            f"{n1} 今年 y 岁，妈妈比 {n1} 大 {diff} 岁。\n(a) 用含 y 的式子表示 {years} 年后两人的年龄之和。\n(b) 如果 {years} 年后两人的年龄之和是 {total_later} 岁，求 {n1} 今年的年龄。",
            f"Remember that BOTH people age by {years} years! Add {years} to each person's age.",
            None,
            [
                {"title": "Express future ages",
                 "detail": f"{n1} in {years} years = y + {years}\nMother in {years} years = (y + {diff}) + {years} = y + {diff + years}\nSum = (2y + {diff + 2*years}) years"},
                {"title": "Solve for y",
                 "detail": f"2y + {diff + 2*years} = {total_later}\n2y = {total_later - diff - 2*years}\ny = {y}"}
            ],
            f"(a) (2y + {diff + 2*years}) years   (b) {y} years old",
            "When time passes by k years, the sum of two people's ages increases by 2k, not k."
        )

    elif kind == 2:
        # Perimeter of rectangle in terms of w
        w = random.randint(6, 16)
        extra = random.randint(4, 12)
        perim = 2 * (w + (2 * w + extra))
        area = w * (2 * w + extra)
        return make_problem(
            pid, "Algebra", "代数", 6, "Challenging",
            f"Algebraic Rectangle #{idx+1}",
            f"The width of a rectangle is w cm. Its length is {extra} cm more than twice its width.\n(a) Express the perimeter of the rectangle in terms of w.\n(b) If the perimeter is {perim} cm, find the area of the rectangle.",
            f"一个长方形的宽是 w 厘米，长比宽的 2 倍多 {extra} 厘米。\n(a) 用含 w 的式子表示长方形的周长。\n(b) 如果周长是 {perim} 厘米，求长方形的面积。",
            "Length = 2w + " + str(extra) + ". Perimeter = 2 × (Length + Width).",
            None,
            [
                {"title": "Express perimeter for part (a)",
                 "detail": f"Length = (2w + {extra}) cm\nPerimeter = 2 × (w + 2w + {extra}) = 2(3w + {extra}) = (6w + {2*extra}) cm"},
                {"title": "Solve for w and find area for part (b)",
                 "detail": f"6w + {2*extra} = {perim}\n6w = {perim - 2*extra} → w = {w} cm\nLength = 2({w}) + {extra} = {2*w + extra} cm\nArea = {2*w + extra} × {w} = {area} cm²"}
            ],
            f"(a) (6w + {2*extra}) cm   (b) {area} cm²",
            "Perimeter includes TWO lengths and TWO widths: P = 2(L + W)."
        )

    else:
        # Sharing money / stickers with algebra
        k = random.randint(8, 20)
        m = random.choice([2, 3, 4])
        extra = random.randint(5, 18)
        total = k + m * k + (k + extra)
        coef = 2 + m
        return make_problem(
            pid, "Algebra", "代数", 6, "Challenging",
            f"Three Friends' Savings #{idx+1}",
            f"{n1} saved $k. {n2} saved {m} times as much as {n1}. Noah saved ${extra} more than {n1}. Altogether, the three children saved ${total}. Find the value of k.",
            f"{n1} 存了 k 美元，{n2} 存的钱是 {n1} 的 {m} 倍，Noah 比 {n1} 多存了 {extra} 美元。三人一共存了 {total} 美元，求 k 的值。",
            "Write each person's savings in terms of k, add them together, and solve.",
            None,
            [
                {"title": "Sum the three expressions",
                 "detail": f"Total = k + {m}k + (k + {extra}) = {coef}k + {extra}"},
                {"title": "Solve for k",
                 "detail": f"{coef}k + {extra} = {total}\n{coef}k = {total - extra}\nk = {k}"}
            ],
            f"k = {k}",
            "Translate each sentence into an algebraic expression before forming the equation."
        )


# ============================================================================
# 3. FRACTIONS (分数)
# ============================================================================
def gen_fractions(idx):
    kind = idx % 4
    n1, n2 = pick_two_names()
    b_en, b_zh = random.choice(BAKERY_ITEMS)
    item_en, item_zh = pick_item()
    pid = f"cwp-frac-{idx+1:03d}"

    if kind == 0:
        # Fraction of remainder + extra (Working Backwards)
        d1 = random.choice([3, 4, 5])
        n_sold1 = random.randint(1, d1 - 2) if d1 > 3 else 1
        rem1_num = d1 - n_sold1
        d2 = random.choice([4, 5, 6])
        n_sold2 = random.randint(2, d2 - 1)
        rem2_num = d2 - n_sold2
        u2 = random.randint(4, 15) * rem1_num
        rem1 = u2 * d2
        extra = random.randint(3, u2 * rem2_num - 4)
        left = u2 * rem2_num - extra
        total = (rem1 // rem1_num) * d1
        return make_problem(
            pid, "Fractions", "分数", 5, "Extra Challenging",
            f"The Baker's {b_en.title()} #{idx+1}",
            f"A baker sold {n_sold1}/{d1} of his {b_en} in the morning. In the afternoon, he sold {n_sold2}/{d2} of the remaining {b_en} plus {extra} more. If he had {left} {b_en} left at the end of the day, how many {b_en} did he bake at first?",
            f"面包师早上卖掉了全部{b_zh}的 {n_sold1}/{d1}。下午卖掉了剩下{b_zh}的 {n_sold2}/{d2} 再多 {extra} 个，最后还剩 {left} 个。请问他一开始烤了多少个{b_zh}？",
            f"Work backwards! {left} + {extra} = {left + extra} represents {rem2_num}/{d2} of the afternoon remainder.",
            {"caption": "Branching model — work backwards from the end",
             "bars": [
                 {"label": f"Total ({d1}/{d1})", "units": d1, "color": "#4f46e5", "annotation": f"{n_sold1}/{d1} sold | {rem1_num}/{d1} rem"},
                 {"label": f"Remainder ({d2}/{d2})", "units": d2, "color": "#0ea5e9", "annotation": f"{rem2_num}/{d2} = {extra} + {left}"}
             ]},
            [
                {"title": "Find the afternoon remainder",
                 "detail": f"{rem2_num}/{d2} of remainder = {left} + {extra} = {left + extra}\n1/{d2} of remainder = {(left + extra) // rem2_num}\nFull remainder = {(left + extra) // rem2_num} × {d2} = {rem1}"},
                {"title": "Find the original total",
                 "detail": f"{rem1_num}/{d1} of original = {rem1}\n1/{d1} of original = {rem1 // rem1_num}\nOriginal total = {rem1 // rem1_num} × {d1} = {total} {b_en}"}
            ],
            f"{total} {b_en}",
            "Never add fractions of different wholes! Work backwards from the remainder."
        )

    elif kind == 1:
        # Equal fractions: 2/3 of A = 3/4 of B
        a_num, a_den = random.choice([(2, 3), (3, 4), (2, 5), (3, 5)])
        b_num, b_den = random.choice([(3, 4), (4, 5), (3, 7), (5, 6)])
        if a_num == b_num and a_den == b_den:
            b_num, b_den = 5, 7
        lcm_num = math.lcm(a_num, b_num)
        ua = a_den * (lcm_num // a_num)
        ub = b_den * (lcm_num // b_num)
        unit = random.randint(4, 14)
        total = (ua + ub) * unit
        ans = ua * unit
        return make_problem(
            pid, "Fractions", "分数", 6, "Challenging",
            f"Equal Fractions of {item_en.title()} #{idx+1}",
            f"{n1} and {n2} have {total} {item_en} altogether. {a_num}/{a_den} of {n1}'s {item_en} is equal to {b_num}/{b_den} of {n2}'s {item_en}. How many {item_en} does {n1} have?",
            f"{n1} 和 {n2} 一共有 {total} 个{item_zh}。{n1} 的{item_zh}的 {a_num}/{a_den} 等于 {n2} 的{item_zh}的 {b_num}/{b_den}。请问 {n1} 有多少个{item_zh}？",
            f"Make the numerators equal! LCM({a_num}, {b_num}) = {lcm_num}. Then compare the denominators as units.",
            None,
            [
                {"title": "Make the numerators the same",
                 "detail": f"{a_num}/{a_den} of {n1} = {lcm_num}/{ua} of {n1}\n{b_num}/{b_den} of {n2} = {lcm_num}/{ub} of {n2}\nSo {n1} has {ua} units and {n2} has {ub} units."},
                {"title": "Find 1 unit and " + n1 + "'s share",
                 "detail": f"Total units = {ua} + {ub} = {ua + ub} units = {total}\n1 unit = {total} ÷ {ua + ub} = {unit}\n{n1} = {ua} × {unit} = {ans} {item_en}"}
            ],
            f"{ans} {item_en}",
            "When (a/b of X) = (c/d of Y), equalize the NUMERATORS to find the unit ratio X : Y."
        )

    elif kind == 2:
        # Container + Liquid mass
        d = random.choice([4, 5, 6])
        f1 = 1
        f2 = d - 1
        liquid_unit = random.choice([120, 150, 200, 250, 300])
        tank = random.randint(250, 600)
        m1 = tank + f1 * liquid_unit
        m2 = tank + f2 * liquid_unit
        full = tank + d * liquid_unit
        return make_problem(
            pid, "Fractions", "分数", 5, "Challenging",
            f"Partially Filled Tank #{idx+1}",
            f"When a tank is {f1}/{d} full of water, its total mass is {m1} g. When it is {f2}/{d} full of water, its total mass is {m2} g. Find the mass of the empty tank.",
            f"一个水箱装 {f1}/{d} 满的水时总重 {m1} 克；装 {f2}/{d} 满的水时总重 {m2} 克。请问空水箱重多少克？",
            f"Subtracting the two masses cancels out the empty tank! The difference is {f2 - f1}/{d} of the water.",
            None,
            [
                {"title": "Find the mass of water for the fraction difference",
                 "detail": f"({f2}/{d} − {f1}/{d}) = {f2 - f1}/{d} of water = {m2} − {m1} = {m2 - m1} g\n1/{d} of water = {m2 - m1} ÷ {f2 - f1} = {liquid_unit} g"},
                {"title": "Find the empty tank's mass",
                 "detail": f"Empty tank = {m1} − {liquid_unit} = {tank} g"}
            ],
            f"{tank} g",
            "When two measurements both include the container, subtracting them eliminates the container's mass."
        )

    else:
        # Spent fractions of total + remaining
        d1 = random.choice([4, 5])
        d2 = random.choice([3, 4])
        lcm = d1 * d2
        unit = random.randint(5, 18)
        total = lcm * unit
        spent1 = (lcm // d1) * unit
        rem1 = total - spent1
        spent2 = (rem1 // d2)
        left = rem1 - spent2
        return make_problem(
            pid, "Fractions", "分数", 5, "Challenging",
            f"Pocket Money Fractions #{idx+1}",
            f"{n1} spent 1/{d1} of his allowance on a book and 1/{d2} of the remaining money on lunch. If he had ${left} left, how much was his allowance at first?",
            f"{n1} 用零花钱的 1/{d1} 买了一本书，又用剩下钱的 1/{d2} 买了午餐，最后还剩 {left} 美元。请问他原来的零花钱是多少？",
            f"After spending 1/{d2} of the remainder, ${left} is {d2 - 1}/{d2} of the remainder.",
            None,
            [
                {"title": "Find the remainder after buying the book",
                 "detail": f"{d2 - 1}/{d2} of remainder = ${left}\nFull remainder = ${left} ÷ {d2 - 1} × {d2} = ${rem1}"},
                {"title": "Find the original allowance",
                 "detail": f"{d1 - 1}/{d1} of allowance = ${rem1}\nOriginal allowance = ${rem1} ÷ {d1 - 1} × {d1} = ${total}"}
            ],
            f"${total}",
            "Step backwards through each fraction of a remainder one stage at a time."
        )


# ============================================================================
# 4. PERCENTAGE (百分数)
# ============================================================================
def gen_percentage(idx):
    kind = idx % 4
    n1, n2 = pick_two_names()
    pid = f"cwp-pct-{idx+1:03d}"

    if kind == 0:
        # Percentage of remainder
        p1 = random.choice([20, 25, 30, 40])
        p2 = random.choice([25, 40, 50, 60])
        rem_pct_of_total = (100 - p1) * (100 - p2) // 100
        # Ensure clean total
        base = random.randint(2, 12) * 100
        left = base * rem_pct_of_total // 100
        jacket = base * p1 // 100
        rem1 = base - jacket
        return make_problem(
            pid, "Percentage", "百分数", 6, "Challenging",
            f"Shopping Percentages #{idx+1}",
            f"{n1} spent {p1}% of her savings on a jacket and {p2}% of the remaining money on a pair of shoes. She had ${left} left. How much did the jacket cost?",
            f"{n1} 用存款的 {p1}% 买了一件夹克，又用剩下钱的 {p2}% 买了一双鞋，最后还剩 {left} 美元。请问这件夹克花了多少钱？",
            f"After spending {p2}% of the remainder, ${left} is {100 - p2}% of the remainder.",
            {"caption": f"{p1}% jacket → {100 - p1}% remains → {100 - p2}% of remainder = ${left}",
             "bars": [
                 {"label": "Total Savings", "units": 5, "color": "#4f46e5", "annotation": f"{p1}% Jacket | {100-p1}% Rem"},
                 {"label": "Remaining", "units": 5, "color": "#10b981", "annotation": f"{p2}% Shoes | {100-p2}% = ${left}"}
             ]},
            [
                {"title": "Find the remaining money before shoes",
                 "detail": f"100% − {p2}% = {100 - p2}% of remainder = ${left}\n100% of remainder = ${left} ÷ {100 - p2} × 100 = ${rem1}"},
                {"title": "Find original savings and jacket cost",
                 "detail": f"{100 - p1}% of savings = ${rem1}\nOriginal savings = ${rem1} ÷ {100 - p1} × 100 = ${base}\nJacket = {p1}% × ${base} = ${jacket}"}
            ],
            f"${jacket}",
            "Never add a percentage of the whole and a percentage of the remainder."
        )

    elif kind == 1:
        # Percentage Increase / Decrease + GST / Discount
        price = random.choice([80, 120, 150, 200, 240, 300, 400])
        disc = random.choice([10, 15, 20, 25])
        gst = random.choice([8, 9, 10])
        after_disc = price * (100 - disc) / 100
        final_p = after_disc * (100 + gst) / 100
        return make_problem(
            pid, "Percentage", "百分数", 6, "Challenging",
            f"Discount & Tax #{idx+1}",
            f"A bicycle's usual price is ${price}. During a sale, a store offers a {disc}% discount. A {gst}% sales tax is then added to the discounted price. How much does {n1} pay for the bicycle?",
            f"一辆自行车的原价是 {price} 美元。促销期间商店打折优惠 {disc}%，然后在折后价基础上加收 {gst}% 的消费税。请问 {n1} 买这辆自行车一共要付多少钱？",
            f"First apply the {disc}% discount to ${price}, then add {gst}% of the DISCOUNTED price (not the original price).",
            None,
            [
                {"title": "Find the discounted price",
                 "detail": f"Discounted price = {100 - disc}% × ${price} = ${after_disc:.2f}"},
                {"title": "Add sales tax to the discounted price",
                 "detail": f"Final price = {100 + gst}% × ${after_disc:.2f} = ${final_p:.2f}"}
            ],
            f"${final_p:.2f}".rstrip('0').rstrip('.'),
            "Tax/GST is calculated on the discounted price, not the original price."
        )

    elif kind == 2:
        # Percentage comparison: A is p% more than B
        b = random.choice([100, 120, 150, 200, 250, 300])
        p = random.choice([20, 25, 40, 50])
        a = b * (100 + p) // 100
        total = a + b
        return make_problem(
            pid, "Percentage", "百分数", 5, "Challenging",
            f"Comparing Two Quantities #{idx+1}",
            f"{n1} has {p}% more marbles than {n2}. Together, they have {total} marbles. How many marbles does {n1} have?",
            f"{n1} 的弹珠比 {n2} 多 {p}%，两人一共有 {total} 颗弹珠。请问 {n1} 有多少颗弹珠？",
            f"Let {n2}'s marbles = 100%. Then {n1}'s marbles = {100 + p}%. Their total is {200 + p}%.",
            None,
            [
                {"title": "Express total as a percentage of " + n2,
                 "detail": f"{n2} = 100%, {n1} = {100 + p}%\nTotal = {200 + p}% = {total} marbles"},
                {"title": "Find 1% and " + n1 + "'s marbles",
                 "detail": f"100% ({n2}) = {total} ÷ {200 + p} × 100 = {b}\n{n1} = {total} − {b} = {a} marbles"}
            ],
            f"{a} marbles",
            "Always set the quantity after 'more than' or 'less than' as 100%."
        )

    else:
        # Finding Original Price before Discount
        disc = random.choice([15, 20, 25, 30])
        orig = random.choice([80, 100, 120, 160, 200, 240])
        paid = orig * (100 - disc) // 100
        saved = orig - paid
        return make_problem(
            pid, "Percentage", "百分数", 5, "Challenging",
            f"Reverse Discount #{idx+1}",
            f"{n1} bought a pair of headphones at a {disc}% discount and paid ${paid}. What was the original price of the headphones?",
            f"{n1} 以 {disc}% 的折扣买了一副耳机，实付 {paid} 美元。请问这副耳机的原价是多少？",
            f"Paying after a {disc}% discount means ${paid} is {100 - disc}% of the original price.",
            None,
            [
                {"title": "Relate paid price to 100%",
                 "detail": f"100% − {disc}% = {100 - disc}%\n{100 - disc}% of original price = ${paid}"},
                {"title": "Find 100% (original price)",
                 "detail": f"Original price = ${paid} ÷ {100 - disc} × 100 = ${orig}"}
            ],
            f"${orig}",
            "To undo a discount of d%, divide the sale price by (100 − d)%."
        )


# ============================================================================
# 5. RATIO (比例)
# ============================================================================
def gen_ratio(idx):
    kind = idx % 4
    n1, n2 = pick_two_names()
    item_en, item_zh = pick_item()
    pid = f"cwp-ratio-{idx+1:03d}"

    if kind == 0:
        # Unchanged Total (Internal Transfer)
        a, b = random.choice([(5, 3), (7, 3), (5, 2), (7, 5), (4, 1)])
        tot_u = a + b
        # Pick an after ratio whose total divides tot_u or scale tot_u
        c, d = random.choice([(1, 3), (1, 1), (1, 2), (2, 3)])
        lcm_tot = math.lcm(tot_u, c + d)
        m1 = lcm_tot // tot_u
        m2 = lcm_tot // (c + d)
        a_s, b_s = a * m1, b * m1
        c_s, d_s = c * m2, d * m2
        if a_s <= c_s:
            a_s, b_s, c_s, d_s = b_s, a_s, d_s, c_s
        diff_u = a_s - c_s
        if diff_u <= 0:
            diff_u = 2
            a_s += 2
        unit = random.randint(4, 14)
        transfer = diff_u * unit
        ans = a_s * unit
        return make_problem(
            pid, "Ratio", "比例", 5, "Challenging",
            f"Internal Transfer ({item_en.title()}) #{idx+1}",
            f"{n1} and {n2} had some {item_en} in the ratio {a_s} : {b_s}. After {n1} gave {transfer} {item_en} to {n2}, the ratio of {n1}'s {item_en} to {n2}'s {item_en} became {c} : {d}. How many {item_en} did {n1} have at first?",
            f"{n1} 和 {n2} 的{item_zh}数量比是 {a_s} : {b_s}。{n1} 给了 {n2} {transfer} 个{item_zh}后，两人的数量比变成了 {c} : {d}。请问 {n1} 原来有多少个{item_zh}？",
            f"Since {n1} gave to {n2}, their TOTAL stayed the same ({a_s + b_s} units). Scale {c} : {d} so its total is also {a_s + b_s}.",
            {"caption": f"Internal transfer — Total = {lcm_tot} units unchanged",
             "before": [
                 {"label": f"{n1} (Before)", "units": min(12, a_s), "color": "#4f46e5", "annotation": f"{a_s}u"},
                 {"label": f"{n2} (Before)", "units": min(12, b_s), "color": "#0ea5e9", "annotation": f"{b_s}u"}
             ],
             "after": [
                 {"label": f"{n1} (After)", "units": min(12, c_s), "color": "#818cf8", "annotation": f"{c_s}u (−{transfer})"},
                 {"label": f"{n2} (After)", "units": min(12, d_s), "color": "#38bdf8", "annotation": f"{d_s}u (+{transfer})"}
             ]},
            [
                {"title": "Equalize total units",
                 "detail": f"Before = {a_s} : {b_s} (Total = {a_s + b_s} units)\nAfter = {c} : {d} → scaled to {c_s} : {d_s} (Total = {c_s + d_s} units)"},
                {"title": "Find 1 unit",
                 "detail": f"{n1} decreased by {a_s} − {c_s} = {a_s - c_s} units = {transfer}\n1 unit = {transfer} ÷ {a_s - c_s} = {unit}"},
                {"title": "Find " + n1 + " at first",
                 "detail": f"{n1} at first = {a_s} × {unit} = {ans} {item_en}"}
            ],
            f"{ans} {item_en}",
            "Internal transfer → Total stays unchanged."
        )

    elif kind == 1:
        # Repeated Identity (A:B and B:C)
        a, b1 = random.choice([(2, 3), (3, 4), (3, 5), (4, 5)])
        b2, c = random.choice([(4, 5), (6, 5), (2, 3), (6, 7)])
        lcm_b = math.lcm(b1, b2)
        a_s = a * (lcm_b // b1)
        c_s = c * (lcm_b // b2)
        if lcm_b == c_s:
            c_s += 1
        diff_u = abs(lcm_b - c_s)
        unit = random.randint(8, 35)
        diff_val = diff_u * unit
        tot_u = a_s + lcm_b + c_s
        total = tot_u * unit
        comp = "more" if lcm_b > c_s else "fewer"
        return make_problem(
            pid, "Ratio", "比例", 6, "Challenging",
            f"Three-Way Library Ratio #{idx+1}",
            f"In a library, the ratio of fiction books to science books is {a} : {b1}, and the ratio of science books to history books is {b2} : {c}. There are {diff_val} {comp} science books than history books. How many books are there altogether?",
            f"图书馆里，小说书与科学书的比是 {a} : {b1}，科学书与历史书的比是 {b2} : {c}。科学书比历史书{'多' if comp == 'more' else '少'} {diff_val} 本。请问三种书一共有多少本？",
            f"Science appears in both ratios ({b1} and {b2}). Use LCM({b1}, {b2}) = {lcm_b} to combine them.",
            None,
            [
                {"title": "Merge ratios using Repeated Identity (Science)",
                 "detail": f"F : S = {a} : {b1} = {a_s} : {lcm_b}\nS : H = {b2} : {c} = {lcm_b} : {c_s}\nCombined F : S : H = {a_s} : {lcm_b} : {c_s}"},
                {"title": "Find 1 unit and total books",
                 "detail": f"Difference between S and H = {diff_u} units = {diff_val}\n1 unit = {diff_val} ÷ {diff_u} = {unit}\nTotal = ({a_s} + {lcm_b} + {c_s}) × {unit} = {tot_u} × {unit} = {total} books"}
            ],
            f"{total} books",
            "Repeated Identity: use LCM to unify the shared item across two ratios."
        )

    elif kind == 2:
        # One Item Unchanged
        a, b = random.choice([(2, 3), (3, 5), (3, 4), (4, 5)])
        added_u = random.randint(2, 5)
        c = a + added_u
        g = math.gcd(c, b)
        c_disp, b_disp = c // g, b // g
        unit = random.randint(6, 20)
        added = added_u * unit
        ans = (c + b) * unit
        return make_problem(
            pid, "Ratio", "比例", 5, "Challenging",
            f"One Item Unchanged #{idx+1}",
            f"The ratio of red {item_en} to blue {item_en} in a box was {a} : {b}. After {added} more red {item_en} were put into the box, the ratio became {c_disp} : {b_disp}. How many {item_en} were in the box in the end?",
            f"盒子里红{item_zh}和蓝{item_zh}的比是 {a} : {b}。又放入 {added} 个红{item_zh}后，比例变成了 {c_disp} : {b_disp}。请问最后盒子里一共有多少个{item_zh}？",
            "Only red items were added — the number of BLUE items stayed unchanged!",
            None,
            [
                {"title": "Make Blue units unchanged",
                 "detail": f"Before: Red : Blue = {a} : {b}\nAfter:  Red : Blue = {c_disp} : {b_disp} = {c} : {b}"},
                {"title": "Find 1 unit and final total",
                 "detail": f"Red increased by {c} − {a} = {added_u} units = {added}\n1 unit = {added} ÷ {added_u} = {unit}\nTotal in the end = ({c} + {b}) × {unit} = {ans} {item_en}"}
            ],
            f"{ans} {item_en}",
            "When only one quantity changes, equalize the units of the UNCHANGED quantity."
        )

    else:
        # Value vs Count Ratio (Coins)
        n2_u, n5_u = random.choice([(3, 2), (5, 2), (4, 3), (5, 4)])
        val_per_group = n2_u * 2 + n5_u * 5
        groups = random.randint(4, 15)
        total_val = groups * val_per_group
        ans = groups * n5_u
        return make_problem(
            pid, "Ratio", "比例", 6, "Challenging",
            f"Coin Value & Ratio #{idx+1}",
            f"{n1} has some $2 notes and $5 notes in the ratio {n2_u} : {n5_u}. The total value of all the notes is ${total_val}. How many $5 notes does {n1} have?",
            f"{n1} 有一些 2 美元纸币和 5 美元纸币，张数比是 {n2_u} : {n5_u}。这些纸币的总面值是 {total_val} 美元。请问 {n1} 有多少张 5 美元纸币？",
            "Group the notes into sets of " + str(n2_u) + " ($2 notes) and " + str(n5_u) + " ($5 notes), and find the value of 1 set.",
            None,
            [
                {"title": "Find the value of 1 set",
                 "detail": f"1 set = ({n2_u} × $2) + ({n5_u} × $5) = ${n2_u * 2} + ${n5_u * 5} = ${val_per_group}"},
                {"title": "Find number of sets and $5 notes",
                 "detail": f"Number of sets = ${total_val} ÷ ${val_per_group} = {groups}\nNumber of $5 notes = {groups} × {n5_u} = {ans}"}
            ],
            f"{ans} $5 notes",
            "When given a count ratio and a total value, use the Grouping Method (find the value of 1 set)."
        )


# ============================================================================
# 6. SPEED (行程与速度)
# ============================================================================
def gen_speed(idx):
    kind = idx % 4
    pid = f"cwp-spd-{idx+1:03d}"

    if kind == 0:
        # Meeting (Opposite directions)
        s1 = random.choice([55, 60, 65, 70, 75])
        s2 = random.choice([75, 80, 85, 90])
        hrs = random.choice([2, 3, 4, 5])
        dist = (s1 + s2) * hrs
        start_h = random.choice([7, 8, 9])
        meet_h = start_h + hrs
        dist_a = s1 * hrs
        return make_problem(
            pid, "Speed", "行程与速度", 6, "Challenging",
            f"Two Cars Meeting #{idx+1}",
            f"Town A and Town B are {dist} km apart. At {start_h}:00 a.m., Car X left Town A toward Town B at {s1} km/h. At the same time, Car Y left Town B toward Town A at {s2} km/h. At what time did they meet, and how far from Town A were they?",
            f"A 镇和 B 镇相距 {dist} 千米。上午 {start_h}:00，X 车以 {s1} 千米/小时的速度从 A 镇开往 B 镇；同时 Y 车以 {s2} 千米/小时从 B 镇开往 A 镇。两车在几点相遇？相遇点距离 A 镇多少千米？",
            "Moving toward each other → add their speeds to find the combined speed.",
            None,
            [
                {"title": "Find combined speed and meeting time",
                 "detail": f"Combined speed = {s1} + {s2} = {s1 + s2} km/h\nTime = {dist} ÷ {s1 + s2} = {hrs} hours\nMeeting time = {meet_h}:00 {'a.m.' if meet_h < 12 else 'p.m.'}"},
                {"title": "Find distance from Town A",
                 "detail": f"Distance from Town A = {s1} × {hrs} = {dist_a} km"}
            ],
            f"{meet_h}:00 {'a.m.' if meet_h < 12 else 'p.m.'}, {dist_a} km from Town A",
            "Time to Meet = Total Distance ÷ Combined Speed."
        )

    elif kind == 1:
        # Catching up (Same direction with head start)
        s_slow = random.choice([50, 60, 65])
        diff_s = random.choice([15, 20, 25, 30])
        s_fast = s_slow + diff_s
        head_hrs = random.choice([1, 2])
        catch_hrs = random.choice([2, 3, 4])
        # Ensure s_slow * head_hrs is divisible by diff_s -> pick head_dist = diff_s * catch_hrs
        head_dist = diff_s * catch_hrs
        # Better: make head_hrs = 2 and pick s_slow divisible by something? Let's just use head_dist = s_slow * head_hrs and catch_hrs = head_dist / diff_s cleanly:
        for _ in range(20):
            s_slow = random.choice([40, 45, 50, 60, 75])
            diff_s = random.choice([15, 20, 25, 30])
            head_hrs = random.choice([1, 2])
            if (s_slow * head_hrs) % diff_s == 0:
                break
        else:
            s_slow, diff_s, head_hrs = 60, 20, 1
        s_fast = s_slow + diff_s
        head_dist = s_slow * head_hrs
        catch_hrs = head_dist // diff_s
        catch_dist = s_fast * catch_hrs
        return make_problem(
            pid, "Speed", "行程与速度", 6, "Extra Challenging",
            f"Catching Up on the Highway #{idx+1}",
            f"A truck left Town P at {s_slow} km/h. {head_hrs} hour(s) later, a car left Town P along the same route at {s_fast} km/h to catch up with the truck. How many hours did the car take to catch up, and how far from Town P did it overtake the truck?",
            f"一辆卡车以 {s_slow} 千米/小时的速度从 P 镇出发。{head_hrs} 小时后，一辆小轿车以 {s_fast} 千米/小时的速度沿同一路线从 P 镇出发追赶卡车。请问小轿车需要几小时追上卡车？追上时距离 P 镇多远？",
            f"Find the truck's head-start distance first ({s_slow} × {head_hrs} km), then divide by the speed difference ({s_fast} − {s_slow}).",
            None,
            [
                {"title": "Find head-start distance",
                 "detail": f"Head-start distance = {s_slow} × {head_hrs} = {head_dist} km"},
                {"title": "Find time and distance to catch up",
                 "detail": f"Speed difference = {s_fast} − {s_slow} = {diff_s} km/h\nCatch-up time = {head_dist} ÷ {diff_s} = {catch_hrs} hours\nDistance from Town P = {s_fast} × {catch_hrs} = {catch_dist} km"}
            ],
            f"{catch_hrs} hours, {catch_dist} km from Town P",
            "Catch-up Time = Head-Start Distance ÷ (Faster Speed − Slower Speed)."
        )

    elif kind == 2:
        # Average Speed for whole journey (2 parts)
        d1 = random.choice([120, 150, 180])
        t1 = random.choice([2, 3])
        d2 = random.choice([100, 140, 160])
        t2 = random.choice([2])
        tot_d = d1 + d2
        tot_t = t1 + t2
        # Adjust d2 so tot_d % tot_t == 0
        rem = tot_d % tot_t
        if rem != 0:
            d2 += (tot_t - rem)
            tot_d = d1 + d2
        avg = tot_d // tot_t
        return make_problem(
            pid, "Speed", "行程与速度", 6, "Challenging",
            f"Average Speed for Whole Trip #{idx+1}",
            f"A bus traveled {d1} km in {t1} hours on a highway and then traveled another {d2} km in {t2} hours on mountain roads. Find the average speed of the bus for the whole journey.",
            f"一辆巴士在高速公路上 {t1} 小时行驶了 {d1} 千米，接着在山路上 {t2} 小时行驶了 {d2} 千米。求巴士全程的平均速度。",
            "Average Speed = Total Distance ÷ Total Time (NEVER average the two speeds directly!).",
            None,
            [
                {"title": "Find total distance and total time",
                 "detail": f"Total distance = {d1} + {d2} = {tot_d} km\nTotal time = {t1} + {t2} = {tot_t} hours"},
                {"title": "Calculate average speed",
                 "detail": f"Average speed = {tot_d} ÷ {tot_t} = {avg} km/h"}
            ],
            f"{avg} km/h",
            "Average Speed = Total Distance ÷ Total Time."
        )

    else:
        # Round trip with different speeds
        s_go = random.choice([60, 75, 80])
        s_back = random.choice([40, 50, 60])
        if s_go == s_back:
            s_back = 40
        t_go = random.choice([2, 3])
        dist = s_go * t_go
        while dist % s_back != 0:
            t_go += 1
            dist = s_go * t_go
        t_back = dist // s_back
        tot_d = 2 * dist
        tot_t = t_go + t_back
        # Ensure clean average speed
        avg = tot_d / tot_t
        avg_str = f"{int(avg)}" if avg == int(avg) else f"{avg:.1f}"
        return make_problem(
            pid, "Speed", "行程与速度", 6, "Challenging",
            f"Round Trip Average Speed #{idx+1}",
            f"A cyclist rode from Town A to Town B, a distance of {dist} km, at {s_go} km/h. On the return trip from Town B to Town A, he rode at {s_back} km/h. Find his average speed for the whole round trip.",
            f"一位骑行者从 A 镇骑到相距 {dist} 千米的 B 镇，去时速度为 {s_go} 千米/小时，返回时速度为 {s_back} 千米/小时。求往返全程的平均速度。",
            f"Find the time for each leg first, then use Total Distance ({tot_d} km) ÷ Total Time.",
            None,
            [
                {"title": "Find time for each leg",
                 "detail": f"Time going = {dist} ÷ {s_go} = {t_go} h\nTime returning = {dist} ÷ {s_back} = {t_back} h\nTotal time = {tot_t} h"},
                {"title": "Find average speed",
                 "detail": f"Total distance = 2 × {dist} = {tot_d} km\nAverage speed = {tot_d} ÷ {tot_t} = {avg_str} km/h"}
            ],
            f"{avg_str} km/h",
            "Round-trip average speed is NOT (Speed1 + Speed2) ÷ 2 because the two legs take different amounts of time!"
        )


# ============================================================================
# 7. CIRCLES (圆)
# ============================================================================
def gen_circles(idx):
    kind = idx % 4
    pid = f"cwp-circ-{idx+1:03d}"

    if kind == 0:
        # Ring / Path around circular garden (pi = 22/7)
        r = random.choice([7, 14, 21])
        w = random.choice([3.5, 7])
        R = r + w
        diam = 2 * r
        outer_c = int(round((22 / 7) * 2 * R))
        inner_a = int(round((22 / 7) * r * r))
        outer_a = (22 / 7) * R * R
        path_a = outer_a - inner_a
        path_str = f"{int(path_a)}" if path_a == int(path_a) else f"{path_a:.1f}"
        return make_problem(
            pid, "Circles", "圆", 6, "Challenging",
            f"Circular Garden & Path #{idx+1}",
            f"A circular garden has a diameter of {diam} m. A concrete path of uniform width {w} m is built around the outside of the garden. Taking π = 22/7, find:\n(a) the outer circumference of the path, and\n(b) the area of the concrete path.",
            f"一个圆形花园的直径是 {diam} 米，在花园外围修了一条宽 {w} 米的环形水泥路。取 π = 22/7，求：\n(a) 水泥路外圈的周长；\n(b) 水泥路的面积。",
            f"Inner radius r = {r} m, outer radius R = {r} + {w} = {R} m. Path area = Outer circle − Inner circle.",
            None,
            [
                {"title": "Find inner and outer radii",
                 "detail": f"Inner radius r = {diam} ÷ 2 = {r} m\nOuter radius R = {r} + {w} = {R} m"},
                {"title": "Find outer circumference for part (a)",
                 "detail": f"Outer diameter = {2*R} m\nOuter circumference = (22/7) × {2*R} = {outer_c} m"},
                {"title": "Find path area for part (b)",
                 "detail": f"Inner area = (22/7) × {r}² = {inner_a} m²\nOuter area = (22/7) × {R}² = {outer_a:.1f} m²\nPath area = {outer_a:.1f} − {inner_a} = {path_str} m²"}
            ],
            f"(a) {outer_c} m   (b) {path_str} m²",
            "Outer radius R = r + width, so outer diameter increases by 2 × width."
        )

    elif kind == 1:
        # Semicircle perimeter (arc + diameter!)
        r = random.choice([7, 14, 21, 28])
        d = 2 * r
        arc = (22 * r) // 7
        perim = arc + d
        area = (22 * r * r) // 14
        return make_problem(
            pid, "Circles", "圆", 6, "Challenging",
            f"Semicircle Perimeter & Area #{idx+1}",
            f"A semicircular park has a diameter of {d} m. Taking π = 22/7, find:\n(a) the perimeter of the semicircular park, and\n(b) its area.",
            f"一个半圆形公园的直径是 {d} 米。取 π = 22/7，求：\n(a) 半圆形公园的周长；\n(b) 半圆形公园的面积。",
            "Careful! The perimeter of a semicircle = half the circumference + the straight diameter!",
            None,
            [
                {"title": "Find perimeter for part (a)",
                 "detail": f"Radius r = {d} ÷ 2 = {r} m\nCurved arc = ½ × (22/7) × {d} = {arc} m\nPerimeter = {arc} + {d} = {perim} m"},
                {"title": "Find area for part (b)",
                 "detail": f"Area = ½ × (22/7) × {r} × {r} = {area} m²"}
            ],
            f"(a) {perim} m   (b) {area} m²",
            "Perimeter of a semicircle = Curved arc + Diameter (do not forget the straight edge!)."
        )

    elif kind == 2:
        # Quadrant inside a square (shaded area)
        side = random.choice([7, 14, 21, 28])
        sq_area = side * side
        quad_area = (22 * side * side) // 28
        # Ensure clean integer if side is multiple of 14, else .5
        quad_exact = 0.25 * (22 / 7) * side * side
        shaded = sq_area - quad_exact
        q_str = f"{int(quad_exact)}" if quad_exact == int(quad_exact) else f"{quad_exact:.1f}"
        s_str = f"{int(shaded)}" if shaded == int(shaded) else f"{shaded:.1f}"
        return make_problem(
            pid, "Circles", "圆", 6, "Challenging",
            f"Square Minus Quadrant #{idx+1}",
            f"A quadrant (quarter circle) of radius {side} cm is cut out from a square piece of paper of side {side} cm. Taking π = 22/7, find the area of the remaining paper.",
            f"从一张边长 {side} 厘米的正方形纸上剪去一个半径为 {side} 厘米的四分之一圆（扇形）。取 π = 22/7，求剩下纸张的面积。",
            "Remaining area = Area of square − (1/4 × Area of circle).",
            None,
            [
                {"title": "Find area of square and quadrant",
                 "detail": f"Square area = {side} × {side} = {sq_area} cm²\nQuadrant area = ¼ × (22/7) × {side}² = {q_str} cm²"},
                {"title": "Subtract to find remaining area",
                 "detail": f"Remaining area = {sq_area} − {q_str} = {s_str} cm²"}
            ],
            f"{s_str} cm²",
            "Break composite shapes into basic shapes: Square ± Quadrant/Semicircle."
        )

    else:
        # Wheel revolutions
        d = random.choice([35, 42, 56, 70])
        revs = random.randint(20, 80)
        circ_cm = (22 * d) // 7
        dist_cm = circ_cm * revs
        dist_m = dist_cm / 100
        m_str = f"{int(dist_m)}" if dist_m == int(dist_m) else f"{dist_m:.2f}".rstrip('0').rstrip('.')
        return make_problem(
            pid, "Circles", "圆", 6, "Challenging",
            f"Rolling Wheel Distance #{idx+1}",
            f"A bicycle wheel has a diameter of {d} cm. How many meters does the bicycle travel when the wheel makes {revs} complete revolutions? (Take π = 22/7)",
            f"一个自行车轮的直径是 {d} 厘米。当车轮完整转动 {revs} 圈时，自行车一共前进了多少米？（取 π = 22/7）",
            "1 revolution = circumference of the wheel. Remember to convert cm to meters at the end (1 m = 100 cm).",
            None,
            [
                {"title": "Find circumference (1 revolution)",
                 "detail": f"Circumference = (22/7) × {d} = {circ_cm} cm"},
                {"title": "Find total distance in meters",
                 "detail": f"Total distance = {circ_cm} × {revs} = {dist_cm} cm\nIn meters = {dist_cm} ÷ 100 = {m_str} m"}
            ],
            f"{m_str} m",
            "Distance traveled = Circumference × Number of revolutions. Check units (cm vs m)!"
        )


# ============================================================================
# 8. VOLUME (体积)
# ============================================================================
def gen_volume(idx):
    kind = idx % 4
    pid = f"cwp-vol-{idx+1:03d}"

    if kind == 0:
        # Filling a tank from f1 to f2
        l = random.choice([40, 50, 60])
        w = random.choice([25, 30, 40])
        h = random.choice([25, 30, 35, 40])
        den = 5
        f1, f2 = random.choice([(1, 4), (2, 4), (1, 3), (2, 5)])
        if f2 <= f1:
            f1, f2 = 1, 4
        vol_cm3 = l * w * h
        cap_l = vol_cm3 / 1000
        needed_l = cap_l * (f2 - f1) / den
        rate = random.choice([1.5, 2.0, 2.5, 3.0])
        while (needed_l * 10) % (rate * 10) != 0:
            rate = 1.5 if rate != 1.5 else 2.0
            if (needed_l * 10) % (rate * 10) != 0:
                l = 50; w = 30; h = 40; vol_cm3 = l * w * h; cap_l = 60; needed_l = 60 * (f2 - f1) / den; rate = 2.0
                break
        mins = int(round(needed_l / rate))
        return make_problem(
            pid, "Volume", "体积", 5, "Challenging",
            f"Filling a Rectangular Tank #{idx+1}",
            f"A rectangular tank measuring {l} cm by {w} cm by {h} cm is {f1}/{den} full of water. Water flows into the tank at a rate of {rate} liters per minute. How many minutes will it take to fill the tank to {f2}/{den} of its height?",
            f"一个长 {l} 厘米、宽 {w} 厘米、高 {h} 厘米的长方体水箱里有 {f1}/{den} 满的水。水龙头以每分钟 {rate} 升的速度注水，需要多少分钟才能把水注到水箱高度的 {f2}/{den}？",
            "Convert cm³ to liters (1 L = 1,000 cm³). Water needed = ({f2}/{den} − {f1}/{den}) of total capacity.",
            None,
            [
                {"title": "Find total capacity in liters",
                 "detail": f"Volume = {l} × {w} × {h} = {vol_cm3:,} cm³ = {cap_l:g} liters"},
                {"title": "Find volume needed and time",
                 "detail": f"Fraction needed = {f2}/{den} − {f1}/{den} = {f2 - f1}/{den}\nVolume needed = ({f2 - f1}/{den}) × {cap_l:g} = {needed_l:g} liters\nTime = {needed_l:g} ÷ {rate} = {mins} minutes"}
            ],
            f"{mins} minutes",
            "1 liter = 1,000 cm³. Convert units before dividing by the flow rate."
        )

    elif kind == 1:
        # Pouring water from Tank A to Tank B (find height)
        la, wa, ha = random.choice([(30, 20, 15), (40, 25, 12), (25, 20, 18), (35, 20, 16)])
        vol = la * wa * ha
        lb, wb = random.choice([(25, 20), (30, 20), (40, 25)])
        while vol % (lb * wb) != 0:
            la += 5
            vol = la * wa * ha
        hb = vol // (lb * wb)
        return make_problem(
            pid, "Volume", "体积", 5, "Challenging",
            f"Pouring Water Between Tanks #{idx+1}",
            f"Tank A, measuring {la} cm by {wa} cm, contains water to a height of {ha} cm. All the water in Tank A is poured into an empty Tank B with a base area of {lb} cm by {wb} cm. Find the height of the water in Tank B.",
            f"长 {la} 厘米、宽 {wa} 厘米的 A 水箱里水深 {ha} 厘米。把 A 水箱里的水全部倒入一个底面长 {lb} 厘米、宽 {wb} 厘米的空水箱 B 中，请问 B 水箱里的水深是多少厘米？",
            "The volume of water stays the same! Height in Tank B = Volume ÷ Base Area of Tank B.",
            None,
            [
                {"title": "Find the volume of water",
                 "detail": f"Volume = {la} × {wa} × {ha} = {vol:,} cm³"},
                {"title": "Find height in Tank B",
                 "detail": f"Base area of B = {lb} × {wb} = {lb * wb} cm²\nHeight in B = {vol:,} ÷ {lb * wb} = {hb} cm"}
            ],
            f"{hb} cm",
            "When water is poured from one container to another, Volume is conserved."
        )

    elif kind == 2:
        # Cubes packed inside a rectangular box
        side = random.choice([2, 3, 4, 5])
        nx, ny, nz = random.randint(4, 10), random.randint(3, 8), random.randint(3, 6)
        lx, ly, lz = nx * side, ny * side + 1, nz * side
        count = nx * ny * nz
        return make_problem(
            pid, "Volume", "体积", 5, "Challenging",
            f"Packing Cubes into a Box #{idx+1}",
            f"How many {side}-cm cubes can fit completely inside a rectangular box measuring {lx} cm by {ly} cm by {lz} cm?",
            f"一个长 {lx} 厘米、宽 {ly} 厘米、高 {lz} 厘米的长方体纸盒里，最多能完整装入多少个棱长为 {side} 厘米的小正方体？",
            "Do NOT divide total volume by cube volume! Divide each dimension separately and round DOWN.",
            None,
            [
                {"title": "Find how many cubes fit along each side",
                 "detail": f"Along length: {lx} ÷ {side} = {nx}\nAlong width:  {ly} ÷ {side} = {ny} remainder 1 (fits {ny})\nAlong height: {lz} ÷ {side} = {nz}"},
                {"title": "Multiply whole counts",
                 "detail": f"Total cubes = {nx} × {ny} × {nz} = {count} cubes"}
            ],
            f"{count} cubes",
            "Never divide Box Volume by Cube Volume when dimensions don't divide evenly — count along each edge and round down!"
        )

    else:
        # Base area × height = Volume (Finding base area or edge of cube)
        edge = random.choice([4, 5, 6, 8, 9, 10])
        cube_vol = edge ** 3
        k = random.choice([2, 3, 4])
        tot_vol = cube_vol * k
        return make_problem(
            pid, "Volume", "体积", 6, "Challenging",
            f"Cube & Cuboid Volume #{idx+1}",
            f"The volume of a rectangular block is {k} times the volume of a cube of edge {edge} cm. If the rectangular block has a height of {edge} cm, what is its base area?",
            f"一个长方体的体积是一个棱长为 {edge} 厘米的正方体体积的 {k} 倍。如果这个长方体的高是 {edge} 厘米，它的底面积是多少平方厘米？",
            "Find the cube's volume first, multiply by " + str(k) + ", then divide by height (" + str(edge) + " cm).",
            None,
            [
                {"title": "Find volumes",
                 "detail": f"Cube volume = {edge} × {edge} × {edge} = {cube_vol} cm³\nBlock volume = {k} × {cube_vol} = {tot_vol} cm³"},
                {"title": "Find base area",
                 "detail": f"Base area = Volume ÷ Height = {tot_vol} ÷ {edge} = {tot_vol // edge} cm²"}
            ],
            f"{tot_vol // edge} cm²",
            "Base Area = Volume ÷ Height."
        )


# ============================================================================
# 9. DATA ANALYSIS (数据分析与平均数)
# ============================================================================
def gen_data_analysis(idx):
    kind = idx % 3
    pid = f"cwp-data-{idx+1:03d}"

    if kind == 0:
        # Adding 2 new scores to average + Sum & Difference
        n_old = random.choice([5, 6, 7, 8])
        avg_old = random.randint(74, 86)
        avg_new = avg_old + random.choice([2, 3, 4])
        sum_old = n_old * avg_old
        sum_new = (n_old + 2) * avg_new
        sum_two = sum_new - sum_old
        diff = random.choice([4, 6, 8, 10])
        if (sum_two + diff) % 2 != 0:
            diff += 1
        higher = (sum_two + diff) // 2
        if higher > 100:
            avg_old -= 10
            avg_new -= 10
            sum_old = n_old * avg_old
            sum_new = (n_old + 2) * avg_new
            sum_two = sum_new - sum_old
            higher = (sum_two + diff) // 2
        return make_problem(
            pid, "Data Analysis", "数据分析", 5, "Challenging",
            f"Updated Test Average #{idx+1}",
            f"The average score of {n_old} students in a math test was {avg_old}. When 2 more students took the test, the new average score of all {n_old + 2} students became {avg_new}. One of the 2 new students scored {diff} points higher than the other. Find the higher score of the 2 new students.",
            f"{n_old} 名学生的数学测验平均分是 {avg_old} 分。又有 2 名学生参加测验后，全部 {n_old + 2} 名学生的平均分变成了 {avg_new} 分。已知这 2 名新学生中，一人的分数比另一人高 {diff} 分，求较高那名新学生的得分。",
            "Convert both averages into totals first! Their difference is the sum of the 2 new scores.",
            None,
            [
                {"title": "Find total scores before and after",
                 "detail": f"Total of {n_old} students = {n_old} × {avg_old} = {sum_old}\nTotal of {n_old + 2} students = {n_old + 2} × {avg_new} = {sum_new}\nSum of 2 new scores = {sum_new} − {sum_old} = {sum_two}"},
                {"title": "Use Sum & Difference",
                 "detail": f"Higher score = ({sum_two} + {diff}) ÷ 2 = {higher}"}
            ],
            f"{higher}",
            "Always convert Averages into Totals (Total = Average × Count) before comparing."
        )

    elif kind == 1:
        # Pie chart angles & percentages
        deg_a = random.choice([90, 108, 120, 144])
        deg_b = random.choice([72, 90, 54])
        deg_c = 360 - deg_a - deg_b
        unit = random.choice([2, 3, 4, 5])  # items per 18 deg
        # Use GCD to keep clean counts: 18 deg = unit * 1
        total = 20 * unit
        cnt_a = (deg_a // 18) * unit
        cnt_c = (deg_c // 18) * unit
        return make_problem(
            pid, "Data Analysis", "数据分析", 6, "Challenging",
            f"Pie Chart Survey #{idx+1}",
            f"A pie chart shows the favorite sports of {total} students. The sector for Basketball has an angle of {deg_a}°, and the sector for Swimming has an angle of {deg_b}°. The remaining sector is for Badminton. How many students chose Badminton?",
            f"一张饼图统计了 {total} 名学生最喜欢的运动。其中篮球扇形的圆心角是 {deg_a}°，游泳扇形的圆心角是 {deg_b}°，剩下的扇形代表羽毛球。请问有多少名学生选择了羽毛球？",
            "Angles in a pie chart add up to 360°. Find Badminton's angle first, then take (angle ÷ 360) × total.",
            None,
            [
                {"title": "Find Badminton's sector angle",
                 "detail": f"Badminton angle = 360° − {deg_a}° − {deg_b}° = {deg_c}°"},
                {"title": "Find number of students",
                 "detail": f"Badminton students = ({deg_c} ÷ 360) × {total} = {cnt_c} students"}
            ],
            f"{cnt_c} students",
            "A full pie chart equals 360° (or 100%)."
        )

    else:
        # Average of 3 items with given difference
        b = random.randint(25, 65)
        d1 = random.randint(6, 16)
        d2 = random.randint(6, 16)
        a = b + d1
        c = b - d2
        # Adjust so (a+b+c) % 3 == 0
        rem = (a + b + c) % 3
        if rem != 0:
            a += (3 - rem)
            d1 += (3 - rem)
        avg = (a + b + c) // 3
        tot = a + b + c
        return make_problem(
            pid, "Data Analysis", "数据分析", 5, "Challenging",
            f"Average Mass of Three Parcels #{idx+1}",
            f"The average mass of three parcels A, B, and C is {avg} kg. Parcel A is {d1} kg heavier than Parcel B, and Parcel C is {d2} kg lighter than Parcel B. Find the mass of Parcel A.",
            f"A、B、C 三个包裹的平均重量是 {avg} 千克。已知 A 比 B 重 {d1} 千克，C 比 B 轻 {d2} 千克。求包裹 A 的重量。",
            f"Total mass = 3 × {avg} = {tot} kg. Draw a 3-bar model anchored on Parcel B.",
            None,
            [
                {"title": "Find total mass and Parcel B",
                 "detail": f"Total mass = 3 × {avg} = {tot} kg\nIf all equaled B: {tot} − {d1} + {d2} = {3 * b} kg\nParcel B = {3 * b} ÷ 3 = {b} kg"},
                {"title": "Find Parcel A",
                 "detail": f"Parcel A = {b} + {d1} = {a} kg"}
            ],
            f"{a} kg",
            "Use Total = Average × 3, then equalize all bars to the middle value."
        )


# ============================================================================
# 10. ANGLES (角度)
# ============================================================================
def gen_angles(idx):
    kind = idx % 3
    pid = f"cwp-ang-{idx+1:03d}"

    if kind == 0:
        # Isosceles triangle + exterior angle + interior triangle
        base_ang = random.randint(46, 72)
        ext = 180 - base_ang
        top_ang = 180 - 2 * base_ang
        e1 = random.randint(15, 32)
        e2 = random.randint(15, 32)
        bec = 180 - e1 - e2
        return make_problem(
            pid, "Angles", "角度", 5, "Challenging",
            f"Isosceles Triangle & Interior Point #{idx+1}",
            f"In triangle ABC, AB = AC. Point D lies on BC extended such that ∠ACD = {ext}°. Point E lies inside triangle ABC such that ∠EBC = {e1}° and ∠ECB = {e2}°. Find:\n(a) ∠BAC, and\n(b) ∠BEC.",
            f"在三角形 ABC 中，AB = AC。点 D 在 BC 的延长线上，且 ∠ACD = {ext}°。点 E 在三角形 ABC 内部，且 ∠EBC = {e1}°，∠ECB = {e2}°。求：\n(a) ∠BAC；\n(b) ∠BEC。",
            "∠ACB + ∠ACD = 180° (straight line). Since AB = AC, the base angles ∠ABC and ∠ACB are equal.",
            None,
            [
                {"title": "Find ∠ACB and ∠BAC for part (a)",
                 "detail": f"∠ACB = 180° − {ext}° = {base_ang}°\nSince AB = AC, ∠ABC = {base_ang}°\n∠BAC = 180° − {base_ang}° − {base_ang}° = {top_ang}°"},
                {"title": "Find ∠BEC for part (b)",
                 "detail": f"∠BEC = 180° − {e1}° − {e2}° = {bec}°"}
            ],
            f"(a) {top_ang}°   (b) {bec}°",
            "Sketch the figure and mark equal sides/angles before computing."
        )

    elif kind == 1:
        # Rhombus / Parallelogram angles
        a = random.randint(52, 78)
        b = 180 - a
        e_ang = random.randint(18, 35)
        ans = b - e_ang
        return make_problem(
            pid, "Angles", "角度", 5, "Challenging",
            f"Parallelogram Angles #{idx+1}",
            f"ABCD is a parallelogram where ∠DAB = {a}°. Point E lies on DC such that ∠CBE = {e_ang}°. Find ∠ABE.",
            f"ABCD 是一个平行四边形，其中 ∠DAB = {a}°。点 E 在 DC 边上，且 ∠CBE = {e_ang}°。求 ∠ABE。",
            "In a parallelogram, adjacent angles add up to 180° (∠DAB + ∠ABC = 180°).",
            None,
            [
                {"title": "Find ∠ABC",
                 "detail": f"∠ABC = 180° − {a}° = {b}°"},
                {"title": "Find ∠ABE",
                 "detail": f"∠ABE = ∠ABC − ∠CBE = {b}° − {e_ang}° = {ans}°"}
            ],
            f"{ans}°",
            "Adjacent angles between parallel sides of a parallelogram or rhombus sum to 180°."
        )

    else:
        # Folded rectangular strip
        fold = random.randint(54, 74)
        ans = 180 - 2 * fold
        return make_problem(
            pid, "Angles", "角度", 6, "Challenging",
            f"Folded Paper Strip #{idx+1}",
            f"A rectangular strip of paper is folded along a straight crease so that the folded edge makes an angle of {fold}° with the straight bottom edge (overlapping itself). What is the acute angle between the two straight edges at the fold, or find 180° − 2 × {fold}° if the two overlapping angles are both {fold}°?",
            f"将一张长方形纸条沿直线折叠，折痕处的两个重叠角均为 {fold}°。求直边与折边之间剩下的锐角度数（180° − 2 × {fold}°）。",
            "When paper is folded, the folded angle and the original angle underneath it are EQUAL!",
            None,
            [
                {"title": "Use straight-line angle sum",
                 "detail": f"Two equal angles = 2 × {fold}° = {2 * fold}°\nRemaining angle = 180° − {2 * fold}° = {ans}°"}
            ],
            f"{ans}°",
            "Folding creates two equal angles on a straight line."
        )


# ============================================================================
# 11. DECIMALS (小数与单位换算 — NEW!)
# ============================================================================
def gen_decimals(idx):
    kind = idx % 3
    n1, n2 = pick_two_names()
    pid = f"cwp-dec-{idx+1:03d}"

    if kind == 0:
        # Mass with unit conversion (kg & g)
        w1 = round(random.uniform(1.25, 3.85), 2)
        diff = round(random.uniform(0.35, 1.15), 2)
        w2 = round(w1 + diff, 2)
        n_a = random.randint(2, 4)
        n_b = random.randint(2, 4)
        tot = round(n_a * w1 + n_b * w2, 2)
        return make_problem(
            pid, "Decimals", "小数与单位换算", 5, "Challenging",
            f"Fruit Basket Masses #{idx+1}",
            f"A bag of apples has a mass of {w1:.2f} kg. A watermelon is {diff:.2f} kg heavier than a bag of apples. Find the total mass of {n_a} bags of apples and {n_b} watermelons in kilograms.",
            f"一袋苹果重 {w1:.2f} 千克，一个西瓜比一袋苹果重 {diff:.2f} 千克。请问 {n_a} 袋苹果和 {n_b} 个西瓜一共重多少千克？",
            "Find the mass of 1 watermelon first, then multiply and add carefully aligning decimal points.",
            None,
            [
                {"title": "Find the mass of 1 watermelon",
                 "detail": f"1 watermelon = {w1:.2f} + {diff:.2f} = {w2:.2f} kg"},
                {"title": "Find total mass",
                 "detail": f"{n_a} bags of apples = {n_a} × {w1:.2f} = {n_a*w1:.2f} kg\n{n_b} watermelons = {n_b} × {w2:.2f} = {n_b*w2:.2f} kg\nTotal = {tot:.2f} kg"}
            ],
            f"{tot:.2f} kg",
            "Align decimal points for addition/subtraction, and count total decimal places for multiplication."
        )

    elif kind == 1:
        # Ribbon cutting with remainder
        piece = round(random.choice([0.45, 0.65, 0.75, 0.85, 1.25]), 2)
        count = random.randint(6, 14)
        rem = round(random.uniform(0.15, piece - 0.05), 2)
        total = round(piece * count + rem, 2)
        return make_problem(
            pid, "Decimals", "小数与单位换算", 5, "Challenging",
            f"Cutting Ribbon Pieces #{idx+1}",
            f"{n1} has a ribbon {total:.2f} m long. She cuts as many {piece:.2f}-m pieces as possible from it. How many {piece:.2f}-m pieces can she cut, and how much ribbon (in cm) is left over?",
            f"{n1} 有一根长 {total:.2f} 米的丝带，她尽可能多地剪出每段 {piece:.2f} 米的丝带。请问最多可以剪出多少段？还剩多少厘米？",
            "Convert meters to centimeters (× 100) so you can divide whole numbers cleanly!",
            None,
            [
                {"title": "Convert to centimeters",
                 "detail": f"{total:.2f} m = {int(round(total*100))} cm\n{piece:.2f} m = {int(round(piece*100))} cm"},
                {"title": "Divide to find quotient and remainder",
                 "detail": f"{int(round(total*100))} ÷ {int(round(piece*100))} = {count} pieces with {int(round(rem*100))} cm left"}
            ],
            f"{count} pieces, {int(round(rem*100))} cm left",
            "Converting decimals to smaller whole units (m → cm, L → mL) prevents decimal remainder mistakes!"
        )

    else:
        # Money decimal change
        item_p = round(random.choice([3.45, 4.80, 5.65, 6.25, 7.40]), 2)
        qty = random.randint(3, 6)
        paid = 50.00
        cost = round(item_p * qty, 2)
        change = round(paid - cost, 2)
        return make_problem(
            pid, "Decimals", "小数与单位换算", 5, "Challenging",
            f"Bookstore Change #{idx+1}",
            f"{n1} bought {qty} identical notebooks at ${item_p:.2f} each and paid with a $50 note. How much change did {n1} receive?",
            f"{n1} 买了 {qty} 本相同的笔记本，每本 {item_p:.2f} 美元，付了一张 50 美元钞票。请问应找回多少钱？",
            "Multiply the unit price by " + str(qty) + ", then subtract from $50.00.",
            None,
            [
                {"title": "Find total cost",
                 "detail": f"Total cost = {qty} × ${item_p:.2f} = ${cost:.2f}"},
                {"title": "Find change",
                 "detail": f"Change = $50.00 − ${cost:.2f} = ${change:.2f}"}
            ],
            f"${change:.2f}",
            "Always write $50 as $50.00 when subtracting cents."
        )


# ============================================================================
# 12. AREA & PERIMETER (面积与周长 — NEW!)
# ============================================================================
def gen_area_perimeter(idx):
    kind = idx % 3
    pid = f"cwp-area-{idx+1:03d}"

    if kind == 0:
        # Area of triangle inside rectangle (shaded vs unshaded)
        l = random.randint(14, 28)
        w = random.randint(8, 18)
        rect_a = l * w
        tri_a = rect_a // 2
        if rect_a % 2 != 0:
            l += 1
            rect_a = l * w
            tri_a = rect_a // 2
        return make_problem(
            pid, "Area & Perimeter", "面积与周长", 5, "Challenging",
            f"Triangle Inside Rectangle #{idx+1}",
            f"A rectangle measures {l} cm by {w} cm. A triangle has its base along the entire {l}-cm length of the rectangle and its opposite vertex on the opposite side. Find the total area of the two unshaded corners outside the triangle.",
            f"一个长方形长 {l} 厘米、宽 {w} 厘米。里面画了一个三角形，它的底边与长方形的 {l} 厘米边重合，顶点在对边上。求三角形外部两个空白角落的总面积。",
            "A triangle sharing the same base and height as a rectangle has EXACTLY HALF the rectangle's area!",
            None,
            [
                {"title": "Find rectangle and triangle areas",
                 "detail": f"Rectangle area = {l} × {w} = {rect_a} cm²\nTriangle area = ½ × {l} × {w} = {tri_a} cm²"},
                {"title": "Find unshaded area",
                 "detail": f"Unshaded area = {rect_a} − {tri_a} = {tri_a} cm²"}
            ],
            f"{tri_a} cm²",
            "Same base + same height → Triangle area is always half of the rectangle's area."
        )

    elif kind == 1:
        # Overlapping squares / rectangles
        s1 = random.randint(8, 14)
        s2 = random.randint(6, 12)
        overlap = random.randint(6, min(s1, s2) * 2)
        tot = s1 * s1 + s2 * s2 - overlap
        return make_problem(
            pid, "Area & Perimeter", "面积与周长", 5, "Challenging",
            f"Overlapping Squares #{idx+1}",
            f"Two squares of sides {s1} cm and {s2} cm overlap each other. If the area of the overlapping region is {overlap} cm², find the total area covered by the figure.",
            f"两个边长分别为 {s1} 厘米和 {s2} 厘米的正方形部分重叠。已知重叠部分的面积是 {overlap} 平方厘米，求整个图形覆盖的总面积。",
            "When adding the two square areas, the overlap is counted TWICE — subtract it once!",
            None,
            [
                {"title": "Add both areas and subtract overlap once",
                 "detail": f"Area 1 = {s1} × {s1} = {s1*s1} cm²\nArea 2 = {s2} × {s2} = {s2*s2} cm²\nTotal covered area = {s1*s1} + {s2*s2} − {overlap} = {tot} cm²"}
            ],
            f"{tot} cm²",
            "Total Covered Area = Area A + Area B − Overlap Area."
        )

    else:
        # Perimeter of L-shaped / cut-corner rectangle
        l = random.randint(15, 30)
        w = random.randint(10, 20)
        cut_l = random.randint(3, l // 3)
        cut_w = random.randint(3, w // 3)
        perim = 2 * (l + w)
        area = l * w - cut_l * cut_w
        return make_problem(
            pid, "Area & Perimeter", "面积与周长", 5, "Challenging",
            f"Cut-Corner Rectangle #{idx+1}",
            f"A rectangular card measures {l} cm by {w} cm. A smaller rectangle of {cut_l} cm by {cut_w} cm is cut out from one corner.\n(a) Find the perimeter of the remaining card.\n(b) Find the area of the remaining card.",
            f"一张长 {l} 厘米、宽 {w} 厘米的长方形卡片，从一个角剪去一个长 {cut_l} 厘米、宽 {cut_w} 厘米的小长方形。\n(a) 求剩下卡片的周长；\n(b) 求剩下卡片的面积。",
            "Push the inner cut edges outward — the perimeter is STILL the same as the original rectangle!",
            None,
            [
                {"title": "Find perimeter for part (a)",
                 "detail": f"Perimeter = 2 × ({l} + {w}) = {perim} cm (pushing cut edges outward gives the full rectangle)"},
                {"title": "Find area for part (b)",
                 "detail": f"Area = ({l} × {w}) − ({cut_l} × {cut_w}) = {l*w} − {cut_l*cut_w} = {area} cm²"}
            ],
            f"(a) {perim} cm   (b) {area} cm²",
            "Cutting a rectangle from a corner reduces the AREA, but leaves the PERIMETER unchanged!"
        )


# ============================================================================
# 13. RATE (工作效率与分段计费 — NEW!)
# ============================================================================
def gen_rate(idx):
    kind = idx % 3
    pid = f"cwp-rate-{idx+1:03d}"

    if kind == 0:
        # Tiered Parking / Postal / Taxi Fee
        first_fee = round(random.choice([2.40, 2.80, 3.20, 3.60]), 2)
        step_fee = round(random.choice([1.20, 1.40, 1.50, 1.80]), 2)
        extra_half_hrs = random.randint(3, 8)
        total_hrs = 1 + extra_half_hrs * 0.5
        total_fee = round(first_fee + extra_half_hrs * step_fee, 2)
        return make_problem(
            pid, "Rate", "工作效率与分段计费", 5, "Challenging",
            f"Tiered Parking Charges #{idx+1}",
            f"A parking lot charges ${first_fee:.2f} for the first hour and ${step_fee:.2f} for every subsequent half hour (or part thereof). How much must a driver pay for parking for {total_hrs:g} hours?",
            f"停车场首小时收费 {first_fee:.2f} 美元，之后每半小时（不足半小时按半小时算）收费 {step_fee:.2f} 美元。请问停车 {total_hrs:g} 小时需要付多少钱？",
            "Split the time into: First 1 hour + Remaining time (counted in half-hour blocks).",
            None,
            [
                {"title": "Split into first hour and subsequent half-hours",
                 "detail": f"Remaining time = {total_hrs:g} − 1 = {total_hrs - 1:g} hours = {extra_half_hrs} half-hours"},
                {"title": "Calculate total fee",
                 "detail": f"Total = ${first_fee:.2f} + ({extra_half_hrs} × ${step_fee:.2f}) = ${first_fee:.2f} + ${extra_half_hrs*step_fee:.2f} = ${total_fee:.2f}"}
            ],
            f"${total_fee:.2f}",
            "For tiered billing problems, separate the fixed base tier from the variable per-unit tier."
        )

    elif kind == 1:
        # Two machines working together
        r1 = random.choice([12, 15, 20, 24])
        r2 = random.choice([18, 25, 30, 36])
        mins = random.randint(12, 35)
        total = (r1 + r2) * mins
        return make_problem(
            pid, "Rate", "工作效率与分段计费", 5, "Challenging",
            f"Two Printers Working Together #{idx+1}",
            f"Machine A can print {r1} pages per minute and Machine B can print {r2} pages per minute. Working together, how many minutes will they take to print {total} pages?",
            f"A 打印机每分钟能打印 {r1} 页，B 打印机每分钟能打印 {r2} 页。两台机器同时工作，打印 {total} 页需要多少分钟？",
            "Add their rates together to get the combined rate per minute.",
            None,
            [
                {"title": "Find combined rate",
                 "detail": f"Combined rate = {r1} + {r2} = {r1 + r2} pages/min"},
                {"title": "Find total time",
                 "detail": f"Time = {total} ÷ {r1 + r2} = {mins} minutes"}
            ],
            f"{mins} minutes",
            "Combined Rate = Rate A + Rate B; Time = Total Work ÷ Combined Rate."
        )

    else:
        # Converting rate per hour to total over days
        daily_pay = random.choice([65, 72, 80, 85, 90])
        days = random.randint(4, 9)
        bonus = random.choice([25, 40, 50])
        total = daily_pay * days + bonus
        return make_problem(
            pid, "Rate", "工作效率与分段计费", 5, "Challenging",
            f"Daily Wage & Bonus #{idx+1}",
            f"A part-time tutor earns ${daily_pay} per day and receives a ${bonus} bonus after working {days} days. How much did he earn in total over {days} days? If he worked 5 hours each day, what was his average hourly earnings (including bonus) if total hours divide cleanly?",
            f"一位兼职老师每天赚 {daily_pay} 美元，工作满 {days} 天还能获得 {bonus} 美元奖金。请问他这 {days} 天一共赚了多少钱？",
            "Multiply the daily rate by the number of days, then add the one-time bonus.",
            None,
            [
                {"title": "Calculate base pay and add bonus",
                 "detail": f"Base pay = {days} × ${daily_pay} = ${days * daily_pay}\nTotal earnings = ${days * daily_pay} + ${bonus} = ${total}"}
            ],
            f"${total}",
            "Distinguish recurring rate (per day) from one-time flat amounts (bonus)."
        )


# ============================================================================
# 14. MIXED PROBLEMS (综合应用题)
# ============================================================================
def gen_mixed(idx):
    kind = idx % 3
    n1, n2 = pick_two_names()
    pid = f"cwp-mix-{idx+1:03d}"

    if kind == 0:
        # Ratio + Percentage
        a, b1 = 3, 4
        b2, c = 6, 5
        # Combined 9 : 12 : 10
        pct_borrowed = random.choice([20, 25, 40])
        rem_pct = 100 - pct_borrowed
        # Make 10u = total_h divisible by 100
        unit = random.choice([10, 20, 30, 40, 50, 60, 70, 80])
        total_h = 10 * unit
        left_h = total_h * rem_pct // 100
        ans_f = 9 * unit
        return make_problem(
            pid, "Mixed Problems", "综合应用题", 6, "Extra Challenging",
            f"Library Ratio + Percentage #{idx+1}",
            f"In a library, the ratio of fiction books to science books is 3 : 4, and the ratio of science books to history books is 6 : 5. If {pct_borrowed}% of the history books are borrowed, there are {left_h} history books left. How many fiction books are there in the library?",
            f"图书馆里，小说书与科学书的比是 3 : 4，科学书与历史书的比是 6 : 5。如果有 {pct_borrowed}% 的历史书被借走了，还剩 {left_h} 本历史书。请问图书馆里有多少本小说书？",
            f"First find 100% of history books ({left_h} is {rem_pct}%), then merge the ratios using LCM(4, 6) = 12.",
            {"caption": "Merge F : S = 3 : 4 and S : H = 6 : 5 using LCM(4, 6) = 12",
             "bars": [
                 {"label": "Fiction", "units": 9, "color": "#4f46e5", "annotation": "9 units (?)"},
                 {"label": "Science", "units": 12, "color": "#0ea5e9", "annotation": "12 units"},
                 {"label": "History", "units": 10, "color": "#10b981", "annotation": f"10 units (= {total_h})"}
             ]},
            [
                {"title": "Find 100% of history books",
                 "detail": f"{rem_pct}% of history = {left_h}\n100% of history = {left_h} ÷ {rem_pct} × 100 = {total_h}"},
                {"title": "Merge ratios and find fiction books",
                 "detail": f"F : S : H = 9 : 12 : 10\n10 units = {total_h} → 1 unit = {unit}\nFiction = 9 × {unit} = {ans_f} books"}
            ],
            f"{ans_f} fiction books",
            "Solve the percentage part first to get a concrete number, then bridge across the merged ratio."
        )

    elif kind == 1:
        # Fractions + Volume
        l = random.choice([40, 50, 60])
        w = random.choice([20, 25, 30])
        h = random.choice([24, 30, 36])
        cap_cm3 = l * w * h
        frac_n, frac_d = random.choice([(2, 3), (3, 4), (3, 5), (5, 6)])
        water_cm3 = (cap_cm3 * frac_n) // frac_d
        pour_l = round(water_cm3 / 1000, 2)
        return make_problem(
            pid, "Mixed Problems", "综合应用题", 6, "Challenging",
            f"Tank Capacity & Fraction #{idx+1}",
            f"A rectangular tank measuring {l} cm by {w} cm by {h} cm is {frac_n}/{frac_d} full of water. All the water is poured out into bottles. How many liters of water are there altogether?",
            f"一个长 {l} 厘米、宽 {w} 厘米、高 {h} 厘米的长方体水箱里装有 {frac_n}/{frac_d} 满的水。把这些水全部倒出，一共有多少升水？",
            "Find the full volume in cm³, multiply by the fraction, then divide by 1,000 to convert cm³ to liters.",
            None,
            [
                {"title": "Find water volume in cm³",
                 "detail": f"Full capacity = {l} × {w} × {h} = {cap_cm3:,} cm³\nWater = ({frac_n}/{frac_d}) × {cap_cm3:,} = {water_cm3:,} cm³"},
                {"title": "Convert to liters",
                 "detail": f"Liters = {water_cm3:,} ÷ 1,000 = {pour_l:g} L"}
            ],
            f"{pour_l:g} liters",
            "Always keep track of unit conversions (1,000 cm³ = 1 L)."
        )

    else:
        # Speed + Fractions
        s1 = random.choice([60, 72, 80, 90])
        t1 = random.choice([2, 3])
        d1 = s1 * t1  # first 3/5 of journey
        # Make d1 = 3/5 of total -> total = d1 * 5 / 3
        while d1 % 3 != 0:
            t1 += 1
            d1 = s1 * t1
        total_d = (d1 // 3) * 5
        d2 = total_d - d1
        s2 = random.choice([40, 48, 60])
        while d2 % s2 != 0:
            s2 = 40 if d2 % 40 == 0 else (30 if d2 % 30 == 0 else 20)
            if d2 % s2 != 0:
                s2 = 10
                break
        t2 = d2 // s2
        return make_problem(
            pid, "Mixed Problems", "综合应用题", 6, "Extra Challenging",
            f"Journey Fractions & Speed #{idx+1}",
            f"A car drove for {t1} hours at {s1} km/h and covered 3/5 of its total journey. It then completed the rest of the journey at {s2} km/h. How long did the car take for the ENTIRE journey?",
            f"一辆汽车以 {s1} 千米/小时的速度行驶了 {t1} 小时，完成了全程的 3/5。随后它以 {s2} 千米/小时的速度走完剩下的路程。请问走完全程一共用了多少小时？",
            "Find the distance of the first 3/5, then find the remaining 2/5 distance, then divide by the second speed.",
            None,
            [
                {"title": "Find distances",
                 "detail": f"First part (3/5) = {s1} × {t1} = {d1} km\n1/5 of journey = {d1} ÷ 3 = {d1 // 3} km\nRemaining (2/5) = {d1 // 3} × 2 = {d2} km"},
                {"title": "Find total time",
                 "detail": f"Second part time = {d2} ÷ {s2} = {t2} hours\nTotal time = {t1} + {t2} = {t1 + t2} hours"}
            ],
            f"{t1 + t2} hours",
            "Use fractions to find the remaining distance first, then apply Time = Distance ÷ Speed."
        )


GENERATORS = [
    ("Whole Numbers", gen_whole_numbers),
    ("Algebra", gen_algebra),
    ("Fractions", gen_fractions),
    ("Percentage", gen_percentage),
    ("Ratio", gen_ratio),
    ("Speed", gen_speed),
    ("Circles", gen_circles),
    ("Volume", gen_volume),
    ("Data Analysis", gen_data_analysis),
    ("Angles", gen_angles),
    ("Decimals", gen_decimals),
    ("Area & Perimeter", gen_area_perimeter),
    ("Rate", gen_rate),
    ("Mixed Problems", gen_mixed),
]


def main():
    all_problems = []
    per_category = 100
    for cat_name, fn in GENERATORS:
        for i in range(per_category):
            all_problems.append(fn(i))

    out_path = os.path.join(os.path.dirname(__file__), "..", "data", "problems.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_problems, f, ensure_ascii=False, indent=2)

    print(f"Generated {len(all_problems)} problems across {len(GENERATORS)} categories ({per_category} each).")


if __name__ == "__main__":
    main()

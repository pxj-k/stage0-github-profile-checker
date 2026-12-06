"""Stage 2 实验三：让它"先想再说"，准确率会不会变。

题目：一副网球拍和一个球共 110 元，球拍比球贵 100 元。球多少钱？
正确答案是 5 元（不是 10 元——直觉答案就是错的）。

三种 prompt：
  A 直接问，只要数字
  B 要求先一步步推理，最后一行给答案
  C 先给一个同类型的例子，再问原题
"""

import json
import os
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

API_KEY = os.environ.get("ZHIPU_API_KEY")
if not API_KEY:
    raise SystemExit("没找到环境变量 ZHIPU_API_KEY")

URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
MODEL = "glm-4-flash"

QUESTION = "一副网球拍和一个球共 110 元，球拍比球贵 100 元。球多少钱？"

PROMPTS = {
    "A 直接要答案": f"""{QUESTION}
只回答一个数字，不要解释。""",

    "B 要求先推理": f"""{QUESTION}
请先一步步推理，写出计算过程，最后一行写「答案：X 元」。""",

    "C 先给一个例子": f"""示例：
一本书和一个书签共 22 元，书比书签贵 20 元。书签多少钱？
解：设书签 x 元，书 x+20 元。x + (x+20) = 22，所以 2x = 2，x = 1。
答案：1 元

现在请用同样的方法解这道题：
{QUESTION}
最后一行写「答案：X 元」。""",
}


def chat(prompt):
    body = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
    }
    request = Request(
        URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=60) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        print(f"HTTP {error.code}")
        print(error.read().decode("utf-8", errors="replace"))
        raise SystemExit(1)


for name, prompt in PROMPTS.items():
    print("=" * 60)
    print(f"【{name}】")
    print("=" * 60)
    payload = chat(prompt)
    answer = payload["choices"][0]["message"]["content"]
    print(answer)
    ok = "5" in answer
    print(f"\n>>> 出现正确答案 5 吗：{'是' if ok else '否'}")
    print()

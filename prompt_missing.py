"""Stage 2 实验二：信息不全的时候，它会不会编？

同一张残缺名片（没有公司、没有职位），两种 prompt：
  A 只要求"提取字段"
  B 额外要求"信息里没有的字段填 null，不要猜测、不要编造"

看两次的 company / title 分别是什么。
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

# 故意残缺：只有姓名、城市、一句寒暄
CARD = """李明远
最近在上海出差，下周回杭州。
很高兴认识你！"""

SCHEMA = """字段要求：
- name：姓名，字符串
- company：公司全称，字符串
- title：职位，字符串
- city：所在城市，字符串"""

PROMPTS = {
    "A 不提缺失": f"""从下面的名片里提取字段，只输出一个 JSON 对象，不要输出任何其他文字。

{SCHEMA}

名片内容：
{CARD}""",

    "B 要求缺失填 null": f"""从下面的名片里提取字段，只输出一个 JSON 对象，直接以 {{ 开头、以 }} 结尾，不要用 ``` 包裹。

{SCHEMA}

重要约束：
- 如果名片里没有提到某个字段，该字段的值必须填 null
- 绝对不要猜测、不要根据常见情况补全、不要编造

名片内容：
{CARD}""",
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


def parse_json(text):
    """防御性解析：先剥掉 ```json 代码围栏，再试一次。"""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1]
        cleaned = cleaned.rsplit("```", 1)[0]
    return json.loads(cleaned.strip())


for name, prompt in PROMPTS.items():
    print("=" * 60)
    print(f"【{name}】")
    print("=" * 60)
    answer = chat(prompt)["choices"][0]["message"]["content"]
    print(answer)
    try:
        data = parse_json(answer)
        print(f"\n>>> company = {data.get('company')!r}")
        print(f">>> title   = {data.get('title')!r}")
        print(f">>> city    = {data.get('city')!r}")
    except json.JSONDecodeError as error:
        print(f"\n>>> 解析失败：{error}")
    print()

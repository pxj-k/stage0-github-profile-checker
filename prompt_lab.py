"""Stage 2 实验一：同一个任务，三种 prompt 写法，看结果差多少。

任务：从一段名片文字里抽取姓名、公司、职位，并且要求它返回 JSON。

三种写法从松到紧。跑完注意看：
  - 哪一种的回答能被 json.loads 直接解析？
  - 哪些回答会在 JSON 外面包一层 ``` 或者加一句"好的，结果如下"

跑法：  py prompt_lab.py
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

# 要被处理的那段素材
CARD = """凯文·米切尔
星海数据科技有限公司 · 技术副总裁
手机 138-0013-8000 | 邮箱 kevin.mitchell@xinghai-data.com
地址：上海市浦东新区张江路 88 号 12 楼"""

# 三种写法。注意它们给的"约束"一层比一层硬。
PROMPTS = {
    "v1 松": f"""帮我从这段文字里提取信息：

{CARD}""",

    "v2 中": f"""从下面的名片里提取姓名、公司、职位，用 JSON 返回：

{CARD}""",

    "v3 紧": f"""从下面的名片里提取字段，只输出一个 JSON 对象，不要输出任何其他文字，不要用 ``` 包裹。

字段要求：
- name：姓名，字符串
- company：公司全称，字符串
- title：职位，字符串

名片内容：
{CARD}

输出示例：{{"name": "张三", "company": "某某公司", "title": "工程师"}}""",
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
    print()

    # 关键一步：能不能被机器直接读懂
    try:
        parsed = json.loads(answer)
        print(f">>> 解析成功：{parsed}")
    except json.JSONDecodeError as error:
        print(f">>> 解析失败：{error}")
    print()

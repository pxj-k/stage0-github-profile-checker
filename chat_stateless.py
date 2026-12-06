"""Stage 1 实验三：模型是无状态的——它没有记忆，"记得"全靠你把历史重新发过去。

三个实验：
  1. 两次独立请求 → 它不知道上一轮说过什么
  2. 把历史塞进 messages → 它"记得"了
  3. 用 system 角色给它立规矩 → 它的行为被改变

跑法：  py chat_stateless.py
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


def chat(messages, temperature=0.7):
    """发一次请求，返回整个 JSON。messages 就是"这次摊在桌上的所有纸"。"""
    body = {"model": MODEL, "messages": messages, "temperature": temperature}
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


def ask(messages, label="它"):
    payload = chat(messages)
    answer = payload["choices"][0]["message"]["content"].strip()
    print(f"{label}：{answer}")
    print(f"   (这次总共用了 {payload['usage']['total_tokens']} 个 token)\n")
    return answer


print("=== 实验 1：两次独立请求（每次都是崭新的桌子） ===\n")
ask([{"role": "user", "content": "我叫杰，请记住我的名字。"}], "它")
first_reply = ask([{"role": "user", "content": "我叫什么？"}], "它")

print("=== 实验 2：把历史一起发过去（同样的两个问题） ===\n")
history = [
    {"role": "user", "content": "我叫杰，请记住我的名字。"},
    {"role": "assistant", "content": first_reply},
    {"role": "user", "content": "我叫什么？"},
]
ask(history, "它")

print("=== 实验 3：system 角色给它立规矩 ===\n")
with_system = [
    {"role": "system", "content": "你是一个惜字如金的助手，任何问题都只用四个字回答。"},
    {"role": "user", "content": "介绍一下你自己，说详细一点。"},
]
ask(with_system, "它")

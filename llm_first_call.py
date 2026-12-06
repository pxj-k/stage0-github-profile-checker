"""Stage 1 第一次模型调用：发一个 POST，拿回一段文字。

对照 github_profile.py 看，骨架是同一个：发请求 → 解析 JSON → 取字段。
不同只有三处：GET 变 POST、多一个 Authorization 头、请求体里带着对话内容。
跑法：  py llm_first_call.py
"""

import json
import os
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# 1. 密钥从环境变量读，绝不写死在代码里
API_KEY = os.environ.get("ZHIPU_API_KEY")
if not API_KEY:
    raise SystemExit("没找到环境变量 ZHIPU_API_KEY，先在当前窗口设好再跑")

URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"

# 2. 请求体：模型名 + messages 数组 + 温度
body = {
    "model": "glm-4-flash",
    "messages": [
        {"role": "user", "content": "在大型语言模型（LLM）的语境里，用一句话解释什么是 token"},
    ],
    "temperature": 0.99,
}

# 3. 这三行是和 GET 请求最大的区别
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
        payload = json.loads(response.read().decode("utf-8"))
except HTTPError as error:
    # 服务器的解释在错误的响应体里，不读就永远只能看到 "400 Bad Request"
    print(f"HTTP {error.code}")
    print(error.read().decode("utf-8", errors="replace"))
    raise SystemExit(1)

# 4. 从 JSON 里取字段——和取 data["followers"] 是同一件事
print("---- 模型回答 ----")
print(payload["choices"][0]["message"]["content"])
print()
print("---- 计费信息 ----")
print(json.dumps(payload["usage"], ensure_ascii=False, indent=2))

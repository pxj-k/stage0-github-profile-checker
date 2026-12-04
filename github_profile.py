"""Stage 0 主线练习：GitHub 数据小工具。

不需要账号、不需要 token、不需要付费。
跑法（本机 python 是占位程序，必须用 py）：  py github_profile.py
"""


import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

url = "https://api.github.com/users/torvalds"
request = Request(url, headers={"User-Agent": "stage-0-practice"})

with urlopen(request, timeout=10) as response:
    text = response.read().decode("utf-8")

data = json.loads(text)
result = f"{data['login']} 有 {data['followers']} 位关注者"
print(result)
Path("result.txt").write_text(result + "\n", encoding="utf-8")
print(Path("result.txt").resolve())
print("这是 feature/hello 分支上的改动")
"""离线版：不联网也能练"读 JSON → 取值 → 写文件"。

sample_github_user.json 是 2026-12-02 从 https://api.github.com/users/torvalds
真实抓到的一份响应（裁掉了头像链接等大字段），结构与线上完全一致。

跑法：py profile_offline.py
"""
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ① 读文件里的文字
text = Path("sample_github_user.json").read_text(encoding="utf-8")

# ② 文字 → Python 的 dict
profile = json.loads(text)

# ③ 按路径取值
result = f"{profile['login']} 有 {profile['followers']} 位关注者"
print(result)

# ④ 顺手看看还能取到什么
print(f"姓名：{profile['name']}")
print(f"公开仓库数：{profile['public_repos']}")
print(f"注册时间：{profile['created_at']}")
print(f"邮箱：{profile['email']}   ← 可能是 None，None 不是空字符串")

Path("result.txt").write_text(result + "\n", encoding="utf-8")
print(f"已写入：{Path('result.txt').resolve()}")

import json
import urllib.request
import urllib.error

key = input("请粘贴你的智谱 API Key，然后按回车：").strip()
URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
MODEL = "glm-4-flash"

# 这是一段真实的岗位描述（来自 LEDTECH 的 JD）
jd = """
Assist in developing, maintaining and updating websites and software applications.
Support the implementation of new features and improvements to existing systems.
Test websites and applications, identify issues and help resolve bugs.
Basic knowledge of programming and web development, such as HTML, CSS and JavaScript.
Familiarity with at least one programming language, such as Python, Java or JavaScript.
"""

# 这是发给 AI 的指令：提取技能关键词，并以 JSON 格式返回
prompt = (
    "请从下面的岗位描述中提取技能关键词，只输出 JSON，不要输出其他文字。\n"
    "JSON 格式：{\"skills\": [\"技能1\", \"技能2\"]}\n\n"
    "岗位描述：\n" + jd
)

payload = {
    "model": MODEL,
    "messages": [{"role": "user", "content": prompt}],
}
data = json.dumps(payload).encode("utf-8")
req = urllib.request.Request(
    URL,
    data=data,
    headers={
        "Content-Type": "application/json",
        "Authorization": "Bearer " + key,
    },
)

print("\n正在让 AI 提取技能关键词，请稍候...")
try:
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))
    text = result["choices"][0]["message"]["content"]
    print("\n===== AI 的原始回复 =====")
    print(text)
    print("==========================")

    # 清洗：AI 有时会用 ```json ... ``` 把 JSON 包起来，先把这些反引号去掉
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned[cleaned.find("{") : cleaned.rfind("}") + 1]

    # 把清洗后的 JSON 字符串解析成 Python 对象，取其中的 skills 列表
    skills = json.loads(cleaned)["skills"]
    print("\n提取出的技能：")
    for s in skills:
        print(" -", s)
except Exception as e:
    print("\n失败：", type(e).__name__, str(e))
    print("把这段报错发给 WorkBuddy 帮你排查。")

input("\n按回车键关闭窗口...")

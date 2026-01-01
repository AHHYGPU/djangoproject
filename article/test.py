from openai import OpenAI

client = OpenAI(
    api_key="sk-fb6d0b7c37054e47b6baa764e5860d6d",
    base_url="https://api.deepseek.com"
)

response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": "请你简要的介绍自己"},
        {"role": "user", "content": "Hello"},
    ],
    stream=True
)

# 流式响应的处理方式
for chunk in response:
    if chunk.choices[0].delta.content is not None:
        print(chunk.choices[0].delta.content, end="", flush=True)
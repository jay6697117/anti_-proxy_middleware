import httpx
from anthropic import Anthropic

# 某些环境可能会自动注入代理配置 (e.g. 127.0.0.1:7890)
# 这会导致连接本地服务 (127.0.0.1:8045) 时发生 502 错误
# 因此这里我们通过 httpx.Client(trust_env=False) 显式禁用代理
client = Anthropic(
    # Point to the middleware proxy on port 8046
    base_url="http://127.0.0.1:8046",
    api_key="sk-2a45872541844e6aa2519566b638492c",
    http_client=httpx.Client(trust_env=False),
)

print("Sending request to middleware proxy (port 8046)...")

# 注意: Antigravity 支持使用 Anthropic SDK 调用任意模型
try:
    # 使用流式输出以避免超时
    with client.messages.stream(
        model="claude-opus-4-5-thinking",
        # 对应 CLAUDE_CODE_MAX_OUTPUT_TOKENS (总输出上限，包含思考内容)
        max_tokens=64000,
        # 对应 MAX_THINKING_TOKENS (思考过程的 token 预算)
        # 注意：budget_tokens 必须小于 max_tokens
        thinking={"type": "enabled", "budget_tokens": 32000},
        messages=[
            {
                "role": "user",
                "content": "详细介绍一下你是什么模型,比如版本号和训练数据截止日期等",
            }
        ],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
        print()  # Add a newline at the end

except Exception as e:
    print(f"\nError: {e}")

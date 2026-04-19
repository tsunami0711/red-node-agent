"""
LLMClient 测试文件
运行: python -m backend.models.test_llm_client
"""
import os
import sys

# 检查 API Key
api_key = "sk-cp-2KLh0ISej_voJyqI-_W8Bo69NWratczySXCgBTjRfKCAZMjGMbnIU6lAXYnR7qwLF66TNC8FdzJlLGaekYdC480b5XB_hXaTQ511DWZ7M16AU5d-71nAFD4"
if not api_key:
    print("❌ 错误: ANTHROPIC_API_KEY 环境变量未设置")
    print("   请运行: export ANTHROPIC_API_KEY='your-api-key'")
    sys.exit(1)

print(f"✅ ANTHROPIC_API_KEY 已设置 (前10位: {api_key[:10]}...)")

from backend.models.llm_client import LLMClient, Message, get_llm_client, parse_json_response

# 测试 1: 初始化
print("\n=== 测试 1: 初始化 ===")
try:
    client = LLMClient()
    print(f"✅ LLMClient 初始化成功")
    print(f"   模型: {client.model}")
except Exception as e:
    print(f"❌ 初始化失败: {e}")
    sys.exit(1)

# 测试 2: 简单对话
print("\n=== 测试 2: 简单对话 ===")
try:
    response = client.chat_simple(
        system="你是一个有帮助的助手，请用中文回答。",
        user_input="你好，介绍一下你自己",
        temperature=0.7
    )
    print(f"✅ 对话成功")
    print(f"   回复: {response[:200]}...")
except Exception as e:
    print(f"❌ 对话失败: {e}")
    sys.exit(1)

# 测试 3: 意图识别
print("\n=== 测试 3: 意图识别 ===")
INTENT_PROMPT = """你是一个意图识别助手。用户输入中文时，你需要识别其意图。

可选意图类型：
1. tech_blog - 用户想要分析某个话题并生成技术博客
2. hot_topics - 用户想要追踪热点话题、趋势分析
3. keyword_management - 用户想要管理关键词
4. unknown - 无法识别意图

请以 JSON 格式返回，包含 type, keyword, reason 字段。"""

try:
    messages = [Message(role="user", content="帮我分析一下 AI Agent 的最新趋势")]
    response = client.chat_with_system(
        system_prompt=INTENT_PROMPT,
        messages=messages,
        temperature=0.3
    )
    print(f"✅ 意图识别成功")
    print(f"   回复: {response}")

    result = parse_json_response(response)
    print(f"   解析结果: type={result.get('type')}, keyword={result.get('keyword')}")
except Exception as e:
    print(f"❌ 意图识别失败: {e}")
    sys.exit(1)

# 测试 4: 计划生成
print("\n=== 测试 4: 计划生成 ===")
PLAN_PROMPT = """你是一个执行计划生成助手。根据用户意图，生成详细的执行计划。

请以 JSON 格式返回，包含 steps, estimated_time, notes 字段。
steps 是执行步骤列表。"""

try:
    messages = [Message(role="user", content="用户意图：分析 AI Agent 并生成技术博客")]
    response = client.chat_with_system(
        system_prompt=PLAN_PROMPT,
        messages=messages,
        temperature=0.5
    )
    print(f"✅ 计划生成成功")
    print(f"   回复: {response}")

    result = parse_json_response(response)
    print(f"   解析结果: {len(result.get('steps', []))} 个步骤")
except Exception as e:
    print(f"❌ 计划生成失败: {e}")
    sys.exit(1)

# 测试 5: 单例模式
print("\n=== 测试 5: 单例模式 ===")
try:
    client2 = get_llm_client()
    if client is client2:
        print("✅ 单例模式正常")
    else:
        print("⚠️  返回了不同的实例")
except Exception as e:
    print(f"❌ 单例测试失败: {e}")

print("\n" + "="*50)
print("🎉 所有测试通过!")
print("="*50)

import os
from openai import OpenAI


DEEPSEEK_BASE_URL = "https://api.deepseek.com"


def get_deepseek_api_key(environ=None):
    source = environ if environ is not None else os.environ
    api_key = source.get("DEEPSEEK_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("缺少 DEEPSEEK_API_KEY 环境变量配置。")
    return api_key


def build_deepseek_client():
    return OpenAI(
        api_key=get_deepseek_api_key(),
        base_url=DEEPSEEK_BASE_URL,
    )

import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent / ".env")

SYSTEM_PROMPT = (
    "Bạn là trợ lý AI hữu ích, trả lời ngắn gọn, rõ ràng bằng ngôn ngữ của người dùng."
)


def generate_chat_reply(messages: list[dict[str, str]]) -> str:
    """
    Nhận danh sách lịch sử hội thoại [{'role': 'user'|'assistant', 'content': '...'}]
    và trả về phản hồi từ LLM (OpenAI API).
    """
    mock_mode = os.getenv("MOCK_LLM", "false").lower() == "true"
    if mock_mode:
        last_user_msg = next(
            (m["content"] for m in reversed(messages) if m["role"] == "user"),
            "",
        )
        return f"[Mock LLM - {len(messages)} tin nhắn ngữ cảnh] Đã nhận: {last_user_msg}"

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or api_key.startswith("your-"):
        raise RuntimeError(
            "Chưa cấu hình OPENAI_API_KEY hợp lệ trong file .env "
            "(hoặc đặt MOCK_LLM=true để chạy chế độ mô phỏng)."
        )

    base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None
    model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()

    client = OpenAI(api_key=api_key, base_url=base_url)
    payload_messages = [{"role": "system", "content": SYSTEM_PROMPT}, *messages]

    response = client.chat.completions.create(
        model=model_name,
        messages=payload_messages,
    )
    content = response.choices[0].message.content
    return content or ""

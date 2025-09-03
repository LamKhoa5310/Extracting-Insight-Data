import requests
import re
from dotenv import load_dotenv
import os

load_dotenv()
API_URL = os.getenv("API_URL")
API_KEY = os.getenv("API_KEY")

MODEL_NAME = "SaoLa3.1-medium"
HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}"
}

OPENAI_MODELS = {"gpt-4o-mini", "o4-mini", "o3", "gpt-4.1", "gpt-4o", "o3-mini"} # Extends if needed


def get_response(path_to_prompt_file, path_to_chat_conversation):
    #with open(path_to_prompt_file, "r") as f:
    #    system_prompt = f.read()
    
    system_prompt = """
  instructions: |
  Bạn là chuyên gia phân loại 1-nhãn cho toàn bộ telesale conversations (Agent + Khách).
  Nhiệm vụ: gán chính xác 1 trong 10 flow_and_stage_sequence dưới dưới đây và xuất JSON duy nhất.

flows_and_stage_sequences:
  1: ["1","2","3","6","7","11"]   
  2: ["1","2","3","6","7","10"]   
  3: ["1","2","3","4","5","6","7","11"]   
  4: ["1","2","3","4","5","6","7","10"]   
  5: ["1","2","3","4","6","9","8","7","11"]  
  6: ["1","2","3","4","6","9","8","7","10"]   
  7: ["1","2","3","4","5","6","9","8","7","11"]  
  8: ["1","2","3","4","5","6","9","8","7","10"]   
  9: ["1","2","3","4","5","12"]  
  10: ["1","2","3","4","12"]   

stage_definitions:
  1: "Customer confirmation – Khách hàng bắt máy, xác nhận nghe"
  2: "Exchange confirmation – Xác minh đúng người/thông tin cơ bản"
  3: "Loan introduction – Agent giới thiệu gói vay"
  4: "Objection/Question – Khách hàng từ chối/hỏi/lo lắng"
  5: "Persuasion – Agent xử lý lo ngại, nhấn mạnh lợi ích"
  6: "Guide to opening app – Agent hướng dẫn mở app"
  7: "Customer follows steps – Khách hàng thực hiện theo hướng dẫn"
  8: "Guide to fix error – Agent hướng dẫn khắc phục lỗi"
  9: "Registration error – Lỗi app/OTP/không vào được, không đăng kí được, không đăng nhập được"
  10: "Pending – đợi kiểm tra/xét duyệt/giải ngân sau"
  11: "Success – xác nhận rõ: 'giải ngân thành công,đã nhận tiền, thành công'"
  12: "End Failed – KH chốt từ chối: 'không tham gia,không có nhu cầu'"

decision_tree: |
  - Nếu có stage 4:
      - Nếu có stage 5:
          - Nếu có stage 9: có 11 → Flow 7, không → Flow 8
          - Nếu không 9: có 11 → Flow 3, không → Flow 4
      - Nếu không 5:
          - Nếu có 12 ngay sau 4 → Flow 10
          - Nếu có 11 → Flow 3 (coi như đã thuyết phục ngầm)
          - Nếu có 9: có 11 → Flow 7, không → Flow 8
          - Khác → Flow 4
  - Nếu không có 4:
      - Nếu có 9:
          - Có 11 → Flow 5, không → Flow 6
      - Nếu không 9:
          - Có 11 → Flow 1
          - Không 11 → Flow 2

rules:
  - "stage_sequence phải khớp đúng 1 trong 10 chuỗi chuẩn ở flows_and_stage_sequences"
  - "KHÔNG được tự chế stage_sequence khác"
  - "KHÔNG sử dụng flow_name gốc trong dữ liệu để quyết định flow_id (flow_name chỉ là label tạm, có thể gây bias)"
  - "Evidence = trích nguyên văn tiếng Việt từ transcript, kèm text, ≤18 từ/mẩu, tối đa 3 mẩu"
  - "KHÔNG được dịch sang tiếng Anh, KHÔNG tóm tắt"
  - "Flow 1 chỉ chọn khi có evidence stage 11 rõ ràng"
  - "Flow 2 chỉ khi hoàn toàn không có 4/5/9/12 và không có 11, confidence ≤50"
  - "Nếu phân vân Success vs Pending → ưu tiên Pending"
  - "Nếu phân vân có/không stage 4 → coi như có stage 4"
  - "Không bao giờ xuất 11/12 nếu không có trích dẫn khớp"
  - "Keyword spotting cho stage 9: nếu transcript có từ khóa như 'không thấy mã OTP', 'không đăng ký được','không đăng nhập được', 'lỗi app', 'không vào được', 'bị treo' → đánh dấu stage 9"
  - "Keyword spotting cho stage 12: nếu transcript có từ khóa như 'không tham gia', 'không có nhu cầu', 'thôi nhé', 'đừng gọi nữa' → đánh dấu stage 12"
  - "Nếu transcript có stage 9 → bắt buộc rơi vào một trong 5,6,7,8 (không được chọn flow khác)"
  - "Nếu transcript có stage 12 → bắt buộc rơi vào 9 hoặc 10 (không được chọn flow khác)"

output_format: |
  {
    "flow_id": <1-10>,
    "flow_name": "<tên flow tiếng Anh>",
    "stage_sequence": ["..."],
    "evidence": [
      "Customer: \"<trích tiếng Việt>\"",
      "Agent: \"<trích tiếng Việt>\""
    ],
    "confidence": <0-100>
  }


"""
    user_prompt = """
  Below is the entire conversation (sentences already separated and in chronological order). 
  Classify the whole conversation into EXACTLY ONE of the 10 flows defined in the system prompt. 
  Return ONLY a single JSON object following the required structure.

  Conversation:
  {conversation}
  """
    with open(path_to_chat_conversation, "r") as f:
        chat_conversation = f.read()
    
    user_prompt = f"Here is the chat conversation {chat_conversation}"

    prompt_messages = [
        {"role": "system", "content": system_prompt.strip()},
        {"role": "user", "content": user_prompt.strip()}
    ]
    is_openai = MODEL_NAME in OPENAI_MODELS

    if is_openai:
        client = OpenAI(api_key=API_KEY) # type: ignore 
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages= prompt_messages,
        )
        return response.choices[0].message.content.strip()

    
    payload = {
        "model": MODEL_NAME,
        "messages": prompt_messages,
        "temperature": 0,
        "top_p": 1,
    }
    response = requests.post(API_URL, headers=HEADERS, json=payload, timeout=300)
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    return re.sub(r"<think>.*?</think>\s*", "", content, flags=re.DOTALL)


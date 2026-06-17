# banhcanh-beobum

Chatbot tư vấn đầu tư Zalopay chạy trên GreenNode AgentBase.

---

## Problem

Người dùng Zalopay có tiền nhàn rỗi nhưng không biết nên gửi tiết kiệm, mua chứng chỉ quỹ hay đầu tư chứng khoán — và không có ai hỏi đúng nhu cầu, tính lãi thực tế, rồi chỉ ra sản phẩm phù hợp nhất cho họ.

---

## Users

Người dùng Zalopay đang tìm kênh đầu tư phù hợp với số tiền, thời gian và mức chấp nhận rủi ro của bản thân — từ người chưa có kinh nghiệm đến người đã quen gửi tiết kiệm.

---

## Solution

Agent đóng vai **BanhcanhBeoBum** — một người bạn tài chính trên Zalopay. Trong mỗi cuộc trò chuyện, agent:

1. Khai thác tự nhiên 6 thông tin: mục tiêu, số tiền, thời gian, mức rủi ro, nhu cầu nhận lãi, kinh nghiệm.
2. Tính lãi thực tế theo công thức: `số tiền × lãi suất / 365 × số ngày`, làm tròn đến nghìn đồng.
3. Xếp hạng sản phẩm phù hợp từ cao xuống thấp trong 4 kênh: số dư sinh lời (4,7%/năm), tiết kiệm có kỳ hạn (4,75–7,4%/năm), chứng chỉ quỹ (~7–26%/năm), chứng khoán qua DNSE.
4. Trả về hồ sơ khách hàng dưới dạng JSON sau mỗi tin nhắn để frontend hoặc hệ thống downstream đọc tiếp.

Hội thoại được lưu theo `session_id` + `user_id` thông qua **AgentBase Memory**, nên agent nhớ ngữ cảnh xuyên suốt phiên.

---

## How to run

### Yêu cầu

- Python 3.10+
- GreenNode IAM Service Account ([tạo tại đây](https://iam.console.vngcloud.vn/service-accounts))

### Cài đặt

```bash
# Windows (PowerShell)
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Cấu hình `.env`

```bash
cp .env.example .env
```

Điền các biến sau vào `.env`:

| Biến | Ví dụ | Mô tả |
|---|---|---|
| `GREENNODE_CLIENT_ID` | `e0f2e5...` | Client ID của IAM Service Account |
| `GREENNODE_CLIENT_SECRET` | `7c4470...` | Client Secret của IAM Service Account |
| `GREENNODE_AGENT_IDENTITY` | `banhcanh-beobum` | Tên agent đã đăng ký trên AgentBase |
| `MEMORY_ID` | `mem-xxx` | ID Memory đã tạo trên AgentBase |
| `LLM_API_KEY` | `sk-...` | API key của LLM provider |
| `LLM_BASE_URL` | `https://maas-llm-aiplatform-hcm.api.vngcloud.vn/v1` | Base URL OpenAI-compatible |
| `LLM_MODEL` | `claude-sonnet-4-6` | Tên model |

> Để lấy `LLM_API_KEY` và `MEMORY_ID` trên GreenNode, dùng `/agentbase-llm` và `/agentbase-memory` trong Claude Code.

### Chạy local

```bash
python main.py
```

Test nhanh:

```bash
curl -X POST http://127.0.0.1:8080/invocations \
  -H "Content-Type: application/json" \
  -H "X-GreenNode-AgentBase-User-Id: user-001" \
  -H "X-GreenNode-AgentBase-Session-Id: session-001" \
  -d '{"message": "Tôi có 50 triệu muốn đầu tư"}'
```

Truy cập giao diện chat: [http://127.0.0.1:8080](http://127.0.0.1:8080)

### Deploy lên AgentBase

```bash
# Trong Claude Code
/agentbase-deploy
```

---

## What to customize

| Chỗ cần chỉnh | File | Dòng | Ghi chú |
|---|---|---|---|
| Tên agent, giọng văn, cách xưng hô | `main.py` | ~51 | Biến `SYSTEM_PROMPT` — toàn bộ tính cách và quy tắc viết |
| Dữ liệu sản phẩm (lãi suất, tên quỹ…) | `main.py` | ~60–68 | Phần "DỮ LIỆU SẢN PHẨM ZALOPAY" trong prompt |
| Gợi ý theo mục tiêu | `main.py` | ~69–71 | Phần "GỢI Ý THEO MỤC TIÊU" |
| Các trường hồ sơ khách hàng (profile JSON) | `main.py` | ~82–84 | Thêm/bớt trường trong thẻ `<profile>` |
| Nhiệt độ sinh văn bản | `main.py` | ~47 | `temperature=0.7` trong `ChatOpenAI(...)` |
| Model LLM | `.env` | — | Biến `LLM_MODEL` |
| Giới hạn token phản hồi | `main.py` | ~48 | `max_tokens=2000` trong `ChatOpenAI(...)` |

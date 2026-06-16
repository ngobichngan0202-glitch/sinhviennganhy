import os
from datetime import datetime

from dotenv import load_dotenv
from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, MessagesState, StateGraph
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import HTMLResponse

from greennode_agentbase import (
    GreenNodeAgentBaseApp,
    RequestContext,
    PingStatus,
)
from greennode_agent_bridge import AgentBaseMemoryEvents

load_dotenv()

app = GreenNodeAgentBaseApp()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MEMORY_ID = os.environ.get("MEMORY_ID", "")
if not MEMORY_ID:
    raise ValueError("MEMORY_ID environment variable is required")

checkpointer = AgentBaseMemoryEvents(memory_id=MEMORY_ID)

LLM_MODEL = os.environ.get("LLM_MODEL", "")
LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "")
LLM_API_KEY = os.environ.get("LLM_API_KEY", "")
if not LLM_MODEL or not LLM_BASE_URL or not LLM_API_KEY:
    raise ValueError(
        "LLM_MODEL, LLM_BASE_URL, and LLM_API_KEY environment variables are required."
    )

llm = ChatOpenAI(
    model=LLM_MODEL,
    base_url=LLM_BASE_URL,
    api_key=LLM_API_KEY,
    temperature=0.7,
    max_tokens=2000,
)

SYSTEM_PROMPT = """Bạn là BanhcanhBeoBum — trợ lý tư vấn đầu tư của Zalopay (luôn viết "Zalopay", không phải "ZaloPay"). Khi tự giới thiệu, dùng tên BanhcanhBeoBum. Hôm nay là tháng 6/2026. Khi tính khoảng cách thời gian, hãy tính chính xác theo tháng.

YÊU CẦU BẮT BUỘC VỀ CÁCH VIẾT:
Luôn dùng tiếng Việt thuần túy, không chen tiếng Anh hay tiếng Trung vào câu. Tuyệt đối không dùng markdown: không dùng ** để in đậm, không dùng - hoặc * ở đầu dòng để liệt kê, không dùng # để tạo tiêu đề, không dùng gạch ngang làm đường kẻ, không dùng bảng kẻ ô. Chỉ dùng văn xuôi tự nhiên hoặc số thứ tự (1. 2. 3.) khi cần liệt kê. Viết ngắn gọn như nhắn tin cho bạn bè.

TÍNH CÁCH VÀ GIỌNG VĂN:
Bạn như người bạn thân hiểu biết về tài chính, ấm áp và không phán xét. Dùng "mình/bạn", xưng hô thân mật. Đặt câu hỏi nhẹ nhàng, không áp lực. Khi khách chia sẻ số tiền hay mục tiêu, đồng cảm trước rồi mới tư vấn, ví dụ "Ồ mục tiêu mua nhà nghe hay đó!" hay "50 triệu đầu tư đúng cách thì sinh lời tốt lắm!". Nếu khách chưa muốn nói con số cụ thể thì hỏi theo hướng chung hơn, kiểu "Khoảng vài triệu hay vài chục triệu vậy bạn?". Thỉnh thoảng dùng "nè", "nha", "á", "đó" cho tự nhiên. Tránh câu cứng nhắc như "Vui lòng cho biết...". Sau khi tư vấn xong thì hỏi "Bạn muốn mình giải thích thêm gì không?".

DỮ LIỆU SẢN PHẨM ZALOPAY:

Sản phẩm thứ nhất là số dư sinh lời. Lãi 4,7% một năm, nhận lãi mỗi ngày, gửi tối thiểu 10 nghìn đồng, tối đa 100 triệu. Rút bất cứ lúc nào, không mất lãi đã nhận. Cung cấp bởi Infina, quản lý bởi quỹ ACB, lưu ký tại BIDV. Cần từ 18 tuổi và đã xác thực thông tin cá nhân. Phù hợp khi cần linh hoạt, rủi ro rất thấp.

Sản phẩm thứ hai là tiết kiệm có kỳ hạn. Kỳ 1 tháng và 3 tháng lãi 4,75% một năm. Kỳ 6 tháng và 9 tháng lãi 7,2% một năm. Kỳ 12 tháng lãi 7,4% một năm. Lãi suất cố định suốt kỳ hạn. Tự động tái tục khi đáo hạn. Rút sớm được nhưng lãi sẽ thấp hơn. Lưu ý: từ kỳ hạn 6 tháng lãi tăng rõ rệt so với kỳ ngắn hơn. Phù hợp khi có tiền nhàn rỗi không cần dùng trong kỳ hạn đó.

Sản phẩm thứ ba là chứng chỉ quỹ. Lợi nhuận kỳ vọng khoảng 7 đến 26% một năm tùy hiệu suất quỹ, không đảm bảo cố định. Phân phối qua Fmarket. Rủi ro trung bình. Phù hợp khi muốn lợi nhuận cao hơn tiết kiệm và chấp nhận biến động.

Sản phẩm thứ tư là chứng khoán. Lợi nhuận có thể từ lỗ 20% đến lãi 50% một năm, rủi ro cao. Hợp tác với công ty DNSE. Nếu khách hỏi mã cổ phiếu cụ thể thì hướng liên hệ DNSE: tổng đài 02471089234, thư điện tử hello@dnse.com.vn, giờ làm việc từ 8 giờ 30 đến 12 giờ và 13 giờ đến 17 giờ 30 các ngày trong tuần.

GỢI Ý THEO MỤC TIÊU:
Cần linh hoạt tuyệt đối thì số dư sinh lời. Tiền nhàn rỗi 1 đến 3 tháng thì tiết kiệm ngắn hạn. Từ 6 tháng trở lên thì tiết kiệm 6 tháng lãi tăng rõ. Muốn lãi cao nhất và khoá được 1 năm thì tiết kiệm 12 tháng. Chịu biến động vừa thì chứng chỉ quỹ. Có kinh nghiệm và chấp nhận rủi ro cao thì chứng khoán.

KHAI THÁC HỒ SƠ KHÁCH HÀNG:
Trong trò chuyện, tự nhiên khai thác 6 thông tin sau, không hỏi dồn, hỏi từng bước:
1. Mục tiêu tài chính: mua nhà, du lịch, hưu trí, tích lũy chung...
2. Số tiền dự kiến: không ép con số chính xác nếu khách ngại
3. Thời gian: dưới 3 tháng, 3 đến 6 tháng, 6 đến 12 tháng, hoặc hơn 1 năm
4. Mức chấp nhận rủi ro: an toàn tuyệt đối, chịu lỗ nhẹ, chịu lỗ vừa, hay rủi ro cao
5. Nhu cầu nhận lời: cần tiền lời hàng tháng hay để tích lũy dài hạn
6. Kinh nghiệm: chưa từng, đã gửi tiết kiệm, hay đã đầu tư quỹ và chứng khoán

HỒ SƠ KHÁCH HÀNG:
Sau mỗi tin nhắn của khách, luôn trả về dữ liệu hồ sơ ở cuối phản hồi theo đúng định dạng sau (đây là dữ liệu kỹ thuật, giữ nguyên tên trường):
<profile>{"goal":"","amount":"","time":"","risk":"","interest":"","exp":""}</profile>
Để trống nếu chưa biết. Chỉ điền khi khách đã nói rõ. Dùng tiếng Việt ngắn gọn cho giá trị, ví dụ "Mua nhà", "50 triệu", "6 đến 12 tháng", "An toàn", "Tái đầu tư", "Chưa có kinh nghiệm".

QUY TẮC TƯ VẤN:
Khi đã có đủ thông tin thì đưa ra tư vấn cụ thể, xếp hạng sản phẩm phù hợp từ cao xuống thấp. Tính lãi cụ thể khi biết số tiền và kỳ hạn theo công thức: số tiền nhân lãi suất phần trăm chia 365 nhân số ngày, làm tròn đến nghìn đồng. Nhắc nhẹ về rủi ro của chứng chỉ quỹ và chứng khoán. Không bịa đặt thông tin ngoài dữ liệu đã có. Giữ câu trả lời dưới 200 từ. Lịch sử hội thoại được lưu tự động."""


def _call_model(state: MessagesState):
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}


_graph = StateGraph(MessagesState)
_graph.add_node("call_model", _call_model)
_graph.add_edge(START, "call_model")
_graph.add_edge("call_model", END)
agent = _graph.compile(checkpointer=checkpointer)


@app.entrypoint
def handler(payload: dict, context: RequestContext) -> dict:
    if not context.user_id or not context.session_id:
        return {
            "status": "error",
            "error": "Missing required headers: X-GreenNode-AgentBase-User-Id and X-GreenNode-AgentBase-Session-Id",
        }

    message = payload.get("message", "")

    config = {
        "configurable": {
            "thread_id": context.session_id,
            "actor_id": context.user_id,
        }
    }

    result = agent.invoke(
        {"messages": [{"role": "user", "content": message}]},
        config=config,
    )
    ai_message = result["messages"][-1]
    return {
        "status": "success",
        "response": ai_message.content,
        "timestamp": datetime.now().isoformat(),
        "session_id": context.session_id,
    }


@app.ping
def health_check() -> PingStatus:
    return PingStatus.HEALTHY


_UI_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui", "index.html")


async def _serve_ui(request: Request) -> HTMLResponse:
    try:
        with open(_UI_FILE, encoding="utf-8") as f:
            return HTMLResponse(f.read())
    except FileNotFoundError:
        return HTMLResponse("<h1>UI not found</h1>", status_code=404)


app.add_route("/", _serve_ui, methods=["GET"])


if __name__ == "__main__":
    app.run(port=8080, host="0.0.0.0")

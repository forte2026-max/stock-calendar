import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
import FinanceDataReader as fdr
import yfinance as yf

STOCKS = [
    {"id": "gst", "name": "GST", "code": "083450", "market": "KRW", "type": "SWING", "sector": "반도체 스크러버·칠러", "color": "#2563eb", "e1": 0.97, "e2": 0.93, "target": 1.12, "stop": 0.92, "plan": ["buy", "hold", "hold", "hold", "sell"], "labels": ["매수", "보유", "보유", "보유", "매도·점검"], "memo": "연말 양도세 회피 눌림목 진입 → 4Q 실적 발표 시점 분할 차익 실현"},
    {"id": "ls", "name": "LS일렉트릭", "code": "010120", "market": "KRW", "type": "SWING", "sector": "AI 데이터센터 전력·배전", "color": "#059669", "e1": 0.97, "e2": 0.93, "target": 1.12, "stop": 0.92, "plan": ["buy", "hold", "hold", "sell", "wait"], "labels": ["매수", "보유", "보유", "1차매도", "청산"], "memo": "연말 눌림목 진입 → CES 2027 이후 헤드라인 노출 시 +12~15% 분할 매도"},
    {"id": "hanwha", "name": "한화에어로", "code": "012450", "market": "KRW", "type": "SWING", "sector": "우주·방산 수출", "color": "#ea580c", "e1": 0.95, "e2": 0.90, "target": 1.15, "stop": 0.91, "plan": ["wait", "buy", "hold", "hold", "sell"], "labels": ["대기", "매수", "보유", "보유", "매도·점검"], "memo": "정상회담 뉴스 직후 차익 매물 소화(20일선 부근) 확인 후 접근 → 연간 수주 가이던스 점검"},
    {"id": "avgo", "name": "브로드컴", "code": "AVGO", "market": "USD", "type": "LONG", "sector": "AI 네트워크·커스텀 칩", "color": "#7c3aed", "e1": 0.96, "e2": 0.91, "target": 1.20, "stop": 0.90, "plan": ["wait", "wait", "buy", "hold", "sell"], "labels": ["대기", "대기", "매수", "보유", "CAPEX점검"], "memo": "나스닥 조정 시 장기 계좌 분할 매수 → 1월 말 빅테크 2027년 AI 설비투자 가이던스 확인"},
    {"id": "panw", "name": "팔로알토", "code": "PANW", "market": "USD", "type": "LONG", "sector": "엔터프라이즈 보안·PQC", "color": "#dc2626", "e1": 0.96, "e2": 0.91, "target": 1.20, "stop": 0.90, "plan": ["wait", "wait", "buy", "hold", "hold"], "labels": ["대기", "대기", "매수", "보유", "장기보유"], "memo": "글로벌 보안 플랫폼 통합 록인 효과 기반 장기 적립식 보유"},
    {"id": "robotis", "name": "로보티즈", "code": "108490", "market": "KRW", "type": "LONG", "sector": "휴머노이드 로봇 병목", "color": "#ca8a04", "e1": 0.96, "e2": 0.91, "target": 1.18, "stop": 0.91, "plan": ["buy", "hold", "hold", "hold", "sell"], "labels": ["매수", "보유", "보유", "보유", "실적점검"], "memo": "빅테크 휴머노이드 양산 시 공급 병목 액추에이터 장기 성장"},
    {"id": "sphere", "name": "스피어", "code": "347700", "market": "KRW", "type": "LONG", "sector": "우주 발사체 특수소재", "color": "#92400e", "e1": 0.96, "e2": 0.92, "target": 1.18, "stop": 0.91, "plan": ["wait", "wait", "buy", "hold", "hold"], "labels": ["관망", "관망", "매수", "보유", "장기보유"], "memo": "발사체 장기 공급 계약 기반 물량 확대 모멘텀 추적"},
    {"id": "adtech", "name": "에이디테크", "code": "200710", "market": "KRW", "type": "LONG", "sector": "시스템반도체 디자인하우스", "color": "#0284c7", "e1": 0.96, "e2": 0.91, "target": 1.15, "stop": 0.91, "plan": ["buy", "hold", "hold", "hold", "sell"], "labels": ["매수", "보유", "보유", "보유", "수주점검"], "memo": "선단 공정 AI 칩·ASIC 양산 고객사 확대에 따른 실적 점프"},
    {"id": "seers", "name": "씨어스", "code": "458870", "market": "KRW", "type": "LONG", "sector": "디지털 헬스·원격모니터링", "color": "#16a34a", "e1": 0.96, "e2": 0.91, "target": 1.15, "stop": 0.91, "plan": ["wait", "wait", "buy", "hold", "sell"], "labels": ["관망", "관망", "매수", "보유", "보급점검"], "memo": "스마트 병동 초기 침투율 시장 내 흑자 기반 장기 성장"},
]

def fmt_price(price, market):
    if market == "USD":
        return f"${price:.2f}"
    return f"{int(round(price)):,}원"

def fetch_price_and_return(stock):
    end = datetime.now()
    start = end - timedelta(days=45)
    try:
        if stock["market"] == "KRW":
            df = fdr.DataReader(stock["code"], start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d"))
            closes = df["Close"].dropna()
        else:
            ticker = yf.Ticker(stock["code"])
            df = ticker.history(period="2mo")
            closes = df["Close"].dropna()

        if len(closes) < 2:
            return None, None

        latest = float(closes.iloc[-1])
        idx_1m = max(0, len(closes) - 21)
        prev_1m = float(closes.iloc[idx_1m])
        ret_1m = round(((latest - prev_1m) / prev_1m) * 100, 2)
        return latest, ret_1m
    except Exception as e:
        print(f"[WARN] {stock['name']} 조회 실패: {e}")
        return None, None

def send_telegram(message):
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        print("[INFO] TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID 미설정으로 알림을 건너뜁니다.")
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": "true",
    }).encode("utf-8")
    try:
        req = urllib.request.Request(url, data=data, method="POST")
        with urllib.request.urlopen(req, timeout=15) as resp:
            print(f"[INFO] 텔레그램 발송 완료 (status={resp.status})")
    except Exception as e:
        print(f"[WARN] 텔레그램 발송 실패: {e}")

def main():
    kst = timezone(timedelta(hours=9))
    now_kst = datetime.now(kst)
    now_str = now_kst.strftime("%Y-%m-%d %H:%M KST")
    session_label = "미국장 마감 기준" if now_kst.hour < 12 else "국내장 마감 기준"

    output_stocks = []
    alerts = []

    for s in STOCKS:
        price, ret_1m = fetch_price_and_return(s)
        item = dict(s)
        base_price = round(price, 2) if (price and s["market"] == "USD") else (int(round(price)) if price else 0)
        overheat = bool(ret_1m is not None and ret_1m >= 30.0)
        item["basePrice"] = base_price
        item["return1m"] = ret_1m
        item["overheat"] = overheat
        item["signal"] = "과열" if overheat else ""

        if price is not None:
            b1 = price * s["e1"]
            b2 = price * s["e2"]
            avg = (b1 + b2) / 2
            target = avg * s["target"]
            stop = avg * s["stop"]
            if overheat:
                alerts.append(f"⚠️ <b>{s['name']} ({s['code']})</b> 과열 ({ret_1m:+.1f}%) → 매수 보류·관망 전환")
            else:
                alerts.append(
                    f"• <b>{s['name']}</b>: 현재 {fmt_price(price, s['market'])} ({ret_1m:+.1f}%) | "
                    f"매수1 {fmt_price(b1, s['market'])} / 목표 {fmt_price(target, s['market'])} / 손절 {fmt_price(stop, s['market'])}"
                )
        output_stocks.append(item)

    payload = {
        "updatedAt": f"{now_str} ({session_label})",
        "stocks": output_stocks,
    }
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"data.json 업데이트 완료 ({len(output_stocks)}개 종목, {session_label})")

    if alerts:
        msg = f"<b>📅 1개월 선행 투자 리포트 [{session_label}]</b>\n{now_str}\n\n" + "\n".join(alerts)
        msg += "\n\n<i>※ 원칙: 현금 30%+ 유지 / 손절선 이탈 시 기계적 정리 / 세금·수수료·환율 별도 확인</i>"
        send_telegram(msg)

if __name__ == "__main__":
    main()

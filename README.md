# 1개월 선행 투자 캘린더 v3.1 (국내·미국 2회 자동 갱신 + 텔레그램 채널 알림)

## 폴더 구성
- `index.html`: 스마트폰용 PWA 캘린더 앱 화면 (`data.json` 자동 로드, 세금·환율 안내 반영)
- `update_stocks.py`: 국내(`FinanceDataReader`) · 미국(`yfinance`) 주가·1개월 상승률 수집 → `data.json` 생성 + 텔레그램 리포트 발송
- `.github/workflows/update.yml`: 평일 **07:30 KST(미국장 마감 후)** 및 **16:30 KST(국내장 마감 후)** 자동 실행 스케줄러
- `requirements.txt`: 파이썬 필수 패키지

## GitHub Pages 배포 + 텔레그램 알림 설정
1. GitHub 저장소(Public)에 모든 파일을 업로드합니다.
   - 텔레그램 토큰은 **절대 코드나 `data.json`에 직접 적지 마세요.**
2. **Settings → Pages**에서 Source를 `Deploy from a branch`, `main / (root)`로 저장합니다.
3. **Settings → Secrets and variables → Actions → New repository secret**에서 아래 2개를 추가합니다:
   - `TELEGRAM_BOT_TOKEN`: @BotFather에서 발급받은 봇 토큰
   - `TELEGRAM_CHAT_ID`: 텔레그램 채널 ID (`-100...`) 또는 개인 Chat ID
4. **Actions → Update Stock Calendar Data → Run workflow**를 눌러 동작을 확인합니다.

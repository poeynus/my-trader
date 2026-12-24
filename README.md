# my-trader

한국투자증권 실전 Open API를 이용한 국내주식·미국주식 거래 CLI입니다. 키를 코드나 Git에 저장하지 않습니다.

전체 자동매매 흐름과 운영 방법은 [자동매매 운영 가이드](docs/AUTOMATION.md)를 참고하세요.

## 지원 기능

- 국내(KRX), 미국(NASDAQ/NYSE/AMEX) 현재가 조회
- 국내·미국 계좌 잔고 조회
- 국내 시장가/지정가 및 미국 지정가 매수·매도
- 국내·미국 미체결 주문 전량 취소
- 주문 확인 플래그, 주문금액 한도, 실전 주문 이중 잠금
- 접근 토큰 로컬 캐시(파일 권한 `0600`)
- 이동평균 진입과 익절·손절 자동매매(dry-run 기본)

미국주식 주문은 우선 지정가만 지원합니다.

## 설정

Python 3.9 이상만 있으면 외부 패키지 없이 실행됩니다.

인증과 계좌 설정은 로컬 환경에서 별도로 관리합니다. 조회만 할 때는 실전 주문 잠금을 유지하세요.

```bash
python3 main.py config-check
```

## 사용법

```bash
# 현재가
python3 main.py quote kr 005930
python3 main.py quote us AAPL --exchange NASDAQ

# 잔고
python3 main.py balance kr
python3 main.py balance us
```

## 실전 주문 잠금

실전 주문과 취소에는 별도의 실전 주문 잠금 해제와 각 명령의 명시적 확인이 필요합니다. 처음에는 작은 주문 한도로 시작하세요.

## 테스트

```bash
python3 -m unittest discover -s tests
```

[개발 기록 · Velog](https://velog.io/@poeynus)

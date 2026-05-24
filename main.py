"""
키움증권 REST API 샘플 (https://openapi.kiwoom.com/guide/index)

- 운영 도메인  : https://api.kiwoom.com
- 모의투자 도메인: https://mockapi.kiwoom.com  (KRX만 지원)

크게 두 가지 흐름을 보여준다.
  1) /oauth2/token 으로 access token 발급
  2) 발급된 token을 Authorization 헤더에 담아 거래용 API 호출
     (예시: ka10001 주식기본정보요청)
"""

import json
import sys

import requests

try:
    from config import APP_KEY, SEC_KEY, ACCESS_TOKEN
except ImportError:
    sys.exit(
        "config.py 파일이 없다. config.example.py 를 복사해서 config.py 를 만들고 "
        "APP_KEY / SEC_KEY 를 채워라."
    )


# ---------------------------------------------------------------------------
# TR 메타 정보 / 필드 한글 라벨
# ---------------------------------------------------------------------------

# 호출 가능한 TR 정보 (api-id → 메타데이터)
TR_REGISTRY = {
    "ka10001": {
        "name": "주식기본정보요청",
        "path": "/api/dostk/stkinfo",
        "category": "국내주식 > 종목정보",
    },
}

# ka10001 응답 필드 한글 라벨
KA10001_LABELS = {
    "stk_cd": "종목코드",
    "stk_nm": "종목명",
    "setl_mm": "결산월",
    "fav": "액면가",
    "cap": "자본금",
    "flo_stk": "유통주식",
    "crd_rt": "신용비율",
    "oyr_hgst": "연중최고",
    "oyr_lwst": "연중최저",
    "mac": "시가총액",
    "mac_wght": "시가총액비중",
    "for_exh_rt": "외인소진률",
    "repl_pric": "대용가",
    "per": "PER",
    "eps": "EPS",
    "roe": "ROE",
    "pbr": "PBR",
    "ev": "EV",
    "bps": "BPS",
    "sale_amt": "매출액",
    "bus_pro": "영업이익",
    "cup_nga": "당기순이익",
    "250hgst": "250최고",
    "250lwst": "250최저",
    "open_pric": "시가",
    "high_pric": "고가",
    "low_pric": "저가",
    "upl_pric": "상한가",
    "lst_pric": "하한가",
    "base_pric": "기준가",
    "exp_cntr_pric": "예상체결가",
    "exp_cntr_qty": "예상체결수량",
    "250hgst_pric_dt": "250최고가일",
    "250hgst_pric_pre_rt": "250최고가대비율",
    "250lwst_pric_dt": "250최저가일",
    "250lwst_pric_pre_rt": "250최저가대비율",
    "cur_prc": "현재가",
    "pre_sig": "대비기호",
    "pred_pre": "전일대비",
    "flu_rt": "등락율",
    "trde_qty": "거래량",
    "trde_pre": "거래대비",
    "fav_unit": "액면가단위",
    "dstr_stk": "유통주식수",
    "dstr_rt": "유통비율",
    "return_code": "응답코드",
    "return_msg": "응답메시지",
}

# api-id → 응답 필드 라벨 매핑
RESPONSE_LABELS = {
    "ka10001": KA10001_LABELS,
}


def print_tr_result(api_id: str, result: dict, request_body: dict | None = None) -> None:
    """호출한 TR 정보 + 응답을 한글 라벨과 함께 보기 좋게 출력한다."""
    meta = TR_REGISTRY.get(api_id, {})
    labels = RESPONSE_LABELS.get(api_id, {})

    print("=" * 70)
    print(f"[API 호출] {api_id}  {meta.get('name', '')}")
    print(f"  분류  : {meta.get('category', '')}")
    print(f"  엔드포인트: POST {HOST}{meta.get('path', '')}")
    if request_body is not None:
        print(f"  요청 body : {json.dumps(request_body, ensure_ascii=False)}")
    print("-" * 70)
    print("[응답]")

    key_width = max((len(k) for k in result.keys()), default=0)
    label_width = max((len(labels.get(k, "")) for k in result.keys()), default=0)
    for k, v in result.items():
        kor = labels.get(k, "")
        print(f"  {k.ljust(key_width)}  ({kor.ljust(label_width)}) : {v}")
    print("=" * 70)


# ---------------------------------------------------------------------------
# 환경 설정
# ---------------------------------------------------------------------------

# 운영 / 모의투자 호스트
HOST_REAL = "https://api.kiwoom.com"
# HOST_MOCK = "https://mockapi.kiwoom.com"

# TODO: 운영(HOST_REAL) 또는 모의투자(HOST_MOCK) 중 사용할 호스트를 지정
HOST = HOST_REAL

# APP_KEY, SEC_KEY, ACCESS_TOKEN 은 config.py 에서 import 한다. (git 미포함)


# ---------------------------------------------------------------------------
# 1) 접근토큰 발급  (POST /oauth2/token)
# ---------------------------------------------------------------------------

def issue_access_token(app_key: str, sec_key: str, host: str = HOST) -> dict:
    """
    appkey / secretkey 로 access token 을 발급받는다.

    응답 예시:
        {
            "expires_dt": "20260524235959",
            "token_type": "bearer",
            "token": "WQJCwyqInphKnR3bSRtB9NE1lI...",
            "return_code": 0,
            "return_msg": "정상적으로 처리되었습니다"
        }
    """
    url = f"{host}/oauth2/token"
    headers = {"Content-Type": "application/json;charset=UTF-8"}
    body = {
        "grant_type": "client_credentials",
        "appkey": app_key,
        "secretkey": sec_key,
    }

    res = requests.post(url, headers=headers, json=body, timeout=10)
    res.raise_for_status()
    return res.json()


# ---------------------------------------------------------------------------
# 2) 공통 호출기  (대부분의 거래/시세 API 는 POST + JSON body)
# ---------------------------------------------------------------------------

def call_api(
    path: str,
    api_id: str,
    body: dict,
    access_token: str,
    host: str = HOST,
    cont_yn: str = "N",
    next_key: str = "",
) -> dict:
    """
    키움 REST API 공통 호출 함수.

    :param path:         예) "/api/dostk/stkinfo"
    :param api_id:       예) "ka10001"   (TR 코드, api-id 헤더에 들어감)
    :param body:         요청 바디 (dict → JSON)
    :param access_token: issue_access_token() 으로 받은 token
    :param cont_yn:      연속조회 여부 ("Y"/"N")
    :param next_key:     연속조회 키 (있을 때만)
    """
    url = f"{host}{path}"
    headers = {
        "Content-Type": "application/json;charset=UTF-8",
        "authorization": f"Bearer {access_token}",
        "cont-yn": cont_yn,
        "next-key": next_key,
        "api-id": api_id,
    }

    res = requests.post(url, headers=headers, json=body, timeout=10)
    res.raise_for_status()
    return res.json()


# ---------------------------------------------------------------------------
# 3) 사용 예시 - ka10001 주식기본정보요청
# ---------------------------------------------------------------------------

def fn_ka10001(stock_code: str, access_token: str) -> dict:
    """
    주식기본정보요청 (ka10001)

    :param stock_code: 종목코드 (예: "005930" 삼성전자)
    """
    return call_api(
        path="/api/dostk/stkinfo",
        api_id="ka10001",
        body={"stk_cd": stock_code},
        access_token=access_token,
    )


# ---------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------

def main() -> None:
    global ACCESS_TOKEN

    # 1) 토큰이 비어 있으면 발급
    if not ACCESS_TOKEN:
        if not APP_KEY or not SEC_KEY:
            raise RuntimeError(
                "APP_KEY / SEC_KEY 또는 ACCESS_TOKEN 중 하나는 채워야 한다."
            )
        token_res = issue_access_token(APP_KEY, SEC_KEY)
        print("[token]", json.dumps(token_res, ensure_ascii=False, indent=2))
        ACCESS_TOKEN = token_res["token"]

    # 2) 샘플: 삼성전자(005930) 주식기본정보 조회
    stk_cd = "005930"
    result = fn_ka10001(stk_cd, ACCESS_TOKEN)
    print_tr_result("ka10001", result, request_body={"stk_cd": stk_cd})


if __name__ == "__main__":
    main()

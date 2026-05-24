"""
config.py 템플릿 파일.

사용법:
  1) 이 파일을 복사해서 같은 디렉터리에 `config.py`로 저장한다.
  2) config.py 에 실제 발급받은 APP_KEY / SEC_KEY 값을 채운다.
  3) config.py 는 .gitignore 에 의해 git에 올라가지 않는다.
"""

# 키움 OpenAPI 개발자센터에서 발급받은 앱키 / 시크릿키
APP_KEY = "여기에_발급받은_APP_KEY_입력"
SEC_KEY = "여기에_발급받은_SEC_KEY_입력"

# 직접 access token을 넣고 싶을 때 사용. 비워두면 main()에서 자동 발급.
ACCESS_TOKEN = ""

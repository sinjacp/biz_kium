import asyncio
import websockets
import json

async def receive_crypto_price():
    # 1. 실시간 비트코인 가격을 던져주는 공개 웹소켓 주소
    url = "wss://stream.binance.com:9443/ws/btcusdt@ticker"
    
    # 2. 서버와 연결을 맺습니다. (전화 통화 시작!)
    async with websockets.connect(url) as websocket:
        print("연결 성공! 실시간 비트코인 가격을 계속 받아옵니다...\n")
        
        # 3. 핵심: 무한 루프를 돌며 통로를 감시합니다.
        # 서버가 데이터를 새로 보낼 때마다 await가 풀리면서 받아옵니다.
        while True:
            data = await websocket.recv() 
            result = json.loads(data)
            
            # 현재 가격(c)을 출력
            print(f"현재 BTC 가격: {result['c']} USD")

# 비동기 함수 실행
asyncio.run(receive_crypto_price())
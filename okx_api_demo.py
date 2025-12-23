import urllib.request
import urllib.parse
import json
import time
import hmac
import hashlib
import base64

class OKXAPI:
    def __init__(self, api_key='', secret_key='', passphrase='', base_url='https://www.okx.com'):
        self.api_key = api_key
        self.secret_key = secret_key
        self.passphrase = passphrase
        self.base_url = base_url
    
    def _sign(self, timestamp, method, request_path, body=''):
        if not body:
            body = ''
        else:
            body = json.dumps(body, separators=(',', ':'))
        
        message = timestamp + method + request_path + body
        mac = hmac.new(bytes(self.secret_key, encoding='utf-8'), bytes(message, encoding='utf-8'), digestmod=hashlib.sha256)
        d = mac.digest()
        return base64.b64encode(d).decode('utf-8')
    
    def get(self, request_path, params=None):
        return self._request('GET', request_path, params=params)
    
    def post(self, request_path, data=None):
        return self._request('POST', request_path, data=data)
    
    def _request(self, method, request_path, params=None, data=None):
        timestamp = str(int(time.time() * 1000))
        
        # 处理GET请求的参数
        if method == 'GET' and params:
            request_path += '?' + urllib.parse.urlencode(params)
        
        # 准备请求头
        headers = {
            'OK-ACCESS-KEY': self.api_key,
            'OK-ACCESS-SIGN': self._sign(timestamp, method, request_path, data),
            'OK-ACCESS-TIMESTAMP': timestamp,
            'OK-ACCESS-PASSPHRASE': self.passphrase,
            'Content-Type': 'application/json'
        }
        
        url = self.base_url + request_path
        
        try:
            # 准备请求数据
            if method == 'POST' and data:
                data_str = json.dumps(data, separators=(',', ':')).encode('utf-8')
                req = urllib.request.Request(url, data=data_str, headers=headers, method=method)
            else:
                req = urllib.request.Request(url, headers=headers, method=method)
            
            # 发送请求
            with urllib.request.urlopen(req, timeout=10) as response:
                response_data = response.read().decode('utf-8')
                return json.loads(response_data)
        except urllib.error.URLError as e:
            if hasattr(e, 'read'):
                error_data = e.read().decode('utf-8')
                try:
                    return json.loads(error_data)
                except:
                    return {'error': error_data}
            else:
                return {'error': str(e)}
        except Exception as e:
            return {'error': str(e)}

def main():
    # 实例化OKXAPI类
    # 注意：这里需要替换为您自己的API密钥
    okx_api = OKXAPI(
        api_key='',
        secret_key='',
        passphrase=''  # 修改成自己的密码
    )
    
    print("=== OKX API Demo ===")
    
    # 1. 调用公共API：获取现货行情
    print("\n1. 获取现货行情 (BTC-USDT):")
    result = okx_api.get('/api/v5/market/ticker', params={'instId': 'BTC-USDT'})
    print(json.dumps(result, indent=2))
    
    # 2. 调用公共API：获取K线数据
    print("\n2. 获取K线数据 (BTC-USDT, 1小时):")
    result = okx_api.get('/api/v5/market/candles', params={'instId': 'BTC-USDT', 'bar': '1H', 'limit': '10'})
    print(json.dumps(result, indent=2))
    
    # 3. 调用公共API：获取交易对信息
    print("\n3. 获取交易对信息 (BTC-USDT):")
    result = okx_api.get('/api/v5/public/instruments', params={'instType': 'SPOT', 'instId': 'BTC-USDT'})
    print(json.dumps(result, indent=2))
    
    # 4. 调用公共API：获取深度数据
    print("\n4. 获取深度数据 (BTC-USDT):")
    result = okx_api.get('/api/v5/market/books', params={'instId': 'BTC-USDT', 'sz': '5'})
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()

from os import environ
from dotenv import load_dotenv
from requests import Session
from requests.models import Request, Response, PreparedRequest
from hmac import new
from hashlib import sha256
from urllib import parse
from pandas import DataFrame, to_datetime


class BingXAPI:
    API_URL = "https://open-api.bingx.com"

    def __init__(self, api_key: str, secret_key: str):
        load_dotenv(".env")

        self.__api_key: str = api_key
        self.__secret: str = secret_key
        self.session = Session()

    def get_timestamp(self) -> float:
        response = self.create_request("GET", "/openApi/swap/v2/server/time").json()

        print("RESP", response)
        if response.get("msg"):
            raise Exception(f"Can't get server time! {response}")

        return response["data"]["serverTime"]

    def get_signature(self, params: str) -> str:
        return new(self.__secret.encode(), params.encode(), digestmod=sha256).hexdigest()

    def create_request(self, request_type: str, api_path: str, params: None | dict = None) -> Response:
        if params is None:
            params = {}

        headers = {
            "X-BX-APIKEY": self.__api_key
        }

        params = parse.urlencode(params)
        params += "&signature=" + self.get_signature(params)

        return self.session.request(
            method=request_type, url=self.API_URL + api_path, params=params, headers=headers
        )

    def get_klines(self, symbol: str, timeframe: str, limit: int | None = None,
                   start: int | None = None, end: int | None = None) -> DataFrame:
        params = {
            "symbol": symbol,
            "interval": timeframe,
            "timestamp": self.get_timestamp()
        }

        if limit is not None:
            params["limit"] = limit
        elif start is not None and end is not None:
            params["startTime"] = start
            params["endTime"] = end

        response = self.create_request("GET", "/openApi/swap/v3/quote/klines", params).json()

        if response["msg"]:
            raise Exception(f"Error fetching klines: {params} + {response}")

        klines = DataFrame(response["data"])
        klines["close"] = klines["close"].astype(float)
        klines["open"] = klines["open"].astype(float)
        klines["high"] = klines["high"].astype(float)
        klines["low"] = klines["low"].astype(float)
        klines["volume"] = klines["volume"].astype(float)

        klines["time"] = to_datetime(klines["time"], unit="ms")
        klines = klines.set_index("time")

        klines = klines.sort_index(ascending=True)
        return klines

    def get_all_symbols(self) -> list[str]:
        params = {
            "timestamp": self.get_timestamp()
        }

        response = self.create_request("GET", "/openApi/swap/v2/quote/ticker", params).json()

        if response["msg"]:
            raise Exception(f"Error fetching symbols: {params} + {response}")

        return [symbol_data["symbol"] for symbol_data in response["data"]]


if __name__ == '__main__':
    bing = BingXAPI()
    print(bing.get_klines("BTC-USDT", "1h", 1))

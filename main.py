import os
import time
import MetaTrader5 as mt5
import pandas as pd

LOGIN = int(os.getenv("MT5_LOGIN", "0"))
PASSWORD = os.getenv("MT5_PASSWORD", "")
SERVER = os.getenv("MT5_SERVER", "")
SYMBOL = "BTCUSD"
LOT = 0.01
EMA_PERIOD = 30

def close_all():
    positions = mt5.positions_get(symbol=SYMBOL)
    if positions is None:
        return
    for pos in positions:
        tick = mt5.symbol_info_tick(SYMBOL)
        price = tick.bid if pos.type == mt5.POSITION_TYPE_BUY else tick.ask
        order_type = mt5.ORDER_TYPE_SELL if pos.type == mt5.POSITION_TYPE_BUY else mt5.ORDER_TYPE_BUY
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": SYMBOL,
            "volume": pos.volume,
            "type": order_type,
            "position": pos.ticket,
            "price": price,
            "deviation": 50,
            "magic": 123456,
            "comment": "close candle",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        mt5.order_send(request)

def open_trade(signal):
    tick = mt5.symbol_info_tick(SYMBOL)
    price = tick.ask if signal == "BUY" else tick.bid
    order_type = mt5.ORDER_TYPE_BUY if signal == "BUY" else mt5.ORDER_TYPE_SELL
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": SYMBOL,
        "volume": LOT,
        "type": order_type,
        "price": price,
        "deviation": 50,
        "magic": 123456,
        "comment": "alpha 1min candle",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }
    mt5.order_send(request)

def main():
    if not mt5.initialize(login=LOGIN, password=PASSWORD, server=SERVER):
        print("MT5 init failed")
        return
    mt5.symbol_select(SYMBOL, True)
    print("Bot BTCUSD 1min candle EMA30 started")
    last_candle_time = 0
    while True:
        rates = mt5.copy_rates_from_pos(SYMBOL, mt5.TIMEFRAME_M1, 0, 50)
        df = pd.DataFrame(rates)
        df["ema"] = df["close"].ewm(span=EMA_PERIOD).mean()
        current_candle_time = int(df.iloc[-1]["time"])
        current_price = df.iloc[-1]["close"]
        current_ema = df.iloc[-1]["ema"]

        if current_price > current_ema:
            print("BUY signal")
            open_trade("buy")
        elif current_price < current_ema:
            print("SELL signal")
            open_trade("sell")

        last_candle_time = current_candle_time
        time.sleep(60)
if __name__ == "__main__":
    main()

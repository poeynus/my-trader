import tempfile
import unittest
from unittest.mock import Mock
from pathlib import Path

from trader.client import SafetyError
from trader.execution import ExecutionManager
from trader.strategy import StrategyConfig, SymbolConfig


class NoFundsClient:
    def domestic_open_orders(self):
        return []

    def domestic_balance(self):
        return {"positions": []}

    def domestic_buying_power(self, symbol, price):
        return {"nrcvb_buy_qty": "0"}

    def domestic_order(self, *args, **kwargs):
        raise AssertionError("주문 API가 호출되면 안 됩니다")


class FullExposureClient(NoFundsClient):
    def domestic_balance(self):
        return {"positions": [{"hldg_qty": "2", "pchs_avg_pric": "100000"}]}

    def domestic_buying_power(self, symbol, price):
        raise AssertionError("동시 투자 한도 초과 시 주문가능금액 API가 호출되면 안 됩니다")


class ExecutionTests(unittest.TestCase):
    def test_active_exposure_blocks_buy_until_position_is_sold(self):
        config = StrategyConfig.load(Path("strategy.json"))
        with tempfile.TemporaryDirectory() as directory:
            manager = ExecutionManager(FullExposureClient(), config, Path(directory) / "state.json")
            with self.assertRaisesRegex(SafetyError, "동시 투자 한도"):
                manager.execute_buy(SymbolConfig("kr", "005930", "NASDAQ", 60000), 1, 50000, True)

    def test_zero_buying_power_blocks_before_order(self):
        config = StrategyConfig.load(Path("strategy.json"))
        with tempfile.TemporaryDirectory() as directory:
            manager = ExecutionManager(NoFundsClient(), config, Path(directory) / "state.json")
            with self.assertRaises(SafetyError):
                manager.execute_buy(SymbolConfig("kr", "005930", "NASDAQ", 500000), 1, 100000, True)

    def test_pending_order_blocks_new_buy(self):
        config = StrategyConfig.load(Path("strategy.json"))
        client = NoFundsClient()
        client.domestic_open_orders = Mock(return_value=[{"odno": "pending"}])
        with tempfile.TemporaryDirectory() as directory:
            manager = ExecutionManager(client, config, Path(directory) / "state.json")
            with self.assertRaisesRegex(SafetyError, "미체결"):
                manager.execute_buy(SymbolConfig("kr", "005930", "NASDAQ", 300000), 1, 10000, True)

    def test_buy_retry_never_exceeds_initial_limit(self):
        config = StrategyConfig.load(Path("strategy.json"))
        client = Mock()
        client.domestic_order.return_value = {"output": {"ODNO": "123"}}
        client.domestic_quote.return_value = {"stck_prpr": "12000"}
        with tempfile.TemporaryDirectory() as directory:
            manager = ExecutionManager(client, config, Path(directory) / "state.json")
            manager._wait = Mock(side_effect=[{"filled": 0, "average_price": 0}, {"filled": 1, "average_price": 10000}])
            manager._cancel_open = Mock()
            manager._submit_and_track(SymbolConfig("kr", "005930", "NASDAQ", 300000), "buy", 1, 10000, True)
            self.assertEqual(client.domestic_order.call_args_list[1].args[3], 10000)


if __name__ == "__main__":
    unittest.main()

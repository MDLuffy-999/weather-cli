import unittest
from weathercli.decorators import count_calls, log_calls, retry
class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def f():
            return 1
        f()
        f()
        self.assertEqual(f.call_count, 2)
    def test_log_calls_keeps_name_and_result(self):
        @log_calls
        def add(a, b):
            return a + b
        self.assertEqual(add(1, 2), 3)
        self.assertEqual(add.__name__, "add")
    def test_log_calls_writes_debug(self):
        @log_calls
        def add(a, b):
            return a + b
        with self.assertLogs("weathercli.decorators.tools", level="DEBUG") as captured:
            add(1, 2)
        self.assertEqual(len(captured.records), 2)
    def test_retry_succeeds(self):
        calls=[]
        @retry(times=3)
        def flaky():
            calls.append(1)
            if len(calls)<3:
                raise RuntimeError("fail")
            return "ok"
        self.assertEqual(flaky(), "ok")
    def test_retry_raises_last_error(self):
        @retry(times=2)
        def bad():
            raise RuntimeError("x")
        with self.assertRaises(RuntimeError):
            bad()
import importlib.util
import pathlib
import threading
import time
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "app" / "services" / "task_serial_executor.py"
spec = importlib.util.spec_from_file_location("task_serial_executor", MODULE_PATH)
if spec is None or spec.loader is None:
    raise ImportError("task_serial_executor module spec not found")
task_serial_executor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(task_serial_executor)
ConcurrentTaskExecutor = task_serial_executor.ConcurrentTaskExecutor
SerialTaskExecutor = task_serial_executor.SerialTaskExecutor


class TestConcurrentTaskExecutor(unittest.TestCase):
    def test_backward_compatible_alias(self):
        self.assertIs(SerialTaskExecutor, ConcurrentTaskExecutor)

    def test_run_returns_result_and_propagates_exception(self):
        executor = ConcurrentTaskExecutor(max_workers=2)
        try:
            self.assertEqual(executor.run(lambda x: x + 1, 41), 42)
            with self.assertRaises(ValueError):
                executor.run(self._raise_value_error)
        finally:
            executor.shutdown()

    @staticmethod
    def _raise_value_error():
        raise ValueError("boom")

    def test_concurrency_is_bounded_by_max_workers(self):
        executor = ConcurrentTaskExecutor(max_workers=1)
        state_lock = threading.Lock()
        state = {"active": 0, "peak_active": 0}

        def critical_work():
            with state_lock:
                state["active"] += 1
                state["peak_active"] = max(state["peak_active"], state["active"])
            time.sleep(0.05)
            with state_lock:
                state["active"] -= 1

        try:
            threads = [threading.Thread(target=lambda: executor.run(critical_work)) for _ in range(2)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        finally:
            executor.shutdown()

        self.assertEqual(state["peak_active"], 1)


if __name__ == "__main__":
    unittest.main()

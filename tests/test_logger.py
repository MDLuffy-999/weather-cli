import logging
import tempfile
import unittest
from pathlib import Path
from weathercli.logger import LOGGER_NAME, setup_logging
def close_handlers(logger: logging.Logger) -> None:
    """Закрывает и снимает обработчики, чтобы другие тесты не писали в удалённый файл."""
    for handler in list(logger.handlers):
        handler.close()
        logger.removeHandler(handler)
    logger.propagate = True
class TestSetupLogging(unittest.TestCase):
    def tearDown(self):
        close_handlers(logging.getLogger(LOGGER_NAME))
    def test_file_gets_debug_and_console_is_info(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "app.log"
            logger = setup_logging(log_file, verbose=False)
            logger.debug("секрет")
            self.assertEqual(logger.handlers[0].level, logging.INFO)
            close_handlers(logger)
            self.assertIn("секрет", log_file.read_text(encoding="utf-8"))
    def test_verbose_sets_console_debug(self):
        with tempfile.TemporaryDirectory() as tmp:
            logger = setup_logging(Path(tmp) / "app.log", verbose=True)
            self.assertEqual(logger.handlers[0].level, logging.DEBUG)
            close_handlers(logger)
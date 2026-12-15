import unittest
from unittest.mock import Mock, patch

from openai import APITimeoutError

from src.llm_connector import LLMConnector, ProviderConfig


class RequestPacingTests(unittest.TestCase):
    def test_chat_and_raw_share_quota_across_key_retries(self) -> None:
        now = 100.0
        starts: list[float] = []

        def wait(seconds: float) -> None:
            nonlocal now
            now += seconds

        def send(**kwargs: object) -> str:
            nonlocal now
            starts.append(now)
            now += 2
            return "response"

        def time_out(**kwargs: object) -> None:
            nonlocal now
            starts.append(now)
            now += 2
            raise APITimeoutError(request=Mock())

        first, second = Mock(), Mock()
        first.chat.completions.create.side_effect = time_out
        second.chat.completions.create.side_effect = send
        second.chat.completions.with_raw_response.create.side_effect = send
        config = ProviderConfig(
            base_url="https://example.test", model="test",
            api_keys=("first", "second"), requests_per_minute=4,
        )

        with (
            patch("src.llm_connector.OpenAI", side_effect=[first, second]),
            patch("src.llm_connector.monotonic", side_effect=lambda: now),
            patch("src.llm_connector.sleep", side_effect=wait),
        ):
            connector = LLMConnector(config)
            self.assertEqual(connector.chat([]), "response")
            self.assertEqual(connector.retries, 1)
            retry_delay = connector.last_delay
            self.assertEqual(connector.chat_raw([]), "response")

        self.assertEqual(len(starts), 3)
        self.assertEqual(starts[0], 100.0)
        # Each attempt takes two seconds. Allow one second of rounding
        # for the request interval and one for the progress countdown.
        minimum = 60 / config.requests_per_minute
        for index, delay in enumerate((retry_delay, connector.last_delay)):
            pause = starts[index + 1] - starts[index] - 2
            self.assertGreaterEqual(pause, minimum)
            self.assertLessEqual(pause, minimum + 2)
            self.assertEqual(delay, pause)

    def test_default_does_not_wait_between_requests(self) -> None:
        config = ProviderConfig(
            base_url="https://example.test", model="test",
            api_keys=("test",),
        )
        with (
            patch("src.llm_connector.OpenAI"),
            patch("src.llm_connector.sleep") as wait,
        ):
            connector = LLMConnector(config)
            connector.chat([])
            connector.chat_raw([])
        wait.assert_not_called()

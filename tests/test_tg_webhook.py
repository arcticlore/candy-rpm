#!/usr/bin/env python3
"""Маршрутизация вебхук-бота — офлайн, без сети и без Telegram."""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "tg_webhook", ROOT / "vercel" / "api" / "telegram.py")
tg = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(tg)


class Headers(dict):
    def get(self, k, default=None):  # заголовки HTTP регистронезависимы
        for key, val in self.items():
            if key.lower() == k.lower():
                return val
        return default


class SecretTests(unittest.TestCase):
    def setUp(self) -> None:
        self._env = dict(tg.os.environ)

    def tearDown(self) -> None:
        tg.os.environ.clear()
        tg.os.environ.update(self._env)

    def test_missing_secret_config_rejects(self) -> None:
        tg.os.environ.pop("TG_SECRET", None)
        self.assertFalse(tg.secret_ok(Headers({"X-Telegram-Bot-Api-Secret-Token": "x"})))

    def test_wrong_secret_rejects(self) -> None:
        tg.os.environ["TG_SECRET"] = "right"
        self.assertFalse(tg.secret_ok(Headers({"X-Telegram-Bot-Api-Secret-Token": "wrong"})))

    def test_absent_header_rejects(self) -> None:
        tg.os.environ["TG_SECRET"] = "right"
        self.assertFalse(tg.secret_ok(Headers({})))

    def test_matching_secret_accepts(self) -> None:
        tg.os.environ["TG_SECRET"] = "right"
        self.assertTrue(tg.secret_ok(Headers({"X-Telegram-Bot-Api-Secret-Token": "right"})))


class RouteTests(unittest.TestCase):
    def setUp(self) -> None:
        self._env = dict(tg.os.environ)
        self.calls: list[str] = []
        self._orig = (tg.action_status, tg.action_progress, tg.action_errors,
                      tg.action_builds, tg.action_run)
        tg.action_status = lambda: self.calls.append("status") or "S"
        tg.action_progress = lambda: self.calls.append("progress") or "P"
        tg.action_errors = lambda: self.calls.append("errors") or "E"
        tg.action_builds = lambda: self.calls.append("builds") or "B"
        tg.action_run = lambda cid: self.calls.append("run:" + cid) or "R"

    def tearDown(self) -> None:
        (tg.action_status, tg.action_progress, tg.action_errors,
         tg.action_builds, tg.action_run) = self._orig
        tg.os.environ.clear()
        tg.os.environ.update(self._env)

    def test_buttons_and_commands_hit_the_same_actions(self) -> None:
        for text, want in (("📊 Статус", "status"), ("/status", "status"),
                           ("📈 Прогресс", "progress"), ("/progress", "progress"),
                           ("❌ Ошибки", "errors"), ("/errors", "errors"),
                           ("📦 Сборки", "builds"), ("/builds", "builds")):
            self.calls.clear()
            tg.route(text, "1")
            self.assertEqual(self.calls, [want], text)

    def test_start_and_empty_show_help_without_network(self) -> None:
        for text in ("/start", "/help", ""):
            self.calls.clear()
            self.assertIn("candy-rpm", tg.route(text, "1"))
            self.assertEqual(self.calls, [])

    def test_unknown_text_asks_for_a_button(self) -> None:
        self.assertIn("Не понял", tg.route("погода в Бурсе", "1"))
        self.assertEqual(self.calls, [])

    def test_run_passes_the_chat_id_through(self) -> None:
        tg.route("/run", "4242")
        self.assertEqual(self.calls, ["run:4242"])


class WriteGuardTests(unittest.TestCase):
    """Запуск workflow — только владельцу и только с токеном."""

    def setUp(self) -> None:
        self._env = dict(tg.os.environ)

    def tearDown(self) -> None:
        tg.os.environ.clear()
        tg.os.environ.update(self._env)

    def test_stranger_cannot_dispatch(self) -> None:
        tg.os.environ["TG_OWNER_CHAT"] = "111"
        tg.os.environ["GH_TOKEN"] = "t"
        self.assertIn("владельцу", tg.action_run("222"))

    def test_owner_without_token_gets_a_clear_refusal(self) -> None:
        tg.os.environ["TG_OWNER_CHAT"] = "111"
        tg.os.environ.pop("GH_TOKEN", None)
        self.assertIn("GH_TOKEN", tg.action_run("111"))

    def test_unset_owner_blocks_everyone(self) -> None:
        tg.os.environ.pop("TG_OWNER_CHAT", None)
        self.assertIn("владельцу", tg.action_run("111"))

    def test_every_id_in_the_list_is_an_owner(self) -> None:
        tg.os.environ["TG_OWNER_CHAT"] = "7502676910,5174354533"
        self.assertTrue(tg.is_owner(7502676910))
        self.assertTrue(tg.is_owner("5174354533"))
        self.assertFalse(tg.is_owner("999"))

    def test_separators_are_comma_space_or_semicolon(self) -> None:
        tg.os.environ["TG_OWNER_CHAT"] = " 111 , 222;333  444 "
        self.assertEqual(tg.owner_chats(), {"111", "222", "333", "444"})

    def test_second_owner_may_dispatch(self) -> None:
        tg.os.environ["TG_OWNER_CHAT"] = "111,222"
        tg.os.environ.pop("GH_TOKEN", None)
        self.assertIn("GH_TOKEN", tg.action_run("222"))


class ChatGateTests(unittest.TestCase):
    """Бот отвечает только чатам из TG_OWNER_CHAT."""

    def setUp(self) -> None:
        self._env = dict(tg.os.environ)
        self.sent: list[dict] = []
        self._orig_call, self._orig_route = tg.tg_call, tg.route
        tg.tg_call = lambda method, **kw: self.sent.append({"m": method, **kw}) or {}
        tg.route = lambda text, chat="": "ответ"

    def tearDown(self) -> None:
        tg.tg_call, tg.route = self._orig_call, self._orig_route
        tg.os.environ.clear()
        tg.os.environ.update(self._env)

    def test_stranger_gets_no_reply_at_all(self) -> None:
        tg.os.environ["TG_OWNER_CHAT"] = "111,222"
        self.assertIsNone(tg.handle_update({"message": {"chat": {"id": 999}, "text": "статус"}}))
        self.assertEqual(self.sent, [])

    def test_each_owner_is_answered(self) -> None:
        tg.os.environ["TG_OWNER_CHAT"] = "111,222"
        tg.handle_update({"message": {"chat": {"id": 111}, "text": "статус"}})
        tg.handle_update({"message": {"chat": {"id": 222}, "text": "статус"}})
        self.assertEqual([m["chat_id"] for m in self.sent], [111, 222])

    def test_empty_owner_list_keeps_the_old_answer_everyone_behaviour(self) -> None:
        tg.os.environ.pop("TG_OWNER_CHAT", None)
        tg.handle_update({"message": {"chat": {"id": 999}, "text": "статус"}})
        self.assertEqual(len(self.sent), 1)


class UpdateShapeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.sent: list[dict] = []
        self._orig_call, self._orig_route = tg.tg_call, tg.route
        tg.tg_call = lambda method, **kw: self.sent.append({"m": method, **kw}) or {}
        tg.route = lambda text, chat="": f"ответ:{text}"

    def tearDown(self) -> None:
        tg.tg_call, tg.route = self._orig_call, self._orig_route

    def test_plain_message_is_answered_in_its_chat(self) -> None:
        tg.handle_update({"message": {"chat": {"id": 7}, "text": "привет"}})
        self.assertEqual(self.sent[0]["chat_id"], 7)
        self.assertEqual(self.sent[0]["text"], "ответ:привет")

    def test_callback_query_is_answered_too(self) -> None:
        tg.handle_update({"callback_query": {"data": "/status",
                                             "message": {"chat": {"id": 9}}}})
        self.assertEqual(self.sent[0]["chat_id"], 9)

    def test_update_without_chat_is_ignored(self) -> None:
        self.assertIsNone(tg.handle_update({"my_chat_member": {}}))
        self.assertEqual(self.sent, [])

    def test_reply_is_truncated_to_telegram_limit(self) -> None:
        tg.route = lambda text, chat="": "я" * 5000
        tg.handle_update({"message": {"chat": {"id": 1}, "text": "x"}})
        self.assertLessEqual(len(self.sent[0]["text"]), tg.LIMIT)


if __name__ == "__main__":
    unittest.main()


class FailureSummaryTests(unittest.TestCase):
    """«❌ Ошибки» показывал историю, а не текущее состояние.

    COPR хранит все сборки, поэтому список failed за последние 40 штук
    выдавал и давно починенное: zenith и tabiew падали 2-3 октября,
    собрались 6-го, и два месяца висели в боте рядом со свежими dive и
    mprocs. Отличить одно от другого по этому списку было нельзя.
    """

    @staticmethod
    def _b(bid, name, state, version="1.0-1", ts=1764200000):
        return {"id": bid, "state": state, "submitted_on": ts,
                "source_package": {"name": name, "version": version}}

    def _real_shape(self):
        # форма реальной выдачи COPR для arcticlore/candy на 28.11.2026
        return [
            self._b(11399380, "mprocs", "failed", "0.10.3-1"),
            self._b(11399379, "dive", "failed", "0.13.1-1"),
            self._b(11390035, "mprocs", "failed", "0.10.3-1"),
            self._b(11390032, "dive", "failed", "0.13.1-1"),
            self._b(11086009, "tabiew", "succeeded", "0.15.1-1"),
            self._b(11085946, "zenith", "succeeded", "0.15.1-1"),
            self._b(11066670, "zenith", "failed", "0.15.1-1"),
            self._b(11066595, "tabiew", "failed", "0.15.1-1"),
            self._b(11065281, "tabiew", "failed", "0.15.1-1"),
        ]

    def test_only_packages_whose_latest_build_failed_are_broken(self) -> None:
        broken, healed = tg.summarize_failures(self._real_shape())
        self.assertEqual([b["source_package"]["name"] for b in broken],
                         ["dive", "mprocs"])
        self.assertEqual(healed, ["tabiew", "zenith"])

    def test_one_line_per_package_not_per_build(self) -> None:
        broken, _ = tg.summarize_failures(self._real_shape())
        self.assertEqual(len(broken), 2, "четыре падения двух пакетов — две строки")

    def test_out_of_order_history_still_picks_the_newest(self) -> None:
        items = [self._b(2, "x", "failed"), self._b(9, "x", "succeeded"),
                 self._b(5, "x", "failed")]
        broken, healed = tg.summarize_failures(items)
        self.assertEqual(broken, [])
        self.assertEqual(healed, ["x"])

    def test_format_carries_version_date_and_link(self) -> None:
        broken, healed = tg.summarize_failures(self._real_shape())
        text = "\n".join(tg.format_failures(broken, healed))
        self.assertIn("0.13.1-1", text)
        self.assertIn("/build/11399379/", text)
        self.assertIn("Было и прошло", text)

    def test_empty_history_is_not_an_error(self) -> None:
        self.assertEqual(tg.summarize_failures([]), ([], []))
        self.assertEqual(tg.format_failures([], []), [])


class BuildLogTests(unittest.TestCase):
    """/log <номер> — вытащить из лога причину, а не весь лог."""

    DIVE = """+ cd dive-0.13.1
+ install -Dpm0755 dive /builddir/.../usr/bin/dive
install: omitting directory 'dive'
error: Bad exit status from /var/tmp/rpm-tmp.wcS1W2 (%install)
RPM build errors:
    Bad exit status from /var/tmp/rpm-tmp.wcS1W2 (%install)
"""

    def test_picks_the_lines_that_explain_the_failure(self) -> None:
        got = tg.error_lines(self.DIVE)
        self.assertIn("install: omitting directory 'dive'", got)
        self.assertTrue(any("Bad exit status" in g for g in got))

    def test_shell_echo_of_the_command_is_not_an_error(self) -> None:
        self.assertNotIn("+ install -Dpm0755 dive /builddir/.../usr/bin/dive",
                         tg.error_lines(self.DIVE))

    def test_repeated_errors_collapse(self) -> None:
        noisy = "\n".join(
            f"error: could not compile `crate{i}` (lib) due to 4 previous errors"
            for i in range(50))
        self.assertLessEqual(len(tg.error_lines(noisy)), 10)

    def test_limit_is_respected(self) -> None:
        # строки должны РАЗЛИЧАТЬСЯ не только числами: цифры нормализуются,
        # иначе 99 одинаковых по форме ошибок схлопнутся в одну
        many = "\n".join(f"error: cannot find attribute `{c}` in this scope"
                         for c in "abcdefghij")
        self.assertEqual(len(tg.error_lines(many, limit=3)), 3)

    def test_build_id_must_be_numeric(self) -> None:
        for bad in ("", "  ", "abc", "1; rm -rf /", "../../etc/passwd"):
            self.assertIn("Нужен номер сборки", tg.action_log(bad))

    def test_log_host_is_pinned(self) -> None:
        self.assertIsNone(tg.fetch_build_log("https://evil.example/results/x/"))
        self.assertIsNone(tg.fetch_build_log(""))

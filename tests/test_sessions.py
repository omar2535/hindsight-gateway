"""Hindsight session routes share the existing bank-scoped authorization."""
import unittest
import json
from test_proxy import ProxyTest, A, B, KEY_A, KEY_B
from helpers import FakeHindsight

class SessionRoutesTest(ProxyTest):
    def test_own_bank_session_routes(self):
        for method, path, body in [
            ('POST', '/sessions/test', {'messages': []}),
            ('GET', '/sessions', None),
            ('GET', '/sessions/test', None),
            ('PATCH', '/sessions/test', {'thoughts': False}),
            ('GET', '/sessions/test/turns', None),
            ('GET', '/sessions/search?q=sample', None),
            ('GET', '/sessions/activity', None),
            ('GET', '/sessions/test/future', None),
            ('DELETE', '/sessions/test', None),
        ]:
            self.assertForwarded(method, A + path, body=body)
            self.assertForwarded(method, B + path, key=KEY_B, body=body)

    def test_other_bank_sessions_denied(self):
        for method, path in [('GET','/sessions'), ('POST','/sessions/test'), ('PATCH','/sessions/test'), ('DELETE','/sessions/test'), ('GET','/sessions/test/turns'), ('GET','/sessions/test/future')]:
            FakeHindsight.seen.clear()
            self.assertEqual(self.call(method, B + path, key=KEY_A), 403)
            self.assertEqual(FakeHindsight.seen, [])

    def test_explicit_session_options_pass_through(self):
        for options in [
            {"document": False, "thoughts": False, "drop_saved_turns": False},
            {"document": True, "thoughts": True, "drop_saved_turns": True},
            {"document": False, "future_option": {"value": 7}},
        ]:
            payload = {"messages": [], "session": options}
            self.assertForwarded("POST", A + "/sessions/test", body=payload)
            self.assertEqual(json.loads(FakeHindsight.seen[-1]["body"]), payload)
            self.assertForwarded("PATCH", A + "/sessions/test", body=options)
            self.assertEqual(json.loads(FakeHindsight.seen[-1]["body"]), options)

    def test_omitted_options_remain_omitted(self):
        payload = {"messages": []}
        self.assertForwarded("POST", A + "/sessions/test", body=payload)
        self.assertEqual(json.loads(FakeHindsight.seen[-1]["body"]), payload)

    def test_session_delete_does_not_allow_bank_delete(self):
        self.assertForwarded("DELETE", A + "/sessions/test")
        self.assertEqual(FakeHindsight.seen[-1]["method"], "DELETE")
        self.assertRefused("DELETE", A)
        self.assertRefused("DELETE", B + "/sessions/test")

    def test_future_session_subresources_and_path_safety(self):
        self.assertForwarded("POST", A + "/sessions/test/future-action",
                             body={"future": True})
        self.assertRefused("POST", A + "/future-top-level-resource")
        self.assertRefused("GET", A + "/sessions/%2e%2e/%2e%2e/hermes-bob/sessions")
        self.assertRefused("GET", A + "/sessions/test%2fother")

    def test_session_requires_key(self):
        self.assertEqual(self.call('GET', A + '/sessions', key=None),401)
        self.assertEqual(FakeHindsight.seen,[])

"""Hindsight session routes share the existing bank-scoped authorization."""
import unittest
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

    def test_session_requires_key(self):
        self.assertEqual(self.call('GET', A + '/sessions', key=None),401)
        self.assertEqual(FakeHindsight.seen,[])

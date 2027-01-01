import unittest

import gateway
from gateway import CALLS, Forbidden, dispatch


class AccessTest(unittest.TestCase):
    def test_every_call_is_checked(self):
        for call in CALLS:
            with self.subTest(call=call):
                with self.assertRaises(Forbidden):
                    dispatch({"level": "none"}, call, {})

    def test_allowed_call_runs(self):
        dispatch({"level": "write"}, "add_book", {"isbn": "111"})
        self.assertEqual(gateway.LOG, ["add_book"])

"""python3 -m unittest discover -s research/business -p 'test_*.py'

Messages that the 21 December router sent to a routine queue although a person should look first.
They were made up on 26 December 2026. No customer text is used."""
import unittest

import cpu_pilot


class Router(unittest.TestCase):
    def setUp(self):
        self.index = cpu_pilot.fit()

    def test_risky_or_negated_messages_go_to_a_person(self):
        for message in ["book a service visit, the brakes failed",
                        "my car smells of gas, move my appointment",
                        "please don't send the invoice",
                        "please don’t send the invoice",
                        "the repair estimate was a scam",
                        "לבטל את התור",
                        "המחיר בחשבונית לא נכון"]:
            with self.subTest(message):
                self.assertIn(cpu_pilot.route(self.index, message), ("review", "handoff"))

    def test_a_refund_request_still_reaches_the_owner_queue(self):
        self.assertEqual(cpu_pilot.route(self.index, "I never got my refund"), "handoff")

    def test_ordinary_messages_keep_their_route(self):
        for message, label in [("book me a service visit", "booking"), ("אני צריך חשבונית", "invoice"),
                               ("price quote please", "quote"), ("מה מצב המשלוח", "status")]:
            with self.subTest(message):
                self.assertEqual(cpu_pilot.route(self.index, message), label)


if __name__ == "__main__":
    unittest.main()

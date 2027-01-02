"""run_evals.py: what it sends, and that a cut-off reply is an error, never a failed check."""
import json
import unittest
from unittest import mock

import anthropic_api
import run_evals


def reply(text, stop="end_turn", **usage):
    return text, {"stop_reason": stop, "usage": {"input_tokens": 1000, "output_tokens": 100, **usage}}


class RunEvals(unittest.TestCase):
    def setUp(self):
        meter = mock.patch.object(run_evals, "METER", run_evals.Meter())
        meter.start()
        self.addCleanup(meter.stop)

    def patch(self, *replies):
        m = mock.patch.object(run_evals, "messages", side_effect=list(replies))
        self.addCleanup(m.stop)
        return m.start()

    def test_router_leaves_room_to_think_and_is_metered(self):
        m = self.patch(reply("`Adr-Writer`\n"))
        self.assertEqual(run_evals.route("sys", "q", run_evals.ROUTER_MODEL), "adr-writer")
        self.assertEqual(m.call_args.kwargs["effort"], "low")
        self.assertGreaterEqual(m.call_args.kwargs["max_tokens"], 1024)
        self.assertGreater(run_evals.METER.spent, 0)

    def test_effort_is_not_sent_to_another_router(self):
        m = self.patch(reply("none"))
        run_evals.route("sys", "q", "claude-haiku-4-5")
        self.assertIsNone(m.call_args.kwargs["effort"])

    def test_cut_off_reply_raises_but_is_still_charged(self):
        self.patch(reply("", stop="max_tokens"))
        with self.assertRaises(anthropic_api.APIError):
            run_evals.route("sys", "q", run_evals.ROUTER_MODEL)
        self.assertGreater(run_evals.METER.spent, 0)

    def test_judge_that_skips_an_assertion_raises(self):
        self.patch(reply('[{"n": 1, "pass": true, "why": "ok"}]'))
        with self.assertRaises(anthropic_api.APIError):
            run_evals.grade(run_evals.JUDGE_MODEL, "out", ["a", "b"])

    def test_judge_grades_are_read(self):
        self.patch(reply('[{"n": 1, "pass": true, "why": "ok"}, {"n": 2, "pass": false, "why": "no"}]'))
        rows, _ = run_evals.grade(run_evals.JUDGE_MODEL, "out", ["a", "b"])
        self.assertEqual([r["pass"] for r in rows], [True, False])

    def test_benchmark_judge_keeps_its_own_handling(self):
        rows, meta = run_evals.grade("m", "out", ["a"], send=lambda *a, **k: ("", "meta"))
        self.assertEqual((rows[0]["pass"], rows[0]["why"], meta), (False, "not graded", "meta"))

    def test_assertions_report_a_cut_off_answer_as_an_error(self):
        self.patch(reply("half", stop="max_tokens"))
        eval_doc = {"evals": [{"id": 1, "prompt": "p", "assertions": ["a"]}]}
        with mock.patch.object(run_evals, "load", return_value=eval_doc):
            rows = run_evals.assertions(list(run_evals.catalog.skills())[:1], "claude-sonnet-5-5", "claude-sonnet-5-5", 2)
        self.assertIn("cut off", rows[0]["error"])

    def test_no_call_starts_once_the_budget_is_spent(self):
        m = self.patch()
        run_evals.METER.budget, run_evals.METER.spent = 2, 2
        skills = list(run_evals.catalog.skills())
        rows = run_evals.activation(skills[:1], skills, run_evals.ROUTER_MODEL, 2)
        self.assertTrue(rows and all(r["skipped"] == "budget" for r in rows))
        m.assert_not_called()


class Client(unittest.TestCase):
    def send(self, effect, **kw):
        with mock.patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test"}), \
                mock.patch("urllib.request.urlopen", side_effect=effect) as m, mock.patch("time.sleep"):
            try:
                anthropic_api.messages("m", "s", "u", retries=1, **kw)
            finally:
                self.calls = m.call_args_list

    def test_effort_is_sent_only_when_asked_for(self):
        for kw, want in (({}, None), ({"effort": "low"}, {"effort": "low"})):
            with self.assertRaises(anthropic_api.APIError):
                self.send(TimeoutError("slow"), **kw)
            self.assertEqual(json.loads(self.calls[0].args[0].data).get("output_config"), want)

    def test_timeout_is_retried_then_reported(self):
        with self.assertRaisesRegex(anthropic_api.APIError, "slow"):
            self.send(TimeoutError("slow"))
        self.assertEqual(len(self.calls), 2)


if __name__ == "__main__":
    unittest.main()

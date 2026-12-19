#!/usr/bin/env python3
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pr_description_check import problems

GOOD = '## Summary\nEscape the page title before it is written.\n\n## Test plan\n- [x] sbt test passes, 126 tests.\n'


class DescriptionCheck(unittest.TestCase):
    def test_complete_description_passes(self):
        self.assertEqual(problems(GOOD), [])

    def test_empty_body_fails_both(self):
        self.assertEqual(len(problems('')), 2)
        self.assertEqual(len(problems(None)), 2)

    def test_untouched_template_fails(self):
        template = '## Summary\n\n<!-- What this PR changes and why. -->\n\n## Test plan\n\n<!-- What you ran. -->\n'
        self.assertEqual(len(problems(template)), 2)

    def test_missing_test_plan_fails(self):
        self.assertEqual(
            problems('## Summary\nEscape the page title before it is written.\n'),
            ['The description has no "## Test plan" section.'],
        )

    def test_heading_case_and_extra_sections_are_fine(self):
        body = GOOD.replace('## Test plan', '## Notes\nnone\n\n## TEST PLAN')
        self.assertEqual(problems(body), [])

    def test_comment_cannot_stand_in_for_content(self):
        body = '## Summary\n<!-- Escape the page title. -->\n## Test plan\n<!-- ran every test -->\n'
        self.assertEqual(len(problems(body)), 2)


if __name__ == '__main__':
    unittest.main()

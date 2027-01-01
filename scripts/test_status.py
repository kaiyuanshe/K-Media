import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from status import CHANNELS, main


PUBLISHED = """---
title: "发布 | 回顾" # 标题里的竖线需要转义
date: 2026-12-20
type: blog
authors: ["作者"]
status: final
channels:
  - channel: website-zh
    status: published
    url: "https://example.org/zh/recap#notes"
    date: 2026-12-20
    by: 官网维护人
  - channel: linkedin
    status: planned
    url: ""
  - channel: facebook
    status: skipped
---
正文
"""
DRAFT = """---
title: "另一篇稿件"
date: 2026-12-21
type: announcement
status: draft
---
"""
ENGLISH = """---
lang: en
translation_of: index.md
---
"""


class StatusTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.first = "content/2026/2026-12-20-recap/"
        self.second = "content/2026/2026-12-21-draft/"
        self.write(self.first + "index.md", PUBLISHED)
        self.write(self.first + "index.en.md", ENGLISH)
        self.write(self.second + "index.md", DRAFT)
        self.write("content/2026/_example/index.md", "应当跳过")
        self.write("content/_example/ignored/index.md", "应当跳过")
        self.output = self.root / "STATUS.md"

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def run_status(self, *args):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            exit_code = main(args, root=self.root)
        return exit_code, stdout.getvalue(), stderr.getvalue()

    def test_check_does_not_write_status(self):
        self.assertEqual(self.run_status("--check"), (0, "检查通过，共 2 篇稿件。\n", ""))
        self.assertFalse(self.output.exists())
        self.output.write_text("原有状态表", encoding="utf-8")
        self.assertEqual(self.run_status("--check")[0], 0)
        self.assertEqual(self.output.read_text(encoding="utf-8"), "原有状态表")

    def test_render_status(self):
        self.assertEqual(self.run_status(), (0, "已生成 STATUS.md，共 2 篇稿件。\n", ""))
        text = self.output.read_text(encoding="utf-8")
        self.assertIn("本文件由 scripts/status.py 生成，请勿手改", text)
        self.assertIn("| " + " | ".join(CHANNELS) + " |", text)
        rows = [line for line in text.splitlines() if line.startswith("| 2026-")]
        self.assertEqual(len(rows), 2)
        self.assertIn("| 另一篇稿件 | announcement | 无 |", rows[0])
        self.assertIn(r"| 发布 \| 回顾 | blog | 有 |", rows[1])
        self.assertIn("[✅](<https://example.org/zh/recap#notes>)", rows[1])
        self.assertTrue(rows[1].endswith("| ⏳ | — | — | — |"))

    def test_check_reports_multiple_articles_and_fields(self):
        broken = PUBLISHED.replace("website-zh", "unknown", 1)
        broken = broken.replace("url: \"https://example.org/zh/recap#notes\"", 'url: ""')
        broken = broken.replace("    date: 2026-12-20\n", "")
        self.write(self.first + "index.md", broken)
        self.write(self.first + "index.en.md", ENGLISH.replace("translation_of: index.md\n", ""))
        self.write(self.second + "index.md", DRAFT.replace("status: draft", "status: final"))
        self.output.write_text("原有状态表", encoding="utf-8")

        for args in (("--check",), ()):
            with self.subTest(args=args):
                code, stdout, errors = self.run_status(*args)
                self.assertEqual(code, 1)
                self.assertEqual(stdout, "")
                self.assertIn(self.first + "index.md:8: 无效的渠道", errors)
                self.assertIn(self.first + "index.md:10: 已发布的渠道必须填写 url", errors)
                self.assertIn(self.first + "index.md:9: 已发布的渠道必须填写 date", errors)
                self.assertIn(self.first + "index.en.md:1: 英文版须填写 translation_of", errors)
                self.assertIn(self.second + "index.md:5: 定稿至少要列一个渠道", errors)
                self.assertEqual(self.output.read_text(encoding="utf-8"), "原有状态表")

    def test_parse_error_includes_line_and_checks_next_article(self):
        self.write(self.first + "index.md", PUBLISHED.replace("    status: published", "   status: published", 1))
        self.write(self.second + "index.md", DRAFT.replace("status: draft", "status: final"))
        code, _, errors = self.run_status("--check")
        self.assertEqual(code, 1)
        self.assertIn(self.first + "index.md:9: 渠道字段应与该列表项首行的字段对齐", errors)
        self.assertIn(self.second + "index.md:5: 定稿至少要列一个渠道", errors)

    def test_empty_channels_and_indentless_list(self):
        self.write(self.second + "index.md", DRAFT.replace("status: draft", "status: draft\nchannels: []"))
        indentless = "\n".join(
            line[2:] if line.startswith("  ") else line
            for line in PUBLISHED.splitlines()
        )
        self.write(self.first + "index.md", indentless)
        self.assertEqual(self.run_status("--check"), (0, "检查通过，共 2 篇稿件。\n", ""))


if __name__ == "__main__":
    unittest.main()

"""Offline tests for the gallery builder; no GitHub requests are made."""

import base64
import contextlib
import io
import json
import os
import tempfile
import unittest

import build_gallery as gallery

# The smallest PNG: one transparent pixel.
PIXEL = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="
)


def shot(slug="dialog", pr=7, **fields):
    return {"pr": pr, "slug": slug, "title": f"Save dialog, {slug}", "caption": "The hint moved under the field.",
            "after": f"pr{pr}/{slug}-after.png", **fields}


class GalleryCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.screens = os.path.join(temporary.name, "screens")
        self.out = os.path.join(temporary.name, "out")
        for name in ("pr7/dialog-before.png", "pr7/dialog-after.png", "pr7/dialog-after-dark.png",
                     "pr7/toast-after.png", "pr9/menu-after.png"):
            path = os.path.join(self.screens, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as handle:
                handle.write(PIXEL)

    def write(self, name, *lines):
        with open(os.path.join(self.screens, name), "w", encoding="utf-8") as handle:
            for line in lines:
                handle.write((line if isinstance(line, str) else json.dumps(line)) + "\n")

    def build(self):
        errors = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(errors):
            code = gallery.main(["--screens", self.screens, "--out", self.out])
        return code, errors.getvalue()

    def page(self):
        with open(os.path.join(self.out, "gallery.html"), encoding="utf-8") as handle:
            return handle.read()

    def test_embeds_every_picture_escapes_the_text_and_copies_the_images_out(self):
        self.write("manifest.jsonl",
                   shot(before="pr7/dialog-before.png", after_dark="pr7/dialog-after-dark.png",
                        caption="The <b>hint</b> & the field", problem="The hint wraps at 320 px."),
                   shot("toast"))
        self.assertEqual(self.build(), (0, ""))
        page = self.page()
        self.assertEqual(page.count('src="data:image/png;base64,'), 4)
        self.assertIn("The &lt;b&gt;hint&lt;/b&gt; &amp; the field", page)
        self.assertIn("The hint wraps at 320 px.", page)
        self.assertIn(gallery.MISSING["before"], page)
        self.assertEqual(sorted(os.listdir(os.path.join(self.out, "pr7"))),
                         ["dialog-after-dark.png", "dialog-after.png", "dialog-before.png", "toast-after.png"])

    def test_a_missing_image_stops_it_before_anything_is_written(self):
        self.write("manifest.jsonl", shot(), shot("gone"))
        code, errors = self.build()
        self.assertEqual(code, 1)
        self.assertIn('manifest.jsonl:2: "after": pr7/gone-after.png does not exist', errors)
        self.assertFalse(os.path.exists(self.out))

    def test_names_the_line_of_each_malformed_shot_set(self):
        self.write("manifest.jsonl",
                   shot(),
                   "{not json",
                   {"pr": 7, "slug": "Toast", "title": "Toast", "dark": "pr7/toast-after.png"},
                   shot())
        code, errors = self.build()
        self.assertEqual(code, 1)
        self.assertIn("manifest.jsonl:2: not JSON", errors)
        self.assertIn("manifest.jsonl:3: unknown field 'dark'", errors)
        self.assertIn('manifest.jsonl:3: "slug" must be lowercase words joined by hyphens', errors)
        self.assertIn('manifest.jsonl:3: "caption" is required', errors)
        self.assertIn("manifest.jsonl:4: #7 'dialog' is already at manifest.jsonl:1", errors)

    def test_puts_prs_in_number_order_and_a_prs_shot_sets_in_manifest_name_order(self):
        self.write("manifest-2-panel.jsonl", shot("toast"))
        self.write("manifest-1-window.jsonl", shot("menu", pr=9), shot())
        self.assertEqual(self.build(), (0, ""))
        page = self.page()
        places = [page.index(f'id="{anchor}"') for anchor in ("pr7", "pr7-dialog", "pr7-toast", "pr9", "pr9-menu")]
        self.assertEqual(places, sorted(places))


if __name__ == "__main__":
    unittest.main()

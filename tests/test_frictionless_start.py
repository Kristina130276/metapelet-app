"""Tests for YouTube Shorts frictionless start UX on the main landing page."""

import os
import re
import unittest
from pathlib import Path

from app import app

ROOT = Path(__file__).resolve().parent.parent


class FrictionlessLandingTest(unittest.TestCase):
    """Landing + conversation UX should not force a 5-field form gate."""

    def setUp(self):
        self.client = app.test_client()
        self.index = (ROOT / "index.html").read_text(encoding="utf-8")
        self.talk = (ROOT / "talk.html").read_text(encoding="utf-8")

    def test_homepage_serves_index(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"MetaPelet", resp.data)

    def test_github_link_removed_from_landing(self):
        self.assertNotIn("github.com/Kristina130276/metapelet-app", self.index)
        # Contact still present
        self.assertIn("kristina@metapelet.org", self.index)

    def test_no_mandatory_all_fields_error(self):
        self.assertNotIn("Пожалуйста, заполните все поля анкеты", self.index)
        self.assertNotIn("isAnketaValid", self.index)

    def test_one_click_start_helpers_present(self):
        self.assertIn("function enterApp()", self.index)
        self.assertIn("applySensibleDefaults", self.index)
        self.assertIn("DEFAULTS_BY_UI_LANG", self.index)
        self.assertIn("chatProfileFields", self.index)
        self.assertIn("markMicDenied", self.index)
        self.assertIn("startDialog(true)", self.index)

    def test_optional_personalization_panel(self):
        self.assertIn('id="anketa-section"', self.index)
        self.assertIn("personalize-panel", self.index)
        self.assertIn("Настроить под близкого", self.index)
        self.assertIn("Personalize for a loved one", self.index)
        self.assertIn("התאמה לאדם קרוב", self.index)

    def test_hero_steps_no_longer_require_form(self):
        self.assertNotIn("Заполните короткую анкету", self.index)
        self.assertNotIn("Fill out a short questionnaire", self.index)
        self.assertIn("Говорите — или напишите", self.index)
        self.assertIn("Speak — or type", self.index)

    def test_text_fallback_always_available_on_landing(self):
        self.assertIn('id="text-input"', self.index)
        self.assertIn('id="text-send-btn"', self.index)
        self.assertIn("sendTextMessage", self.index)
        # Must not be gated behind hidden/debug-only details
        self.assertNotRegex(
            self.index,
            r'<details[^>]*id="text-test-block"[^>]*hidden',
        )

    def test_text_fallback_on_talk_page(self):
        self.assertIn('id="text-input"', self.talk)
        self.assertIn("sendTextMessage", self.talk)
        self.assertIn("micDeniedWrite", self.talk)

    def test_landing_records_traffic_conversation(self):
        self.assertIn("/traffic/conversation", self.index)
        self.assertIn("checkAndRecordTrafficConversation", self.index)
        self.assertIn("recordTrafficConversation", self.index)

    def test_russian_copy_avoids_ai_branding(self):
        # Product landing copy should not brand as AI
        landing_ru = self.index
        # Strip script blocks for copy check of visible RU product phrases in hero
        hero = landing_ru.split('<section id="landing-screen">')[1].split(
            '<section id="app-screen"'
        )[0]
        self.assertNotIn("ИИ", hero)
        self.assertNotIn("искусственный интеллект", hero.lower())
        self.assertNotIn("в телефоне", hero)

    def test_keep_alive_workflow_exists(self):
        workflow = ROOT / ".github" / "workflows" / "keep-alive.yml"
        self.assertTrue(workflow.exists(), "keep-alive.yml missing")
        content = workflow.read_text(encoding="utf-8")
        self.assertIn("*/10 * * * *", content)
        self.assertIn("workflow_dispatch", content)
        self.assertIn("https://www.metapelet.org/health", content)
        self.assertIn("https://www.metapelet.org/", content)


if __name__ == "__main__":
    unittest.main()

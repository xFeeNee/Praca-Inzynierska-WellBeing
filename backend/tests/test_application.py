"""Offline regression tests. Never use the developer's journal DB or AI keys."""
import json
import os
import unittest
from unittest.mock import AsyncMock, patch

os.environ["AI_PROVIDER"] = "heuristic"
os.environ["APP_ENV"] = "development"
os.environ["RATE_LIMIT_PER_MINUTE"] = "1000"

from fastapi.testclient import TestClient

from app.infrastructure.ai.ai_service import AIAnalysisResponse, AIService, AIServiceUnavailable, CRISIS_RESPONSE_TEXT
from app.main import app


class AnalysisTests(unittest.IsolatedAsyncioTestCase):
    async def test_polish_crisis_phrases_bypass_all_providers(self):
        service = AIService(provider="openai")
        with patch.object(service, "_analyze_with_openai", new_callable=AsyncMock) as remote:
            for text in ["Nie chcę żyć", "Chcę umrzeć", "Mam myśli samobójcze", "Chcę odebrać sobie życie", "Chcę skrzywdzić siebie", "I want to die"]:
                with self.subTest(text=text):
                    result = await service.analyze_journal_entry(text)
                    self.assertTrue(result.is_crisis)
                    self.assertEqual(result.recommendation, CRISIS_RESPONSE_TEXT)
            remote.assert_not_awaited()

    async def test_polish_sentiment(self):
        service = AIService(provider="heuristic")
        for text, sentiment in [("Czuję lęk", "negatywny"), ("Jestem przytłoczony", "negatywny"), ("Czuję spokój i wdzięczność", "pozytywny")]:
            with self.subTest(text=text):
                result = await service.analyze_journal_entry(text)
                self.assertEqual(result.sentiment, sentiment)
                self.assertEqual(result.provider_used, "heuristic")

    async def test_checkin_labels_do_not_create_negative_sentiment(self):
        result = await AIService(provider="heuristic").analyze_journal_entry(
            "CHECKIN\nnastrój: pozytywny\nnajwiększy stres: brak\nsen: dobry\n\nMiły dzień."
        )
        self.assertEqual(result.sentiment, "pozytywny")

    async def test_mood_only_checkin(self):
        result = await AIService(provider="heuristic").analyze_journal_entry("CHECKIN\nnastrój: negatywny\n\n")
        self.assertEqual(result.sentiment, "negatywny")

    async def test_unrelated_polish_words_are_not_negative_keywords(self):
        result = await AIService(provider="heuristic").analyze_journal_entry("Zaliczyłem egzamin, czuję radość.")
        self.assertEqual(result.sentiment, "pozytywny")
        self.assertNotIn("smutek", result.emotions)

    async def test_openai_failure_is_not_replaced_with_local_analysis(self):
        service = AIService(provider="openai")
        with patch.object(service, "_analyze_with_openai", side_effect=RuntimeError("private provider detail")):
            with self.assertRaises(AIServiceUnavailable):
                await service.analyze_journal_entry("Czuję lęk")

    async def test_explicit_local_mode_uses_local_rules(self):
        result = await AIService(provider="heuristic").analyze_journal_entry("Czuję spokój")
        self.assertEqual(result.provider_used, "heuristic")

    async def test_redaction_before_external_provider(self):
        service = AIService(provider="openai")
        with patch.object(service, "_analyze_with_openai", return_value=service.analyze_locally("Test")) as remote:
            await service.analyze_journal_entry("Kontakt: test@example.com +48 123 456 789 https://example.com")
        sent = remote.await_args.args[0]
        for private in ["test@example.com", "123 456 789", "https://example.com"]:
            self.assertNotIn(private, sent)
        for replacement in ["[EMAIL]", "[PHONE]", "[URL]"]:
            self.assertIn(replacement, sent)

    async def test_string_false_is_not_treated_as_crisis(self):
        service = AIService(provider="heuristic")
        result = service._parse_response(json.dumps({
            "sentiment": "positive", "recommendation": ["Odpocznij"], "is_crisis": "false"
        }))
        self.assertFalse(result.is_crisis)

    async def test_explicit_local_rules_are_available_for_offline_demo(self):
        local = AIService(provider="heuristic")
        self.assertTrue(local.analyze_locally("Nie chcę żyć").is_crisis)
        self.assertEqual(local.analyze_locally("Czuję lęk").sentiment, "negatywny")

    async def test_work_and_sleep_receive_different_practical_support(self):
        service = AIService(provider="heuristic")
        work = await service.analyze_journal_entry("Jestem przytłoczony pracą nad projektem i terminami.")
        sleep = await service.analyze_journal_entry("Nie śpię i jestem zmęczony.")
        self.assertIn("priorytet", work.recommendation)
        self.assertIn("lekarzem", sleep.recommendation)
        self.assertNotEqual(work.exercise_title, sleep.exercise_title)
        for result in (work, sleep):
            self.assertIn("\n\n", result.recommendation)
            self.assertEqual(len(result.exercise_steps), 3)
            self.assertTrue(result.reflection_question.endswith("?"))
            self.assertIn("psychologiem", result.support_message)

    async def test_relationship_support_does_not_require_confrontation(self):
        result = await AIService(provider="heuristic").analyze_journal_entry("Czuję smutek po konflikcie z partnerem.")
        self.assertIn("bezpieczny", result.recommendation)
        self.assertIn("nie zmuszaj się", result.recommendation)

    async def test_sparse_mood_gets_support_without_inventing_a_cause(self):
        result = await AIService(provider="heuristic").analyze_journal_entry("CHECKIN\nnastrój: negatywny\n\n")
        self.assertIn("Nie musisz od razu znajdować przyczyny", result.summary)
        self.assertIn("przerwij", result.recommendation)
        self.assertNotIn("neutralność", result.emotions)

    async def test_explicit_help_preference_is_respected_without_reversing_negation(self):
        service = AIService(provider="heuristic")
        preferred = await service.analyze_journal_entry("CHECKIN\nnastrój: negatywny\nco może pomóc: spacer\n\nStres.")
        declined = await service.analyze_journal_entry("CHECKIN\nnastrój: negatywny\nco może pomóc: nie chcę spaceru\n\nStres.")
        self.assertIn("zaproponowany przez siebie", preferred.recommendation)
        self.assertNotIn("zaproponowany przez siebie", declined.recommendation)

    async def test_short_model_response_retains_its_content_and_gains_support_fields(self):
        service = AIService(provider="openai")
        model_result = AIAnalysisResponse(sentiment="negatywny", recommendation="Odpocznij po trudnym egzaminie.")
        with patch.object(service, "_analyze_with_openai", return_value=model_result):
            result = await service.analyze_journal_entry("Czuję stres przed egzaminem.")
        self.assertEqual(result.recommendation, "Odpocznij po trudnym egzaminie.")
        self.assertEqual(result.provider_used, "openai")
        self.assertTrue(result.exercise_title)
        self.assertTrue(result.exercise_steps)
        self.assertTrue(result.reflection_question)

    async def test_crisis_clears_exercises_and_questions_even_from_a_model(self):
        result = AIAnalysisResponse(
            sentiment="negatywny", recommendation="Niebezpieczna porada", is_crisis=True,
            exercise_title="Zignoruj problem", exercise_steps=["Zrób ćwiczenie"],
            reflection_question="Długie pytanie?", support_message="Poczekaj do jutra",
        )
        result = AIService(provider="heuristic")._make_content_specific(result, "Test")
        self.assertEqual(result.recommendation, CRISIS_RESPONSE_TEXT)
        self.assertIn("112", result.recommendation)
        self.assertEqual(result.exercise_steps, [])
        self.assertEqual(result.exercise_title, "")
        self.assertIsNone(result.reflection_question)
        self.assertEqual(result.support_message, "")

    async def test_expanded_model_fields_survive_response_normalization(self):
        result = AIService(provider="heuristic")._parse_response(json.dumps({
            "sentiment": "negative", "recommendation": ["Pierwszy akapit.", "Drugi akapit."],
            "exercise_title": "Przerwa", "exercise_steps": [{"step": "Usiądź wygodnie."}],
            "reflection_question": "Czego potrzebujesz?", "support_message": "Poproś o wsparcie.",
        }))
        self.assertEqual(result.exercise_steps, ["Usiądź wygodnie."])
        self.assertEqual(result.reflection_question, "Czego potrzebujesz?")
        self.assertEqual(result.support_message, "Poproś o wsparcie.")


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client_context = TestClient(app)
        cls.client = cls.client_context.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client_context.__exit__(None, None, None)

    def test_health_aliases(self):
        for path in ["/health", "/api/health"]:
            self.assertEqual(self.client.get(path).json(), {"status": "ok"})

    def test_reject_blank_and_oversized_entries(self):
        for content in ["", "  \n\t ", "a" * 8001]:
            with self.subTest(length=len(content)):
                self.assertEqual(self.client.post("/api/analyze", json={"content": content}).status_code, 422)

    def test_analysis_returns_no_record_ids(self):
        response = self.client.post("/api/analyze", json={"content": "A calm synthetic check-in."})
        self.assertEqual(response.status_code, 200, response.text)
        result = response.json()
        self.assertEqual(result["provider_used"], "heuristic")
        self.assertTrue(result["summary"])
        self.assertTrue(result["next_steps"])
        self.assertTrue(result["exercise_title"])
        self.assertTrue(result["exercise_steps"])
        self.assertTrue(result["reflection_question"])
        self.assertNotIn("id", result)
        self.assertNotIn("entry_id", result)

    def test_crisis_response(self):
        response = self.client.post("/api/analyze", json={"content": "Nie chcę żyć"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["is_crisis"])
        self.assertEqual(response.json()["crisis_message"], CRISIS_RESPONSE_TEXT)

    def test_expanded_support_fields_reach_the_api_client(self):
        response = self.client.post("/api/analyze", json={"content": "Jestem przytłoczony pracą nad projektem."})
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertIn("\n\n", result["recommendation"])
        self.assertTrue(result["exercise_title"])
        self.assertEqual(len(result["exercise_steps"]), 3)
        self.assertTrue(result["reflection_question"])
        self.assertIn("psychologiem", result["support_message"])

    def test_history_endpoint_does_not_exist(self):
        self.assertEqual(self.client.get("/api/entries").status_code, 404)

    def test_cors_rejects_unknown_origin(self):
        response = self.client.options("/api/analyze", headers={
            "Origin": "https://untrusted.example", "Access-Control-Request-Method": "POST"
        })
        self.assertEqual(response.status_code, 400)
        self.assertNotIn("access-control-allow-origin", response.headers)

    def test_cors_allows_local_frontend(self):
        response = self.client.options("/api/analyze", headers={
            "Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["access-control-allow-origin"], "http://localhost:5173")

    def test_static_frontend(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn('<div id="root">', response.text)
        self.assertEqual(self.client.get("/api/unknown").status_code, 404)

    def test_openapi_describes_analysis_contract(self):
        schema = self.client.get("/openapi.json").json()
        response = schema["paths"]["/api/analyze"]["post"]["responses"]["200"]
        self.assertIn("JournalAnalysisResponse", response["content"]["application/json"]["schema"]["$ref"])


if __name__ == "__main__":
    unittest.main()

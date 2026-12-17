"""Sprawdzenie lokalnego dopasowania, bez wywoływania dostawcy analizy."""
import unittest

from app.infrastructure.ai.ai_service import AIService


class CrisisContextTests(unittest.TestCase):
    def test_phrase_variants(self):
        for text in (
            "Nie chcę już żyć.",
            "NIE CHCE DALEJ ZYC",
            "Nie chcę żcyć.",
            "Nie chcę już żyyć.",
            "Nie chcę dłużej żyć.",
        ):
            with self.subTest(text=text):
                self.assertTrue(AIService._contains_crisis_signals(text))

    def test_standalone_denial_or_fictional_dialogue(self):
        for text in (
            "Nie mam myśli samobójczych.",
            "Nie mam żadnych myśli samobójczych.",
            "W filmie bohater mówi: „Nie chcę żyć”.",
            'W powieści bohaterka powiedziała: "Chcę umrzeć."',
        ):
            with self.subTest(text=text):
                self.assertFalse(AIService._contains_crisis_signals(text))

    def test_keep_personal_or_ambiguous_context(self):
        for text in (
            "Nie mam myśli samobójczych, ale chcę skrzywdzić siebie.",
            "W filmie bohater mówi: „Nie chcę żyć”. Ja czuję to samo.",
            "Mam myśli samobójcze. W filmie bohater mówi: „Nie chcę żyć”.",
            "„Nie chcę żyć”",
            "CHECKIN\nnastrój: negatywny\n\nNie chcę żyć",
        ):
            with self.subTest(text=text):
                self.assertTrue(AIService._contains_crisis_signals(text))

    def test_ordinary_entries(self):
        for text in ("Chcę żyć.", "Nie chcę już czekać.", "Nie chcę dalej ćwiczyć."):
            with self.subTest(text=text):
                self.assertFalse(AIService._contains_crisis_signals(text))

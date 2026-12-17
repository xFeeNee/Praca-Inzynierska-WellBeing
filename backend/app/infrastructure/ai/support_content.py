"""Original, non-clinical offline support. See docs/SUPPORT_RESPONSE_DESIGN.md."""
import re
import unicodedata


SUPPORT_MESSAGE = (
    "Jeśli te trudności wracają, utrudniają sen, naukę, pracę lub codzienne sprawy, "
    "warto porozmawiać z psychologiem albo lekarzem. Nie trzeba czekać, aż będzie bardzo źle. "
    "Na początek możesz powiedzieć zaufanej osobie: „Ostatnio jest mi trudno. "
    "Potrzebuję, żeby ktoś mnie wysłuchał, bez szukania od razu rozwiązania”."
)


def build_support_plan(text: str, sentiment: str, checkin: dict[str, str]) -> dict:
    normalized = "".join(
        char for char in unicodedata.normalize("NFKD", text.lower().replace("ł", "l"))
        if not unicodedata.combining(char)
    )
    work = bool(re.search(r"\b(?:prac|projekt|szef|deadline|termin|egzamin|studi|nauk|inzynier|obowiazk)", normalized))
    relationship = bool(re.search(r"\b(?:samot|klot|konflikt|rozstan|partner|przyjaci|rodzin|odrzuc|blisk)", normalized))
    sleep = checkin.get("sleep") in {"zły", "zly", "średni", "sredni"} or bool(
        re.search(r"\b(?:bezsenn|niewysp|nie spie|malo sp|brak snu)", normalized)
    )
    anxiety = bool(re.search(r"\b(?:lek\b|leku\b|boje|panik|niepok|napie|martwi)", normalized))

    if sentiment == "pozytywny":
        summary = "Twój wpis sugeruje dobry nastrój. Możesz przyjrzeć się temu, co Ci dziś sprzyjało."
        recommendation = (
            "Przypomnij sobie jedną dobrą chwilę z dzisiaj. Co o niej pamiętasz? Może czyjeś słowa, "
            "miejsce albo coś, na co wreszcie udało się znaleźć czas. "
            "Jeśli chcesz do niej wrócić, wystarczy jedno zdanie w notatniku albo zdjęcie."
        )
        exercise_title = "Jedna dobra chwila"
        exercise_steps = [
            "Wybierz jedną dobrą lub spokojną chwilę z dzisiaj.",
            "Zapisz jeden szczegół, który chcesz zapamiętać.",
            "Nazwij, co było w tej chwili dla Ciebie ważne.",
        ]
        next_steps = ["Znajdź w tym tygodniu czas na coś podobnego.", "Jeśli ktoś się do tej chwili przyczynił, możesz mu o tym powiedzieć."]
        question = "Czy było dziś coś dobrego, co łatwo byłoby przeoczyć?"
    elif sentiment == "negatywny" and work:
        summary = (
            "Wpis sugeruje trudny nastrój i porusza temat obowiązków, pracy lub nauki. "
            "To może oznaczać, że na razie potrzebujesz mniej presji i bardziej wykonalnego następnego kroku. "
            "Nie da się jednak z jednego wpisu określić przyczyny ani skali tego obciążenia."
        )
        recommendation = (
            "Nie musisz rozwiązać całej sytuacji jednym wysiłkiem. Jeśli obowiązki zlewają się w jedną wielką listę, "
            "spróbuj na chwilę oddzielić to, co rzeczywiście wymaga działania dzisiaj, od tego, co może poczekać. "
            "Odpoczynek nie musi być nagrodą dopiero po ukończeniu wszystkiego.\n\n"
            "Wybierz jeden fragment zadania, który da się zacząć w kilka minut: otwarcie dokumentu, "
            "wypisanie trzech pytań lub napisanie wiadomości z prośbą o doprecyzowanie wymagań. "
            "Po tym kroku zatrzymaj się i sprawdź, ile masz sił. Jeśli zakres albo termin są nierealne, "
            "rozmowa o priorytetach, pomocy lub przesunięciu terminu może być bardziej użyteczna niż dalsze dociskanie siebie."
        )
        exercise_title = "Oddziel presję od następnego kroku"
        exercise_steps = [
            "Zapisz, co Cię obciąża. Nie próbuj jeszcze porządkować całej listy.",
            "Przy jednej rzeczy zaznacz: „mogę zrobić”, „mogę poprosić o pomoc” albo „na dziś odkładam”.",
            "Wybierz działanie na kilka minut. Po nim zdecyduj, czy potrzebujesz przerwy, pomocy czy dalszej pracy.",
        ]
        next_steps = ["Wybierz jedno małe zadanie zamiast całej listy.", "Określ moment na przerwę i ponowną ocenę sił.", "Jeśli potrzebujesz, poproś o ustalenie priorytetu lub realnego terminu."]
        question = "Która część tej presji wymaga dziś działania, a która potrzebuje wsparcia lub zmiany oczekiwań?"
    elif sentiment == "negatywny" and relationship:
        summary = (
            "Wpis łączy trudne emocje z tematem relacji lub bliskości. "
            "Możesz potrzebować wysłuchania, przestrzeni albo kontaktu z kimś bezpiecznym; "
            "nie chcę jednak zakładać, co czujesz ani co wydarzyło się między Wami."
        )
        recommendation = (
            "Kiedy relacja boli albo brakuje kontaktu, nie musisz od razu podejmować dużej decyzji. "
            "Spróbuj najpierw nazwać, co było dla Ciebie trudne i czego teraz potrzebujesz: wysłuchania, "
            "spokoju, wyjaśnienia czy granicy. Uczucia zasługują na uwagę, nawet jeśli nie masz jeszcze gotowych słów.\n\n"
            "Jeżeli kontakt jest bezpieczny i masz na niego siłę, możesz zacząć od krótkiej wiadomości: "
            "„Jest mi trudno po tym, co się wydarzyło. Czy znajdziesz chwilę, żeby mnie wysłuchać?”. "
            "Możesz też wybrać inną zaufaną osobę. Jeśli obawiasz się czyjejś reakcji, nacisku lub przemocy, "
            "nie zmuszaj się do rozmowy z tą osobą — ważniejsze jest bezpieczne miejsce i wsparcie z zewnątrz."
        )
        exercise_title = "Fakt, uczucie, potrzeba"
        exercise_steps = [
            "Opisz jednym zdaniem to, co się wydarzyło, bez zgadywania cudzych intencji.",
            "Dokończ: „Czuję…” oraz „Teraz potrzebuję…”. Możesz pozostać przy jednym słowie.",
            "Zdecyduj, czy bezpieczniej jest poprosić o rozmowę, zrobić przerwę czy skontaktować się z inną osobą.",
        ]
        next_steps = ["Nazwij jedną potrzebę, której chcesz dać uwagę.", "Wybierz bezpieczną osobę, do której możesz się odezwać.", "Jeśli rozmowa teraz przekracza Twoje siły, pozwól sobie na przerwę."]
        question = "Jakiego rodzaju wsparcia potrzebujesz teraz najbardziej: wysłuchania, obecności, przestrzeni czy praktycznej pomocy?"
    elif sentiment == "negatywny" and sleep and not anxiety:
        summary = (
            "Wpis sugeruje trudny nastrój i wspomina o słabym śnie lub niewyspaniu. "
            "Warto uwzględnić odpoczynek przy ustalaniu dzisiejszych oczekiwań wobec siebie. "
            "Nie da się stąd ustalić przyczyny problemów ze snem."
        )
        recommendation = (
            "Na dziś wybierz możliwie łagodny plan. Zastanów się, które sprawy są konieczne, "
            "a które możesz odłożyć lub zrobić z czyjąś pomocą. Nie musisz udowadniać sobie, "
            "że potrafisz działać tak samo mimo braku odpoczynku.\n\n"
            "Przed wieczorem możesz zapisać sprawy, do których wrócisz jutro, i przygotować spokojniejsze "
            "zakończenie dnia. Potraktuj to jako możliwość, nie kolejny obowiązek ani obietnicę dobrego snu. "
            "Jeśli problemy ze snem utrzymują się albo utrudniają codzienne funkcjonowanie, porozmawiaj z lekarzem "
            "zamiast ograniczać się do kolejnych prób samodzielnego radzenia sobie."
        )
        exercise_title = "Lżejszy plan na dziś"
        exercise_steps = ["Wypisz jedną konieczną sprawę i jedną, którą możesz odłożyć.", "Zaplanuj krótką przerwę bez zadania do wykonania.", "Zapisz jedną myśl, do której możesz wrócić jutro zamiast zajmować się nią teraz."]
        next_steps = ["Ogranicz dzisiejszy plan do rzeczy koniecznych.", "Przygotuj spokojne zakończenie dnia bez wymogu idealnego snu."]
        question = "Co możesz dziś uprościć, żeby zostawić więcej miejsca na odpoczynek?"
    elif sentiment == "negatywny":
        summary = (
            "Wpis może wskazywać na trudne emocje, napięcie lub obniżony nastrój. "
            "Nie musisz od razu znajdować przyczyny ani rozwiązania. "
            "Krótki zapis jest punktem wyjścia do refleksji, a nie oceną tego, jak sobie radzisz."
        )
        recommendation = (
            "Na tę chwilę możesz zmniejszyć cel: zamiast próbować poczuć się od razu dobrze, "
            "sprawdź, co pozwoli Ci przejść przez najbliższe kilka minut z odrobiną wsparcia. "
            "Może to być spokojniejsze miejsce, łyk wody albo obecność zaufanej osoby. "
            "Nie musisz wykonywać wszystkich propozycji.\n\n"
            "Jeśli chcesz, wypróbuj krótkie zauważanie otoczenia opisane poniżej. "
            "Celem nie jest usunięcie uczuć, lecz zwrócenie części uwagi na to, co dzieje się tu i teraz. "
            "Jeśli ćwiczenie jest nieprzyjemne, przerwij je i wybierz inną formę wsparcia. "
            "Potem spróbuj nazwać jedną potrzebę i jedno możliwe działanie — także odpoczynek albo poproszenie kogoś o pomoc."
        )
        exercise_title = "Przez chwilę tu i teraz"
        exercise_steps = ["Jeśli jest Ci z tym wygodnie, poczuj podparcie krzesła lub stóp o podłoże. Zostaw oczy otwarte, jeśli tak wolisz.", "Rozejrzyj się i nazwij trzy rzeczy, które widzisz, oraz jeden dźwięk, który słyszysz.", "Zauważ, czego potrzebujesz w następnych kilku minutach. Wybierz jeden mały krok lub kontakt z kimś zaufanym."]
        next_steps = ["Wybierz spokojniejsze miejsce lub obecność kogoś zaufanego.", "Wypróbuj ćwiczenie tylko wtedy, gdy jest dla Ciebie w porządku.", "Nazwij jedną potrzebę i poproś o konkretną pomoc, jeśli jej potrzebujesz."]
        question = "Co sprawiłoby, że najbliższe dziesięć minut byłoby dla Ciebie choć trochę łatwiejsze?"
    else:
        summary = (
            "Wpis nie daje jednoznacznego obrazu nastroju. To nie znaczy, że nic ważnego się nie dzieje — "
            "możesz czuć kilka rzeczy naraz albo dopiero szukać dla nich słów. "
            "Nie trzeba na siłę wybierać jednej etykiety."
        )
        recommendation = (
            "Zacznij od konkretnego momentu zamiast próby podsumowania całego dnia. "
            "Co się wtedy wydarzyło, jaka myśl została z Tobą i co zauważasz teraz? "
            "Możesz odpowiedzieć jednym zdaniem; „jeszcze nie wiem” też jest odpowiedzią.\n\n"
            "Następnie sprawdź, czy bardziej potrzebujesz odpoczynku, kontaktu z kimś, "
            "odrobiny ruchu czy uporządkowania jednej drobnej sprawy. Wybierz jedną dostępną możliwość, "
            "a po chwili zobacz, czy Ci odpowiada. Nie musisz zmieniać swojego nastroju ani zamieniać tego wpisu w plan naprawiania siebie."
        )
        exercise_title = "Jeden moment, jedna potrzeba"
        exercise_steps = ["Przypomnij sobie jeden moment z dzisiaj i opisz go bez oceniania.", "Dokończ zdanie: „Kiedy o tym myślę, zauważam…”.", "Wybierz jedną małą rzecz, która odpowiada Twojej obecnej potrzebie."]
        next_steps = ["Zapisz jedno zdanie o konkretnym momencie.", "Wybierz małą formę odpoczynku, kontaktu lub działania."]
        question = "Co z dzisiejszego dnia najbardziej potrzebuje Twojej uwagi, nawet jeśli trudno to teraz nazwać?"

    # Acknowledge only simple, explicit, low-risk preferences; never turn arbitrary
    # user-provided "help" text (or a negated suggestion) into an instruction.
    preferences = {
        "spacer": "Jeśli nadal masz na to ochotę, wybierz zaproponowany przez siebie krótki spacer.",
        "rozmowa": "Jeśli nadal tego potrzebujesz, odezwij się do wybranej przez siebie zaufanej osoby.",
        "muzyka": "Jeśli Ci odpowiada, znajdź chwilę na wybraną przez siebie muzykę.",
        "przerwa": "Daj miejsce zaproponowanej przez siebie przerwie, bez obowiązku wykonania kolejnego zadania.",
        "odpoczynek": "Zarezerwuj chwilę na wskazany przez siebie odpoczynek.",
    }
    for item in re.split(r"[,;/]", checkin.get("help", "").lower()):
        if item.strip() in preferences:
            preferred_step = preferences[item.strip()]
            recommendation += "\n\n" + preferred_step
            next_steps = [*next_steps[:2], preferred_step]
            break

    return {
        "summary": summary,
        "recommendation": recommendation,
        "exercise_title": exercise_title,
        "exercise_steps": exercise_steps,
        "reflection_question": question,
        "support_message": SUPPORT_MESSAGE if sentiment == "negatywny" else "",
        "next_steps": next_steps,
    }

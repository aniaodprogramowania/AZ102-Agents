"""
FitAdvisorAI — Multi-Agent Workout Planner
"""


import os  # Technicznie: umożliwia czyszczenie ekranu, pracę ze ścieżkami i zmiennymi środowiskowymi
# Wyobraź sobie, że to jest "skrzynka z narzędziami do porządkowania komputera"
# Dlaczego to mamy? Bo czasem chcemy wyczyścić ekran (jak wycieranie tablicy w szkole)
# lub znaleźć jakiś plik na dysku (jak szukanie zeszytu w plecaku)
import re  # Technicznie: używane do wyszukiwania wzorców w tekście (np. rozpoznawanie nagłówków GOAL:, ROUTINE: itd.)
# To jest jak "detektyw do szukania wzorców w tekście"
# Dlaczego to mamy? Bo w naszym programie będziemy szukać specjalnych słów jak "GOAL:" czy "ROUTINE:"
# Zamiast czytać każdą literę, ten moduł potrafi szybko znaleźć to, czego szukamy
# (Jak Ctrl+F w Word, ale dużo potężniejsze!)
import json  # Technicznie: zapis i odczyt danych w formacie JSON, który jest łatwy do przekazania między agentami
# To jest "tłumacz języków dla komputera"
# Dlaczego to mamy? Bo musimy zapisywać nasze dane (jak cele i zadania) w taki sposób,
# żeby zarówno ludzie mogli je przeczytać, jak i inne programy mogły je zrozumieć
# JSON to jak notatki w zeszycie, które każdy komputer na świecie umie odczytać
from datetime import datetime  # Technicznie: pozwala dodać datę/godzinę do zapisanych plików, by je odróżnić
# To jest "zegar i kalendarz"
# Dlaczego to mamy? Bo gdy zapisujemy plik, chcemy wiedzieć KIEDY go zapisaliśmy
# Dzięki temu możemy mieć wiele wersji (jak "praca_domowa_v1.txt", "praca_domowa_v2.txt")
# ale zamiast "v1" będzie prawdziwa data: "2025-10-16_14-30"
import pathlib  # Technicznie: wygodna obsługa ścieżek do plików w sposób niezależny od systemu operacyjnego
# To jest "inteligentny nawigator po folderach"
# Dlaczego to mamy? Bo komputery z Windows używają "\" a Mac i Linux używają "/"
# Ten moduł automatycznie używa właściwego znaku, więc nasz program działa wszędzie
# (Jak mapa Google, która działa w każdym kraju)
from dotenv import load_dotenv  # Technicznie: wczytuje dane konfiguracyjne z pliku .env (endpoint i nazwa modelu)
# To jest "skarbonka z sekretami"
# Dlaczego to mamy? Bo nie chcemy wpisywać haseł i adresów bezpośrednio w kodzie
# (ktoś mógłby je zobaczyć!). Zamiast tego trzymamy je w ukrytym pliku ".env"
# Ten moduł potrafi z niego czytać, jak otwieranie sejfu kluczem

# Biblioteki Azure AI — łączą aplikację z chmurą i pozwalają tworzyć agentów
from azure.ai.agents import AgentsClient  # Klient komunikujący się z usługą Azure AI Agents
# To jest "telefon do chmury Azure"
# Dlaczego to mamy? Bo nasi agenci (pomocnicy AI) żyją w chmurze Microsoft Azure
# Ten AgentsClient to jak aplikacja do dzwonienia - pozwala nam rozmawiać z agentami,
# wysyłać im zadania i odbierać odpowiedzi
# Bez niego nie moglibyśmy w ogóle połączyć się z AI!
from azure.ai.agents.models import ConnectedAgentTool, MessageRole, ListSortOrder  # Typy pomocnicze agentów
# To są "pomocnicze karteczki z instrukcjami"
# Dlaczego to mamy? Bo musimy powiedzieć komputerowi:
# - ConnectedAgentTool: "Ten agent może używać TEGO narzędzia" (jak danie dziecku dostępu do nożyczek)
# - MessageRole: "Ta wiadomość jest OD agenta czy DO agenta?" (kto mówi: my czy AI?)
# - ListSortOrder: "Pokaż wiadomości od najnowszej czy najstarszej?" (sortowanie jak w emailach)
# To jak etykiety na pudełkach - pomagają wszystko uporządkować
from azure.identity import DefaultAzureCredential  # Logowanie do Azure bez hasła (bezpieczny sposób uwierzytelnienia)
# To jest "cyfrowy klucz do Azure bez hasła"
# Dlaczego to mamy? Bo zamiast wpisywać hasło (które ktoś mógłby podejrzeć),
# ten moduł automatycznie sprawdza KTO jesteś na podstawie tego, że jesteś zalogowany w systemie
# To jak odcisk palca zamiast hasła - bezpieczniejsze i wygodniejsze!
# Azure samo sprawdzi "Aha, to TEN użytkownik, znam go, wpuszczam"

# --------------------- wartości awaryjne ---------------------
# Jeśli agent nie zwróci poprawnego planu, poniższe dane zostaną użyte zamiast tego, 
# by użytkownik zawsze coś otrzymał.

FALLBACK_ROUTINES = {
    # To jest "plan zapasowy na wszelki wypadek"
    # Dlaczego to mamy? Bo czasem internet może nie działać, albo AI może źle zrozumieć pytanie
    # Zamiast pokazać błąd i zostawić użytkownika z niczym, damy mu PRZYNAJMNIEJ podstawowy trening
    # To jak nauczyciel, który ma zawsze zapasowe kartkówki, gdyby ktoś zgubił swoją

    "fat-loss": [
        "5 min brisk warm-up walk",
        "3 x (30s jumping jacks, 30s rest)",
        "3 x (30s bodyweight squats, 30s rest)",
        "3 x (30s mountain climbers, 30s rest)",
        "Cooldown and stretch 5 min",
    ],
    "muscle-gain": [
        "5 min dynamic warm-up",
        "3 x 10 push-ups",
        "3 x 12 squats",
        "3 x 10 dumbbell rows each side",
        "Plank 3 x 30s, then cooldown",
    ],
    "endurance": [
        "5 min easy jog or cycle",
        "3 x 3 min steady pace / 1 min easy",
        "10 min zone-2 cardio",
        "Cooldown and calf/hamstring stretch",
    ],
    "mobility": [
        "5 min gentle warm-up",
        "Hip circles 2 x 10 each",
        "Cat-cow 2 x 10",
        "World's greatest stretch 2 x 5 per side",
        "Ankle rocks 2 x 10, breathe",
    ],
}

FALLBACK_SNACKS = [
    # To jest w razie w
    # Dlaczego to mamy? Bo jeśli AI nie zasugeruje nic mądrego, damy użytkownikowi 
    # sprawdzone, zdrowe opcje zamiast zostawić go głodnego!

    "Greek yogurt with berries",
    "Banana with peanut butter",
    "Protein shake with water",
]

# --------------------- funkcje pomocnicze ---------------------
# To są "małe roboty-pomocnicy", które wykonują proste, powtarzalne zadania

def pretty_json(obj):
    """Formatuje dane jako czytelny JSON, aby użytkownik mógł zobaczyć pełny plan w przejrzystej formie."""
    return json.dumps(obj, indent=2, ensure_ascii=False)

# Dlaczego to mamy? Bo komputery lubią wszystko w jednej linii: {"name":"Jan","age":10}
    # Ale ludzie wolą czytać dane w ładnych linijkach z wcięciami, jak lista zakupów:
    # {
    #   "name": "Jan",
    #   "age": 10
    # }

def clean_markdown(s):
    """Usuwa symbole Markdown (np. *, -, +), by tekst wyglądał czysto."""

    # To jest "odkurzacz do tekstu"
    # Dlaczego to mamy? Bo AI często dodaje gwiazdki, myślniki i inne ozdobniki:
    # "** 10 pompek **" albo "- Rozgrzewka 5 min"
    # My chcemy prosty tekst: "10 pompek" i "Rozgrzewka 5 min"

    s = s.strip()    # Usuń spacje z początku i końca (jak obcinanie białych brzegów z kartki)
    s = re.sub(r'【[^】]*】', '', s) # Usuń cytowania 【...】
    s = re.sub(r"^[\-\*\+\s]+", "", s)     # Usuń myślniki, gwiazdki, plusy z początku linii # Przykład: "- Bieganie" → "Bieganie"
    s = re.sub(r"^\*\*(.+?)\*\*$", r"\1", s) # Usuń podwójne gwiazdki (pogrubienie): "**Trening**" → "Trening"
    s = re.sub(r"^\*(.+?)\*$", r"\1", s)  # Usuń pojedyncze gwiazdki (kursywa): "*Rozgrzewka*" → "Rozgrzewka"
    return s.strip() # Jeszcze raz usuń spacje (na wszelki wypadek)


def clamp_words(s: str, max_words: int) -> str:
    """Skraca zdania do określonej liczby słów — AI ma tendencję do pisania zbyt długich instrukcji."""
    # To jest "skracacz zdań"
    # Dlaczego to mamy? Bo AI czasem pisze jak wypracowanie:
    # "Wykonaj 10 powtórzeń pompek z prawidłową techniką dbając o odpowiednie oddychanie"
    # A my chcemy krótko: "Wykonaj 10 powtórzeń pompek"
    words = s.split()   # Podziel zdanie na listę słów (rozerwij na spacji) # "Ala ma kota" → ["Ala", "ma", "kota"]
    if len(words) <= max_words:
        return s # Jeśli zdanie jest już krótkie, zostaw je w spokoju!
    return " ".join(words[:max_words]) # Weź tylko pierwsze max_words słów i sklej je z powrotem spacjami # Jeśli max_words=2: ["Ala", "ma", "kota"] → "Ala ma"


def validate_and_fill(parsed: dict, goal_default: str, equipment: str) -> dict:
    """Sprawdza, czy plan zawiera wszystkie sekcje i uzupełnia brakujące dane wartościami domyślnymi.
    Technicznie: tworzy końcowy słownik wynikowy, który zostanie zapisany w pliku.
    """
    # To jest "kontroler jakości i ratownik"
    # Dlaczego to mamy? Bo AI czasem "zapomina" czegoś napisać lub pisze za dużo
    # Ta funkcja sprawdza plan i naprawia wszystkie problemy, żeby użytkownik 
    # dostał KOMPLETNY i SENSOWNY plan, nawet jeśli AI się pomyliło
    out = {
        # Tworzymy "czysty, nowy plan" z zabezpieczeniami na każdym kroku
        "goal": (parsed.get("goal") or goal_default or "fat-loss").strip(),
        # Cel treningu: sprawdź co AI napisało → jeśli nic, użyj tego co podał użytkownik 
        # → jeśli i tego nie ma, użyj "fat-loss" (chudnięcie)
        # To jak pytanie: "Co chcesz jeść?" → "Nie wiem" → "To damy pizzę!"
        "reason": (parsed.get("reason") or "Quick, focused session tailored to your goal.").strip(),
        # Powód/opis: jeśli AI nic nie wymyślił, dajemy ogólny opis
        # .strip() usuwa spacje z boków (jak obcinanie białych brzegów)
        "routine": list(parsed.get("routine") or []),
        # Kroki treningu: weź to co AI napisało, albo pustą listę []
        # list() upewnia się, że to jest lista (może być ktoś wpisał tekst?)
        "nutrition": list(parsed.get("nutrition") or []),
        # Przekąski: tak samo jak routine - lista lub pusta lista
        "safety_tip": (parsed.get("safety_tip") or "Warm up, keep good form, stop on pain.").strip(),
        # Wskazówka bezpieczeństwa: AI powinno coś napisać, ale jeśli nie - dajemy podstawową zasadę
        "equipment": equipment.strip() or "none",
        # Sprzęt: usuń spacje i jeśli nic nie ma, napisz "none" (żaden)
    }

    # Jeśli brakuje kroków, używamy gotowych szablonów treningu
    out["routine"] = [clamp_words(clean_markdown(s), 12) for s in out["routine"] if s and s.strip()]
     # Dla każdego kroku (s):
    # 1. Sprawdź czy nie jest pusty (if s and s.strip())
    # 2. Wyczyść z gwiazdek i myślników (clean_markdown)
    # 3. Obetnij do 12 słów maksymalnie (clamp_words)
    # Przykład: "** Wykonaj 10 pompek z prawidłową techniką **" 
    #        → "Wykonaj 10 pompek z prawidłową techniką" 
    #        → "Wykonaj 10 pompek z prawidłową" (12 słów max)
    if len(out["routine"]) < 4:
        # Jeśli jest MNIEJ NIŻ 4 kroki, to za mało! Trening powinien mieć sensowną długość
        fallback = FALLBACK_ROUTINES.get(out["goal"].lower(), FALLBACK_ROUTINES["fat-loss"])[:5]
        # Znajdź zapasowy plan dla tego celu (np. "muscle-gain")
        # Jeśli nie ma takiego celu, użyj planu "fat-loss"
        # Weź tylko pierwsze 5 kroków [:5]
        out["routine"] = fallback
        # ZASTĄP cały trening zapasowym planem
    else:
        out["routine"] = out["routine"][:6]
        # Jeśli jest wystarczająco kroków, weź maksymalnie 6 pierwszych
        # (żeby nie było za długo - użytkownik się zmęczy!)

    # Jeśli brakuje przekąsek, dodajemy listę domyślną
    out["nutrition"] = [clamp_words(clean_markdown(s), 12) for s in out["nutrition"] if s and s.strip()]
    # Dokładnie to samo czyszczenie co przy routine!
    # Każda przekąska: czysta, bez ozdobników, max 12 słów
    if len(out["nutrition"]) < 2:
        # Jeśli jest MNIEJ NIŻ 2 przekąski, to za mało różnorodności
        out["nutrition"] = FALLBACK_SNACKS
         # ZASTĄP całą listę naszymi sprawdzonymi przekąskami
    else:
        out["nutrition"] = out["nutrition"][:3]
        # Jeśli jest OK, weź maksymalnie 3 przekąski (żeby nie było wyboru jak w sklepie!)

    return out
    # Oddaj naprawiony, kompletny plan gotowy do zapisania!

# --------------------- główny przebieg programu ---------------------

def run_planner():
# Jak dyrygent orkiestry, który prowadzi cały koncert od początku do końca

    os.system("cls" if os.name == "nt" else "clear")  # Czyści ekran konsoli, by wynik był czytelny
    # Dlaczego? Bo chcemy mieć czysty start, jak wytarcie tablicy przed lekcją
    # "cls" działa na Windows, "clear" na Mac/Linux
    # To jak przycisk "odśwież" - zaczynamy z czystym ekranem
    load_dotenv()  # Wczytuje zmienne środowiskowe z pliku .env
    # Otwiera "sejf z sekretami z pliku"
    # Dlaczego? Bo tam trzymamy adresy i nazwy, których nie chcemy pokazywać w kodzie
    PROJECT_ENDPOINT = os.getenv("PROJECT_ENDPOINT")  # Adres projektu w Azure
    # Wyciąga "adres chmury" - gdzie mieszkają nasi agenci AI
    # To jak adres domu: "ul. Azure 123, Chmura Microsoftu"
    MODEL_DEPLOYMENT = os.getenv("MODEL_DEPLOYMENT_NAME")  # Nazwa modelu AI używanego do generowania odpowiedzi
    # Wyciąga "imię inteligentnego modelu AI", który będziemy używać
    # To jak wybór konsultanta: "Chcę rozmawiać z Panem GPT-4"

    if not PROJECT_ENDPOINT or not MODEL_DEPLOYMENT:
        raise RuntimeError("Set PROJECT_ENDPOINT and MODEL_DEPLOYMENT_NAME in your .env file.")
    # Sprawdzamy czy "sejf" nie był pusty
    # Jeśli brakuje adresu lub nazwy modelu - STOP! Nie możemy działać
    # To jak krzyk: "Hej! Coś jest nie tak! Uzupełnij plik .env!"

    credential = DefaultAzureCredential()  # Logowanie do Azure (technicznie: używa twojego konta z CLI lub systemu)
    # Przygotowujemy "cyfrowy paszport" do Azure
    # Dlaczego? Bo Azure musi wiedzieć, że to MY, a nie haker
    # To jak pokazanie dowodu osobistego przy wzięciu kredytu

    agents_client = AgentsClient(
        endpoint=PROJECT_ENDPOINT,
        credential=credential,
    )  
    # Tworzy klienta, który będzie kontaktował się z usługą Azure AI
    # Tworzymy "telefon do chmury"
    # Teraz możemy dzwonić do Azure i prosić AI o pomoc!
    # To jak zainstalowanie aplikacji Zoom - teraz możemy rozmawiać zdalnie

    try:
        # "Próbujemy coś zrobić" - jeśli się nie uda, nie wysadzimy programu
        with agents_client:  # Technicznie: otwiera sesję połączenia z Azure i zamyka ją po zakończeniu pracy
            # "Otwieramy połączenie" z Azure
            # Dlaczego "with"? Bo to automatycznie zamknie połączenie na końcu
            # To jak automatyczne drzwi - wchodzisz, robisz zakupy, wychodzisz, drzwi same się zamykają

            # Tworzymy czterech specjalistycznych agentów (jak zespół ekspertów):
            # Każdy agent to jak jeden ekspert w zespole lekarzy dla przykładu
            goal_agent = agents_client.create_agent(
                model=MODEL_DEPLOYMENT,
                name="goal_agent",
                instructions=(
                    "You are 'Goal Agent'. Infer and normalize a single fitness goal from a short user input."
                ),
            )  
            # Agent #1: ROZPOZNAWACZ CELÓW
            # Jego praca: "Użytkownik mówi 'chcę schudnąć' → Agent odpowiada 'fat-loss'"
            # To jak recepcjonistka, która kieruje Cię do właściwego specjalisty

            exercise_agent = agents_client.create_agent(
                model=MODEL_DEPLOYMENT,
                name="exercise_agent",
                instructions=(
                    "You are 'Exercise Engineer'. Given a goal and available equipment, craft a concise routine."
                ),
            )  
            # Agent #2: DORADCA DS. TRENINGÓW
            # Jego praca: "Wiem że chcesz schudnąć i masz hantle → Dam Ci plan 5 ćwiczeń"
            # To jak trener personalny w siłowni

            nutrition_agent = agents_client.create_agent(
                model=MODEL_DEPLOYMENT,
                name="nutrition_agent",
                instructions=(
                    "You are 'Nutrition Nudge'. Suggest quick snack ideas and hydration tips."
                ),
            )  
            # Agent #3: DORADCA ŻYWIENIOWY
            # Jego praca: "Podsuwa Ci zdrowe przekąski i przypomina by pić wodę"
            # To jak dietetyk, który pisze listę zdrowych rzeczy do jedzenia

            safety_agent = agents_client.create_agent(
                model=MODEL_DEPLOYMENT,
                name="safety_agent",
                instructions=(
                    "You are 'Safety Sage'. Provide one short safety tip tailored to the goal."
                ),
            )  
            # Agent #4: EKSPERT BEZPIECZEŃSTWA
            # Jego praca: "Przypomina Ci ważne zasady bezpieczeństwa", np. pamiętaj o rozgrzewce

            # Łączymy wszystkich agentów w zestaw narzędzi, który będzie wykorzystywany przez głównego agenta (orchestratora)
            t_goal = ConnectedAgentTool(id=goal_agent.id, name="goal_agent", description="Determines goal")
            t_ex = ConnectedAgentTool(id=exercise_agent.id, name="exercise_agent", description="Builds routine")
            t_nu = ConnectedAgentTool(id=nutrition_agent.id, name="nutrition_agent", description="Snacks & hydration")
            t_sa = ConnectedAgentTool(id=safety_agent.id, name="safety_agent", description="Safety tip")
            # To jest "etykietowanie narzędzi"
            # Każdy agent dostaje naklejkę: "Jestem goal_agent, pomagam rozpoznawać cele"
            # Dlaczego? Bo orchestrator musi wiedzieć, którego eksperta o co zapytać

            # Tworzymy orchestratora – głównego agenta, który kieruje pracą pozostałych
            orchestrator = agents_client.create_agent(
                model=MODEL_DEPLOYMENT,
                name="fitness_orchestrator",
                instructions=(
                    "You are 'Fitness Sprint Orchestrator'. Use the connected tools to coordinate the planning process."
                ),
                tools=[t_goal.definitions[0], t_ex.definitions[0], t_nu.definitions[0], t_sa.definitions[0]],
            )  # Technicznie: orchestrator działa jak menedżer — rozdziela zadania i zbiera wyniki # Dajemy mu dostęp do WSZYSTKICH 4 agentów
             # ORCHESTRATOR = DYRYGENT
            # Jego praca: "OK, najpierw pytam Goal Agenta o cel, potem Exercise Agenta o trening,
            #              potem Nutrition Agenta o przekąski, na końcu Safety Agenta o bezpieczeństwo"
            # To jak menedżer projektu, który dzieli zadania i zbiera wyniki


            # Pytamy użytkownika o jego cel i sprzęt
            print("\n🏃 --- FitAdvisorAI --- 🏃\n")
            # Wypisujemy ładny tytuł programu
            user_goal = input("Enter your goal (e.g., lose fat, gain muscle): ").strip()
            # Pytamy: "Co chcesz osiągnąć?"
            # .strip() usuwa spacje z początku i końca
            # Użytkownik pisze: "   schudnąć   " → dostajemy "schudnąć"
            equipment = input("Available equipment (e.g., none, dumbbells): ").strip() or "none"
            # Pytamy: "Jaki masz sprzęt?"
            # Jeśli użytkownik nic nie wpisze (puste), dajemy "none"
            # To jak: "Co masz w domu?" → "" → "OK, zakładam że nic"

            # Tworzymy wątek rozmowy — miejsce, gdzie zapisywana będzie cała interakcja
            thread = agents_client.threads.create()
            user_msg = f"My goal: {user_goal}. Equipment: {equipment}. Please create my fitness plan."
            # jak czat grupowy na WhatsApp
            # Tam będą zapisywane wszystkie wiadomości między nami a agentami
            agents_client.messages.create(thread_id=thread.id, role=MessageRole.USER, content=user_msg)
            # Wysyłamy tę wiadomość do wątku
            # To jak wysłanie SMS-a: "Hej Agenci, mam zadanie dla was!"

            print("\n💡 Planning...\n")
            # Informujemy użytkownika: "Czekaj, Agenci pracują..."
            run = agents_client.runs.create_and_process(thread_id=thread.id, agent_id=orchestrator.id)
            # URUCHAMIAMY ORKIESTRATORA!
            # On teraz:
            # 1. Czyta naszą wiadomość
            # 2. Dzwoni do Goal Agenta: "Jaki to cel?"
            # 3. Dzwoni do Exercise Agenta: "Daj mi plan treningowy"
            # 4. Dzwoni do Nutrition Agenta: "Daj mi przekąski"
            # 5. Dzwoni do Safety Agenta: "Daj mi wskazówkę bezpieczeństwa"
            # 6. Zbiera wszystko w jedną odpowiedź
            if run.status == "failed":
                print("Run failed:", run.last_error)
                # Jeśli coś poszło nie tak, wypisujemy błąd
                # To jak lekarz mówi: "Nie udało mi się Cię wyleczyć, bo taka Twoja uroda xD."

            # Pobieramy wiadomości od agenta (pełen przebieg rozmowy)
            messages = agents_client.messages.list(thread_id=thread.id, order=ListSortOrder.ASCENDING)
            # Pobieramy WSZYSTKIE wiadomości z wątku (od najstarszej do najnowszej)
            # To jak przeglądanie historii czatu
            assistant_chunks = []
            # Tworzymy pustą listę, gdzie będziemy zbierać kawałki odpowiedzi
            for m in messages:
            # Dla każdej wiadomości w czacie
                if m.text_messages:
                # Jeśli wiadomość ma tekst (nie jest pusta)
                    text = m.text_messages[-1].text.value
                    # Weź ostatnią część tekstu (czasem jest kilka wersji)
                    assistant_chunks.append(text)
                    # Dodaj do naszej listy
                    print(text)
                    # Wypisz na ekran, żeby użytkownik widział co się dzieje

            combined = "\n".join(assistant_chunks)
            # Sklej wszystkie kawałki w jeden długi tekst
            # To jak łączenie kilku kartek w jeden dokument

            # Tworzymy końcowy plan i weryfikujemy dane
            parsed = {"goal": None, "reason": None, "routine": [], "nutrition": [], "safety_tip": None}
            # Przygotowujemy "pusty szablon planu"
            # To jak pusta ankieta, którą zaraz wypełnimy
            result = validate_and_fill(parsed, goal_default="fat-loss", equipment=equipment)
            # Wywołujemy naszą funkcję "kontrolera jakości"
            # Ona sprawdza i naprawia plan, żeby był kompletny
            # (Ta funkcja była wyjaśniona wcześniej!)

            # Wyświetlamy wynik w czytelnej formie
            print("\n==== Plan by FirAdvisorAI ====")
            print(pretty_json(result))
            # Wypisujemy pięknie sformatowany plan w JSON
            # To jak prezentacja wyników - ładnie, czytelnie

            # Zapisujemy plan do plików JSON i Markdown (czyli wersja komputerowa + do czytania dla człowieka)
            ts = datetime.now().strftime("%Y%m%d-%H%M%S")
            # Pobieramy obecną datę i czas w formacie: 20251016-143045
            # Dlaczego? Żeby każdy plik miał unikalną nazwę
            goal_slug = (result["goal"] or "plan").lower().replace(" ", "-")
            # Bierzemy cel (np. "Fat Loss") i robimy z niego: "fat-loss"
            # To przygotowanie nazwy pliku (bez spacji, małe litery)
            base = f"fitness_sprint_{goal_slug}_{ts}"
            # Składamy nazwę pliku: "fitness_sprint_fat-loss_20251016-143045"
            out_dir = pathlib.Path("./outputs")
            # Określamy folder gdzie zapiszemy: "./outputs"
            out_dir.mkdir(parents=True, exist_ok=True)
            # Tworzymy folder jeśli nie istnieje
            # parents=True: utwórz wszystkie potrzebne foldery
            # exist_ok=True: nie krzycz jeśli folder już istnieje

            json_path = out_dir / f"{base}.json"
            with open(json_path, "w", encoding="utf-8") as f:
                # Otwieramy plik do zapisu
                # encoding="utf-8": polskie znaki będą działać (ą, ę, ł)
                json.dump(result, f, ensure_ascii=False, indent=2)
                # Zapisujemy słownik result jako ładny JSON
                # ensure_ascii=False: pozwól na polskie znaki
                # indent=2: wcięcia 2 spacje (czytelnie)

            md_path = out_dir / f"{base}.md"
            # --- Zapisujemy w formacie Markdown (dla ludzi) ---
            with open(md_path, "w", encoding="utf-8") as f:
            # Otwieramy plik do zapisu
                f.write(pretty_json(result))
                # Zapisujemy ten sam JSON, ale w pliku .md
                # (Markdown to format który można ładnie czytać i edytować)

            print("\nFiles saved:")
            # Informujemy użytkownika gdzie zapisaliśmy pliki
            print("- JSON:", json_path.resolve())
            print("- Markdown:", md_path.resolve())

    finally:
        # Sprzątanie po zakończeniu — usuwamy agentów z Azure, by nie zużywali zasobów
        # TEN KOD WYKONA SIĘ ZAWSZE, nawet jeśli coś poszło nie tak
        # Dlaczego? Bo musimy posprzątać!
        print("\nCleaning up agents ...")
        try:
        # Próbujemy usunąć agentów (może się nie udać, ale nie chcemy przez to wysadzić programu)
            for a in [locals().get("orchestrator"), locals().get("goal_agent"), locals().get("exercise_agent"), locals().get("nutrition_agent"), locals().get("safety_agent")]:
            # Dla każdego z 5 agentów (orchestrator + 4 specjalistów)
            # locals().get() bezpiecznie sprawdza czy agent istnieje    
                if a is not None:
                # Jeśli agent został stworzony (nie jest None)
                    try:
                        agents_client.delete_agent(a.id)
                        # Usuń agenta z Azure (żeby nie zajmował miejsca i żeby kredyt na Azure się zgadzał)
                    except Exception as e:
                        print("Warning: deleting agent failed:", e)
                        # Jeśli nie udało się usunąć, wypisz ostrzeżenie
                        # (Ale nie przerywaj programu!)
        except Exception as e:
            print("Cleanup encountered an error:", e)
            # Jeśli coś poszło bardzo nie tak podczas sprzątania
        print("\nDone.")
        # Koniec!


if __name__ == "__main__":
# To jest "strażnik drzwi"
# Sprawdza: "Czy ten plik został uruchomiony bezpośrednio?"
# Jeśli TAK → uruchom funkcję run_planner()
# Jeśli NIE (ktoś zaimportował ten plik do innego programu) → nie uruchamiaj
    run_planner()  
    # Uruchamia program – tworzy agentów, planuje trening, wyświetla i zapisuje wynik
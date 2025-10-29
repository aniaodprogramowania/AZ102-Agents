# FitAdvisorAI — Multi‑Agent Workout Planner

Prosty program „asystent planu treningowego”, który w kilka chwil układa krótki, sensowny plan aktywności wraz z przekąskami i wskazówką bezpieczeństwa. Działa jak mini‑zespół ekspertów: jeden agent ustala cel, drugi układa ćwiczenia, trzeci doradza przekąski, a czwarty przypomina o bezpieczeństwie. Na koniec zapisuje gotowy plan do pliku.

---

## Spis treści
- [Co to jest i dla kogo](#co-to-jest-i-dla-kogo)
- [Jak to działa — w skrócie](#jak-to-działa--w-skrócie)
- [Wymagania](#wymagania)
- [Instalacja — krok po kroku](#instalacja--krok-po-kroku)
- [Konfiguracja \".env\"](#konfiguracja-env)
- [Uruchomienie](#uruchomienie)
- [Co zobaczysz podczas działania](#co-zobaczysz-podczas-działania)
- [Co powstaje na końcu (pliki wyjściowe)](#co-powstaje-na-końcu-pliki-wyjściowe)
- [Co się dzieje „pod maską” — po ludzku](#co-się-dzieje-pod-maską--po-ludzku)
- [Prywatność i bezpieczeństwo](#prywatność-i-bezpieczeństwo)
- [Rozwiązywanie problemów](#rozwiązywanie-problemów)
- [FAQ](#faq)

---

## Co to jest i dla kogo

**FitAdvisorAI** pomaga szybko ułożyć krótki plan ćwiczeń dostosowany do Twojego celu (np. „schudnąć”, „zbudować mięśnie”) i dostępnego sprzętu (np. „brak”, „hantle”). Jest idealny gdy:
- chcesz zacząć **tu i teraz**, bez długiego wertowania poradników,
- potrzebujesz **zwięzłego planu na dziś** (5–6 kroków + przekąski),
- wolisz **krótkie instrukcje** zamiast długich opisów.

> Jeśli z jakiegoś powodu chmura AI nie odpowie, program ma **plany awaryjne** — zawsze coś dostaniesz.

---

## Jak to działa — w skrócie

1. Program pyta Cię o **cel** i **sprzęt**.
2. Krótka orkiestra czterech „agentów” AI układa plan:
   -  *Goal Agent* — porządkuje cel (np. „fat-loss”, „muscle-gain”).
   -  *Exercise Engineer* — układa **zwięzłą** rozpiskę ćwiczeń.
   -  *Nutrition Nudge* — proponuje **szybkie przekąski** i nawodnienie.
   -  *Safety Sage* — dodaje **jedną** wskazówkę bezpieczeństwa.
3. Program **czyści i skraca** treści (maks. ~12 słów na punkt), żeby były proste.
4. Wynik zapisuje jako **czytelny plik JSON** i kopię w `.md`.

---

## Wymagania

- **Python 3.10+**
- Konto/konfiguracja dostępu do **Microsoft Azure** (usługa Azure AI Agents)  
- Zmienna środowiskowa z adresem projektu i nazwą wdrożenia modelu (w pliku `.env`).

**Biblioteki** instalowane w projekcie:
- `azure-ai-agents`, `azure-identity`, `python-dotenv` (plus standardowe moduły Pythona).

---

## Instalacja — krok po kroku

```bash
# 1) Sklonuj lub skopiuj projekt
git clone <adres_repozytorium>
cd <folder_projektu>

# 2) (Opcjonalnie) wirtualne środowisko
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 3) Zainstaluj zależności
pip install -r requirements.txt  # jeśli plik istnieje
# lub minimalnie:
pip install azure-ai-agents azure-identity python-dotenv
```

> **Uwaga:** Jeśli używasz firmowego komputera, dostęp do Azure może wymagać wcześniejszego zalogowania w przeglądarce lub `az login` w terminalu.

---

## Konfiguracja `.env`

W katalogu projektu utwórz plik `.env` i wpisz:

```ini
# Adres Twojego projektu w Azure AI (endpoint projektu/rozmów z agentami)
PROJECT_ENDPOINT=https://twoj-projekt-1234.eastus2.apps.azure.ai

# Nazwa wdrożenia modelu (jak „imię” modelu w Twoim projekcie Azure)
MODEL_DEPLOYMENT_NAME=gpt-like-model-name
```

**Skąd to wziąć?**
- `PROJECT_ENDPOINT` — z portalu Azure (Twoja usługa „AI Foundry / Agents”).
- `MODEL_DEPLOYMENT_NAME` — nazwa modelu przypisanego do agentów (np. utworzona wcześniej w Azure).


---

## Uruchomienie

```bash
python nazwapliku.py
```

Program zapyta Cię w konsoli:

- **Enter your goal** — wpisz np. `lose fat`, `gain muscle`, `endurance`.
- **Available equipment** — wpisz np. `none`, `dumbbells`, `kettlebell`.

I gotowe. 

---

## Co zobaczysz podczas działania

- Nagłówek programu i komunikat **„Planning…”** (zespół agentów pracuje).
- Krótkie komunikaty/odpowiedzi z procesu planowania.
- Na końcu — **ładnie sformatowany plan** oraz informację, gdzie zapisano pliki.

Przykładowy fragment końcowego JSON‑a (skrót):
```json
{
  "goal": "fat-loss",
  "reason": "Quick, focused session tailored to your goal.",
  "routine": [
    "5 min brisk warm-up walk",
    "3 x (30s jumping jacks, 30s rest)",
    "3 x (30s bodyweight squats, 30s rest)"
  ],
  "nutrition": [
    "Greek yogurt with berries",
    "Banana with peanut butter",
    "Protein shake with water"
  ],
  "safety_tip": "Warm up, keep good form, stop on pain.",
  "equipment": "none"
}
```

---

## Co powstaje na końcu (pliki wyjściowe)

W folderze **`./outputs`** znajdziesz dwa pliki z sygnaturą czasu, np.:

- `fitness_sprint_fat-loss_20251016-143045.json`
- `fitness_sprint_fat-loss_20251016-143045.md`

Oba zawierają ten sam plan (drugi to kopia w wygodnym do czytania formacie).

---

## Co się dzieje „pod maską” — po ludzku

Program gra rolę **dyrygenta** i prowadzi mini‑zespół:
- **Goal Agent** — *„O co Ci chodzi?”* Normalizuje cel (np. „schudnąć” → `fat-loss`).
- **Exercise Engineer** — *„Co dziś robimy?”* Układa 4–6 zwięzłych kroków treningu.
- **Nutrition Nudge** — *„Co pod ręką?”* Podsuwa 2–3 szybkie przekąski i tip nawodnienia.
- **Safety Sage** — *„Uważaj na…”* Dodaje jedną, konkretną wskazówkę bezpieczeństwa.

Na koniec program:
- **czyści** formatowanie (usuwa gwiazdki, myślniki, zbędne ozdobniki),
- **skraca** opisy do maks. ~12 słów (żeby były czytelne),
- **weryfikuje** kompletny zestaw pól (jeśli czegoś brakuje — używa planów awaryjnych),
- **zapisuje** wynik do plików.

> Dzięki planom awaryjnym nawet przy problemie z siecią zawsze dostaniesz sensowny zestaw ćwiczeń i przekąsek.

---

## Prywatność i bezpieczeństwo

- Program wysyła **tylko to, co wpiszesz** (cel i dostępny sprzęt) do usługi Azure AI w Twojej subskrypcji.
- Dane wynikowe są zapisywane **lokalnie** w folderze `./outputs`.
- Uwierzytelnianie do Azure odbywa się bez hasła, przez **`DefaultAzureCredential`** (np. zalogowane konto, `az login`, Managed Identity).

> Pamiętaj: to **szybka podpowiedź treningowa**, nie zastępuje porady lekarza czy fizjoterapeuty.

---

## Rozwiązywanie problemów

**„Set PROJECT_ENDPOINT and MODEL_DEPLOYMENT_NAME in your .env file.”**  
→ Brakuje ustawień w `.env`. Uzupełnij oba wpisy.

**Błąd logowania/połączenia do Azure**  
→ Upewnij się, że jesteś zalogowany (`az login`) i masz uprawnienia do projektu z agentami.

**Brak planu lub za mało kroków**  
→ Zadziała plan awaryjny. Sprawdź też, czy model w Azure jest poprawnie wdrożony.

**Nie widzę folderu `outputs`**  
→ Zostanie utworzony automatycznie przy pierwszym zapisie. Sprawdź uprawnienia do katalogu projektu.

---

## FAQ

**Czy muszę mieć sprzęt?**  
Nie. Wpisz `none` — plan dopasuje się do ćwiczeń bez sprzętu.

**Czy to długi trening?**  
Nie. Świadomie stawiamy na **krótką, zwięzłą sesję** (5–6 kroków).

**Czy mogę użyć tego codziennie?**  
Tak, ale traktuj to jako **start**. Z czasem warto wprowadzać urozmaicenia i dłuższe sesje.

**Czy program zapamiętuje moje dane?**  
Lokalnie zapisuje tylko **gotowy plan** w `./outputs`. Sam w sobie nic „nie śledzi”.

---

Miłego treningu! 
Ania

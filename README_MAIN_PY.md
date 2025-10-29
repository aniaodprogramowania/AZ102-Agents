# Support Agent (Azure AI Agents) 

Ten projekt zawiera aplikację terminalową (czat), która tworzy i obsługuje **agenta Azure AI Agents**
zaprojektowanego jako **agent wsparcia technicznego**. Agent potrafi **wywoływać Twoje własne funkcje Pythona**
(z pliku `user_functions.py`), aby np. utworzyć zgłoszenie serwisowe i przekazać użytkownikowi wynik.

> Główny plik: **`main.py`** — to punkt startowy aplikacji, który łączy wszystkie elementy i uruchamia pętlę rozmowy.

---

## Co robi program (ogólnie)

1. Wczytuje konfigurację z pliku **`.env`** (adres projektu i nazwa modelu).  
2. Tworzy klienta `AgentsClient` i **loguje się do Azure** za pomocą `DefaultAzureCredential`.  
3. Rejestruje Twoje **narzędzia (funkcje)** z pliku `user_functions.py`.  
4. **Tworzy agenta** z określonymi instrukcjami (scenariusz wsparcia).  
5. Uruchamia **czat w terminalu**, w którym możesz rozmawiać z agentem.  
6. Przesyła Twoje wiadomości do agenta, przetwarza je i **wyświetla odpowiedzi**.  
7. Po zakończeniu pokazuje **historię rozmowy** i **usuwa agenta** (czyszczenie zasobów).

---

## Struktura projektu

```
.
├─ main.py                 # Główny plik – punkt startowy programu
├─ user_functions.py       # Twoje własne funkcje (narzędzia) używane przez agenta
├─ .env                    # Plik z konfiguracją (lokalny, nie trafia do repozytorium)
└─ requirements.txt        # Lista zależności Pythona
```

> Plik `user_functions.py` musi istnieć. Powinien udostępniać funkcje, które agent może wywołać, np.:
> ```python
> def user_functions():
>     ...
> ```
> lub strukturę słownika/listy funkcji – zależnie od użytej wersji SDK.

---

## Wymagania wstępne

- Python **3.9+** (zalecany 3.10 lub 3.11).  
- Konto i projekt Azure z włączoną usługą **Azure AI Agents**.  
- Nazwa wdrożonego modelu dostępnego w Twoim projekcie.  
- Poprawna autoryzacja przez `DefaultAzureCredential` (np. zalogowany Azure CLI).

Dla logowania lokalnego:
```bash
az login
```

---

## Zmienne środowiskowe (`.env`)

Utwórz plik `.env` w katalogu projektu z taką zawartością:

```env
PROJECT_ENDPOINT=https://<adres-twojego-projektu>.azure.com
MODEL_DEPLOYMENT_NAME=<nazwa-twojego-modelu>
```

**`PROJECT_ENDPOINT`** – pełny adres projektu Azure, w którym działa usługa Agents.  
**`MODEL_DEPLOYMENT_NAME`** – nazwa wdrożonego modelu, którego agent ma używać.

> Nie publikuj pliku `.env` w repozytorium – dodaj go do `.gitignore`.

---

## Instalacja

Zaleca się użycie środowiska wirtualnego:

```bash
# 1) Utworzenie i aktywacja venv (macOS/Linux)
python3 -m venv .venv
source .venv/bin/activate

# (Windows PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2) Instalacja zależności
pip install -r requirements.txt
```

Przykładowy `requirements.txt`:
```txt
python-dotenv
azure-identity
azure-ai-agents
```

---

## Uruchamianie programu

W terminalu wpisz:

```bash
python main.py
```

Zobaczysz komunikat w stylu:

```
You're chatting with: support-agent (<agent-id>)
Enter a prompt (or type 'quit' to exit):
```

Wpisz wiadomość i naciśnij Enter.  
Aby zakończyć rozmowę, wpisz `quit`.  
Na końcu program pokaże **historię rozmowy** i usunie agenta.

---

## Jak agent korzysta z Twoich funkcji

- `main.py` opakowuje `user_functions` w `FunctionTool` i dodaje do `ToolSet`.  
- `enable_auto_function_calls(toolset)` pozwala agentowi **automatycznie wywoływać Twoje funkcje**, gdy uzna to za potrzebne.  
- Typowy scenariusz:
  1. Agent pyta użytkownika o **adres e-mail** i **opis problemu**.  
  2. Wywołuje funkcję (np. `create_ticket(email, description)`).  
  3. Jeśli zapisze plik, informuje użytkownika o **nazwie pliku**.

> Upewnij się, że funkcje w `user_functions.py` mają poprawne sygnatury i zwracają dane, które agent potrafi przetworzyć.

---

## Przebieg działania programu

1. Czyści ekran konsoli.  
2. Wczytuje `.env` i pobiera `PROJECT_ENDPOINT` oraz `MODEL_DEPLOYMENT_NAME`.  
3. Tworzy klienta `AgentsClient` i loguje się do Azure.  
4. Rejestruje Twoje narzędzia (`user_functions`).  
5. Tworzy agenta z instrukcjami i zestawem narzędzi.  
6. Tworzy nowy wątek rozmowy.  
7. Uruchamia pętlę:
   - pobiera dane od użytkownika,  
   - wysyła wiadomość do agenta,  
   - agent przetwarza dane i odpowiada,  
   - wyświetla odpowiedź.  
8. Po zakończeniu pokazuje historię rozmowy i usuwa agenta.

---

## Rozwiązywanie problemów

- **Run failed: <error>**
  - Sprawdź dane w `.env` (endpoint, model).  
  - Upewnij się, że jesteś zalogowany w Azure CLI (`az login`).  
  - Sprawdź, czy wdrożony model istnieje i jest dostępny.

- **Błąd logowania (`DefaultAzureCredential`)**
  - Zaloguj się ponownie przez `az login`.  
  - W środowisku CI skonfiguruj poświadczenia usługi (Service Principal).

- **Funkcja nie znaleziona / błąd wywołania**
  - Upewnij się, że `user_functions` jest poprawnie zaimportowany.  
  - Dodaj `print()` w funkcjach, żeby zobaczyć, jakie dane są przekazywane.

- **Brak odpowiedzi od agenta**
  - Sprawdź, czy agent ma poprawne instrukcje.  
  - Sprawdź, czy używany model obsługuje funkcje (function calling).

---

## Bezpieczeństwo i dobre praktyki

- Nie loguj haseł ani danych użytkowników.  
- Waliduj dane wejściowe w `user_functions.py`.  
- Dodaj obsługę błędów i timeoutów przy pracy z siecią lub plikami.  
- Aktualizuj biblioteki i blokuj wersje w `requirements.txt`.

---

## Co dalej?

- Dodaj nowe funkcje do `user_functions.py` (np. wysyłanie załączników, sprawdzanie statusu zgłoszenia).  
- Napisz testy jednostkowe.  
- Rozbuduj aplikację o prosty interfejs (np. webowy lub graficzny).  
- Zamiast usuwać agenta, możesz zapisywać jego wątek, aby kontynuować rozmowę później.

---


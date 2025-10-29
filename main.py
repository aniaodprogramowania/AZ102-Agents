# Importujemy potrzebne biblioteki z Pythona
import os                     # pozwala pracować z systemem operacyjnym (np. zmienne środowiskowe, czyszczenie konsoli)
from pathlib import Path       # ułatwia pracę ze ścieżkami do plików
from typing import Any         # do wskazywania typów danych (tu raczej nieużywane, ale może się przydać


# Importujemy funkcję do wczytywania zmiennych z pliku .env
from dotenv import load_dotenv

# Importy z biblioteki Azure AI Agents
from azure.identity import DefaultAzureCredential          # do uwierzytelniania w Azure
from azure.ai.agents import AgentsClient                   # klient do łączenia się z usługą "Agents"
from azure.ai.agents.models import FunctionTool, ToolSet, ListSortOrder, MessageRole  # różne klasy pomocnicze
from userfun2 import user_functions                  # import własnych funkcji użytkownika (Twoje narzędzia)


# Funkcja główna — punkt startowy programu

def main() -> None:
    """Entry point."""  # krótki opis funkcji – to główna część programu

    # Czyści ekran konsoli, żeby było przejrzyście
    os.system("cls" if os.name == "nt" else "clear")  # "cls" dla Windowsa, "clear" dla Linux/Mac

    # Wczytuje zmienne środowiskowe z pliku .env (np. adres serwera, nazwy modeli itp.)
    load_dotenv()
    project_endpoint = os.getenv("PROJECT_ENDPOINT")          # pobiera adres projektu z pliku .env
    model_deployment = os.getenv("MODEL_DEPLOYMENT_NAME")     # pobiera nazwę wdrożonego modelu

    # Tworzy połączenie (klienta) z usługą Azure Agents
    agent_client = AgentsClient(
        endpoint=project_endpoint,  # adres projektu w Azure
        credential=DefaultAzureCredential(  # sposób logowania (Azure automatycznie wybierze najlepszy)
            exclude_environment_credential=True,        # wyłącza logowanie przez zmienne środowiskowe
            exclude_managed_identity_credential=True,    # wyłącza logowanie przez Managed Identity
        ),
    )

    # Używamy kontekstu `with`, żeby po zakończeniu pracy wszystko zostało ładnie zamknięte
    with agent_client:
        # Tworzy "narzędzie" oparte na Twoich funkcjach (user_functions)
        functions = FunctionTool(user_functions)

        # Tworzy zestaw narzędzi (można dodać kilka)
        toolset = ToolSet()
        toolset.add(functions)  # dodaje nasze funkcje do zestawu

        # Włącza automatyczne wywoływanie funkcji przez agenta
        agent_client.enable_auto_function_calls(toolset)

        # Tworzy nowego agenta (czyli model AI z określonymi instrukcjami i narzędziami)
        agent = agent_client.create_agent(
            model=model_deployment,  # jaki model ma być używany
            name="support-agent",    # nazwa agenta
            instructions=(           # instrukcje, które opisują, jak agent ma się zachowywać
                "You are a technical support agent.\n"
                "When a user has a technical issue, you get their email address and a "
                "description of the issue. Then you use those values to submit a "
                "support ticket using the function available to you. If a file is "
                "saved, tell the user the file name."
            ),
            toolset=toolset,  # dodajemy zestaw narzędzi, żeby agent mógł z nich korzystać
        )

        # Tworzy nowy wątek rozmowy (coś jak sesja czatu)
        thread = agent_client.threads.create()
        print(f"You're chatting with: {agent.name} ({agent.id})")  # pokazuje info o agencie

        
        # Główna pętla rozmowy z użytkownikiem

        while True:
            # Pobiera tekst od użytkownika
            user_prompt = input("Enter a prompt (or type 'quit' to exit): ")
            if user_prompt.lower() == "quit":   # jeśli użytkownik wpisze "quit", to wychodzimy z programu
                break
            if len(user_prompt) == 0:           # jeśli nic nie wpisano — prosi o tekst
                print("Please enter a prompt.")
                continue

            # Wysyła wiadomość użytkownika do agenta
            agent_client.messages.create(
                thread_id=thread.id,      # ID aktualnej rozmowy
                role="user",              # rola nadawcy (użytkownik)
                content=user_prompt,      # treść wiadomości
            )

            # Tworzy i uruchamia "run" – czyli zleca modelowi przetworzenie wiadomości
            run = agent_client.runs.create_and_process(
                thread_id=thread.id,
                agent_id=agent.id,
            )

            # Sprawdza, czy nie wystąpił błąd podczas przetwarzania
            if run.status == "failed":
                print(f"Run failed: {run.last_error}")

            # Pobiera ostatnią wiadomość od agenta i wyświetla ją
            last_msg = agent_client.messages.get_last_message_text_by_role(
                thread_id=thread.id,
                role=MessageRole.AGENT,  # wiadomość wysłana przez agenta
            )
            if last_msg:
                print(f"Last Message: {last_msg.text.value}")

        
        # Po zakończeniu rozmowy — pokazuje cały zapis czatu
        
        print("\nConversation Log:\n")
        messages = agent_client.messages.list(
            thread_id=thread.id,
            order=ListSortOrder.ASCENDING,  # od najstarszych do najnowszych
        )
        for message in messages:
            if message.text_messages:  # jeśli wiadomość ma tekst
                last_text = message.text_messages[-1]  # bierzemy ostatni fragment tekstu
                print(f"{message.role}: {last_text.text.value}\n")  # wypisujemy rolę (user/agent) i treść

    
        # Sprzątanie po sobie
        
        agent_client.delete_agent(agent.id)  # usuwa agenta po zakończeniu pracy
        print("Deleted agent")


# Standardowa konstrukcja w Pythonie:
# Jeśli plik jest uruchamiany bezpośrednio (a nie importowany),
# to wykonaj funkcję main()
if __name__ == "__main__":
    main()
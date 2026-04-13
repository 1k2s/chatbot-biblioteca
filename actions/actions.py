from typing import Any, Text, Dict, List
from urllib.parse import quote # Ele transforma caracteres que não são permitidos em URLs (como espaços, acentos, /, ?, #) em representações seguras usando % seguidos por números hexadecimais.

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
import requests


class ActionBuscarPorTitulo(Action):

    def name(self) -> Text:
        return "action_buscar_por_titulo"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        titulo = next(tracker.get_latest_entity_values("titulo"), None)

        if not titulo:
            dispatcher.utter_message(response="utter_perguntar_titulo")
            return []

        url = f"https://openlibrary.org/search.json?title={quote(titulo)}"
        response = requests.get(url)
        data = response.json()

        if data["numFound"] > 0:
            livros = data["docs"][:3]
            mensagens = [
                f"{i+1}. '{livro.get('title', '')}' - {', '.join(livro.get('author_name', []))}"
                for i, livro in enumerate(livros)
            ]
            dispatcher.utter_message(text=f"Aqui estão os resultados:\n" + "\n".join(mensagens))
        else:
            dispatcher.utter_message(response="utter_erro_busca")

        return []


class ActionBuscarPorAutor(Action):

    def name(self) -> Text:
        return "action_buscar_por_autor"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        autor = next(tracker.get_latest_entity_values("autor"), None)

        if not autor:
            dispatcher.utter_message(response="utter_perguntar_autor")
            return []

        url = f"https://openlibrary.org/search.json?author={quote(autor)}"
        response = requests.get(url)
        data = response.json()

        if data["numFound"] > 0:
            livros = data["docs"][:3]
            mensagens = [
                f"{i+1}. '{livro.get('title', '')}' - {', '.join(livro.get('author_name', []))}"
                for i, livro in enumerate(livros)
            ]
            dispatcher.utter_message(text=f"Aqui estão os livros de {autor}:\n" + "\n".join(mensagens))
        else:
            dispatcher.utter_message(response="utter_erro_busca")

        return []


class ActionBuscarPorAssunto(Action):

    def name(self) -> Text:
        return "action_buscar_por_assunto"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        assunto = next(tracker.get_latest_entity_values("assunto"), None)

        if not assunto:
            dispatcher.utter_message(response="utter_perguntar_assunto")
            return []

        url = f"https://openlibrary.org/subjects/{quote(assunto)}.json"
        response = requests.get(url)
        data = response.json()

        livros = data.get("works", [])[:3]
        if livros:
            mensagens = [
                f"{i+1}. '{livro.get('title', '')}' - {', '.join(a.get('name', '') for a in livro.get('authors', []))}"
                for i, livro in enumerate(livros)
            ]
            dispatcher.utter_message(text=f"Aqui estão os livros sobre '{assunto}':\n" + "\n".join(mensagens))
        else:
            dispatcher.utter_message(response="utter_erro_busca")

        return []

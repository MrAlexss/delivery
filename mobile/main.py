import requests

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label

class DeliveryAPI:

    def __init__(
        self,
        base_url
    ):

        self.base_url = base_url

    def restaurantes(self):

        resposta = requests.get(
            f"{self.base_url}/restaurantes",
            timeout=3
        )

        resposta.raise_for_status()

        return resposta.json()

    def cardapio(
        self,
        restaurante_id
    ):

        resposta = requests.get(
            f"{self.base_url}"
            f"/restaurantes/"
            f"{restaurante_id}"
            f"/cardapio",
            timeout=3
        )

        resposta.raise_for_status()

        return resposta.json()

    def acompanhar_pedido(
        self,
        pedido_id
    ):

        resposta = requests.get(
            f"{self.base_url}"
            f"/pedidos/{pedido_id}",
            timeout=5
        )

        resposta.raise_for_status()

        return resposta.json()

class DeliveryController:

    def __init__(
        self,
        view,
        api
    ):

        self.view = view
        self.api = api

    def carregar_restaurantes(self):

        try:

            restaurantes = (
                self.api.restaurantes()
            )

            self.view.exibir_restaurantes(
                restaurantes
            )

        except Exception:

            self.view.exibir_erro(
                "Não foi possível "
                "carregar restaurantes."
            )

    def acompanhar(
        self,
        pedido_id
    ):

        pedido = (
            self.api.acompanhar_pedido(
                pedido_id
            )
        )

        self.view.exibir_status(
            pedido["status"]
        )

class DeliveryView(BoxLayout):

    def __init__(self, **kwargs):

        super().__init__(
            orientation="vertical",
            **kwargs
        )

        self.titulo = Label(
            text="Delivery"
        )

        self.resultado = Label(
            text=""
        )

        botao = Button(
            text="Restaurantes"
        )

        botao.bind(
            on_press=lambda x:
            self.controller
            .carregar_restaurantes()
        )

        self.add_widget(
            self.titulo
        )

        self.add_widget(
            botao
        )

        self.add_widget(
            self.resultado
        )

    def exibir_restaurantes(
        self,
        restaurantes
    ):

        nomes = [
            r["nome"]
            for r in restaurantes
        ]

        self.resultado.text = (
            "\n".join(nomes)
        )

    def exibir_status(
        self,
        status
    ):

        self.resultado.text = (
            f"Status: {status}"
        )

    def exibir_erro(
        self,
        mensagem
    ):

        self.resultado.text = mensagem

class DeliveryApp(App):

    def build(self):

        view = DeliveryView()

        api = DeliveryAPI(
            "https://api.meudelivery.com"
        )

        controller = DeliveryController(
            view,
            api
        )

        view.controller = controller

        return view


DeliveryApp().run()


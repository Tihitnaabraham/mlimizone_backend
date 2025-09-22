from django.test import TestCase
from django.urls import reverse
from .models import USSDSession, CropListing

class USSDCallbackTest(TestCase):

    def setUp(self):
        self.url = reverse('ussd-callback') 

    def post_ussd(self, text, session_id='12345', phone='255700000000'):
        return self.client.post(self.url, data={
            'sessionId': session_id,
            'phoneNumber': phone,
            'text': text,
        })

    def test_initial_menu(self):
        response = self.post_ussd('')
        self.assertContains(response, "Welcome to MlimiZone Farmers")
        self.assertIn("1. See market prices", response.content.decode())

    def test_go_to_market_prices_and_back(self):
        response = self.post_ussd('1')
        self.assertContains(response, "Select City")
        self.assertIn("0. Back", response.content.decode())

        response = self.post_ussd('0')
        self.assertContains(response, "Welcome to MlimiZone Farmers")

    def test_sell_produce_and_back(self):
        response = self.post_ussd('2')
        self.assertContains(response, "Select crop")
        self.assertIn("0. Back", response.content.decode())

        response = self.post_ussd('0')
        self.assertContains(response, "Welcome to MlimiZone Farmers")

    def test_enter_quantity_and_back(self):

        self.post_ussd('2')
        response = self.post_ussd('2*1')
        self.assertContains(response, "Enter quantity in KG")
        self.assertIn("0. Back", response.content.decode())

        response = self.post_ussd('2*0')
        self.assertContains(response, "Select crop")
        self.assertIn("0. Back", response.content.decode())


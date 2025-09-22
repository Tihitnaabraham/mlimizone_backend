from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from .models import USSDSession, CropListing
import logging

logger = logging.getLogger(__name__)

MARKET_PRICES = {
    'Beans': 500,
    'Maize': 2000,
    'Rice': 700,
    'Groundnut': 1500,
}

@csrf_exempt
def farmer_ussd_callback(request):
    try:
        if request.method != 'POST':
            return HttpResponse("Method Not Allowed", status=405)

        session_id = request.POST.get('sessionId', '')
        phone_number = request.POST.get('phoneNumber', '').strip()
        text = request.POST.get('text', '')

        try:
            session = USSDSession.objects.get(session_id=session_id)
            session_data = session.data or {'level': 1}
        except USSDSession.DoesNotExist:
            session_data = {'level': 1}
            session = USSDSession.objects.create(session_id=session_id, phone_number=phone_number, data=session_data)

        inputs = text.split('*') if text else ['']

        level = session_data.get('level', 1)

        if level == 1:
            if not text:
                response = "CON Welcome to MlimiZone Farmers\n1. See market prices\n2. Sell your produce"
            elif inputs[0] == '1':
                session_data['level'] = 11
                response = "CON Select City:\n1. Limbe\n2. Lilongwe\n0. Back"
            elif inputs[0] == '2':
                session_data['level'] = 21
                response = "CON Select crop:\n1. Maize\n2. Beans\n3. Rice\n4. Groundnut\n0. Back"
            else:
                response = "END Invalid option."
                USSDSession.objects.filter(session_id=session_id).delete()

        elif level == 11:
            if inputs[-1] == '0':
                session_data['level'] = 1
                response = "CON Welcome to MlimiZone Farmers\n1. See market prices\n2. Sell your produce"
            else:
                city_map = {'1': 'Limbe', '2': 'Lilongwe'}
                selected_city = city_map.get(inputs[-1])
                if selected_city:
                    prices_str = "\n".join([f"{crop} - {price} MWK" for crop, price in MARKET_PRICES.items()])
                    response = f"END Market prices in {selected_city}:\n{prices_str}"
                    USSDSession.objects.filter(session_id=session_id).delete()
                else:
                    response = "END Invalid city option."
                    USSDSession.objects.filter(session_id=session_id).delete()

        elif level == 21:
            if inputs[-1] == '0':
                session_data['level'] = 1
                response = "CON Welcome to MlimiZone Farmers\n1. See market prices\n2. Sell your produce"
            else:
                crop_map = {'1': 'Maize', '2': 'Beans', '3': 'Rice', '4': 'Groundnut'}
                selected_crop = crop_map.get(inputs[-1])
                if selected_crop:
                    session_data['crop'] = selected_crop
                    session_data['level'] = 22
                    response = f"CON Enter quantity in KG for {selected_crop}:\n0. Back"
                else:
                    response = "END Invalid crop option."
                    USSDSession.objects.filter(session_id=session_id).delete()

        elif level == 22:
            if inputs[-1] == '0':
                session_data['level'] = 21
                response = "CON Select crop:\n1. Maize\n2. Beans\n3. Rice\n4. Groundnut\n0. Back"
            else:
                if len(inputs) >= 2:
                    try:
                        quantity = float(inputs[-1])
                        crop = session_data.get('crop')
                        price = MARKET_PRICES.get(crop, 0)
                        total_price = quantity * price

                        CropListing.objects.create(
                            farmer_phone=phone_number,
                            crop=crop,
                            quantity=quantity,
                            price_per_kg=price
                        )
                        response = f"END You have listed {quantity} KG of {crop} at {price} MWK/kg.\nTotal price: {total_price} MWK."
                        USSDSession.objects.filter(session_id=session_id).delete()
                    except ValueError:
                        response = f"CON Invalid quantity. Enter quantity in KG:\n0. Back"
                else:
                    response = "CON Enter quantity in KG:\n0. Back"

        else:
            response = "END Invalid session state."
            USSDSession.objects.filter(session_id=session_id).delete()
        if 'END' not in response:
            session.data = session_data
            session.save()

        logger.info(f"Sending response: {response}")
        return HttpResponse(response, content_type='text/plain')

    except Exception as e:
        logger.error(f"Error in USSD callback: {e}")
        USSDSession.objects.filter(session_id=session_id).delete()
        return HttpResponse("END Session error", status=500)

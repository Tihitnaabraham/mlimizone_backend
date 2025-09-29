from rest_framework.views import APIView
from rest_framework.response import Response
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Croplisting, Cart, Order, Payment, MarketPrice, Crop, User, USSDSession
from decimal import Decimal
from django_daraja.mpesa.core import MpesaClient
import logging

logger = logging.getLogger(__name__)

class USSDView(APIView):
    permission_classes = []

    def post(self, request, *args, **kwargs):
        logger.info(f"Received request: {request.data or request.POST}")
        session_id = request.data.get('sessionId') or request.POST.get('sessionId')
        service_code = request.data.get('serviceCode') or request.POST.get('serviceCode')
        phone = request.data.get('phoneNumber') or request.POST.get('phoneNumber')
        text = (request.data.get('text') or request.POST.get('text') or '').strip()
        logger.info(f"Parsed: sessionId={session_id}, serviceCode={service_code}, phoneNumber={phone}, text={text}")
        parts = text.split('*') if text else []

        if parts and parts[-1] == '0':
            parts = parts[:-1]

        user = User.objects.filter(phone_number=phone).first()

        if not user:
            return self.handle_registration(parts, phone, session_id)

        if user.role == 'farmer':
            return farmer_ussd_callback(request)
        elif user.role == 'wholesaler':
            return wholesaler_ussd_callback(request)
        else:
            return Response('END Role not supported.', content_type='text/plain')

    def handle_registration(self, parts, phone, session_id):
        try:
            session = USSDSession.objects.get(session_id=session_id)
            session_data = session.data or {'level': 'reg_1'}
        except USSDSession.DoesNotExist:
            session_data = {'level': 'reg_1'}
            session = USSDSession.objects.create(session_id=session_id, phone_number=phone, data=session_data)

        if session_data['level'] == 'reg_1':
            if len(parts) == 0:
                response = "CON Welcome to MlimiZone. Register as:\n1. Farmer\n2. Wholesaler"
            else:
                role_choice = parts[0]
                if role_choice not in ['1', '2']:
                    response = "CON Invalid choice.\n1. Farmer\n2. Wholesaler"
                else:
                    session_data['level'] = 'reg_2'
                    session_data['role_choice'] = role_choice
                    response = "CON Enter your full name:"
                    session.data = session_data
                    session.save()
        elif session_data['level'] == 'reg_2':
            if len(parts) < 2:
                response = "CON Enter your full name:"
            else:
                name = parts[1].strip()
                session_data['name'] = name
                session_data['level'] = 'reg_3'
                response = "CON Enter your location:"
                session.data = session_data
                session.save()
        elif session_data['level'] == 'reg_3':
            if len(parts) < 3:
                response = "CON Enter your location:"
            else:
                location = parts[2].strip().upper()
                role_choice = session_data.get('role_choice')
                name = session_data.get('name')
                role = 'farmer' if role_choice == '1' else 'wholesaler'
                User.objects.create(name=name, role=role, location=location, phone_number=phone)
                USSDSession.objects.filter(session_id=session_id).delete()
                if role == 'farmer':
                    return farmer_ussd_callback(self.request)
                else:
                    return wholesaler_ussd_callback(self.request)

        if 'END' not in response:
            session.data = session_data
            session.save()
        return Response(response, content_type='text/plain')

@csrf_exempt
def farmer_ussd_callback(request):
    try:
        if request.method != 'POST':
            return HttpResponse("Method Not Allowed", status=405)

        session_id = request.POST.get('sessionId', '')
        phone_number = request.POST.get('phoneNumber', '').strip()
        text = request.POST.get('text', '').strip()
        inputs = text.split('*') if text else ['']

        try:
            session = USSDSession.objects.get(session_id=session_id)
            session_data = session.data or {'level': 1, 'previous_levels': []}
        except USSDSession.DoesNotExist:
            session_data = {'level': 1, 'previous_levels': []}
            session = USSDSession.objects.create(session_id=session_id, phone_number=phone_number, data=session_data)

        if Crop.objects.count() == 0:
            Crop.objects.bulk_create([
                Crop(crop_name='Beans'),
                Crop(crop_name='Maize'),
                Crop(crop_name='Peas'),
            ])

        if MarketPrice.objects.count() == 0:
            beans = Crop.objects.get(crop_name='Beans')
            maize = Crop.objects.get(crop_name='Maize')
            peas = Crop.objects.get(crop_name='Peas')
            MarketPrice.objects.bulk_create([
                MarketPrice(crop=beans, location='Limbe', price_per_unit=Decimal('500.00')),
                MarketPrice(crop=maize, location='Limbe', price_per_unit=Decimal('2000.00')),
                MarketPrice(crop=peas, location='Limbe', price_per_unit=Decimal('700.00')),
                MarketPrice(crop=beans, location='Lilongwe', price_per_unit=Decimal('550.00')),
                MarketPrice(crop=maize, location='Lilongwe', price_per_unit=Decimal('2100.00')),
                MarketPrice(crop=peas, location='Lilongwe', price_per_unit=Decimal('750.00')),
            ])

        level = session_data.get('level', 1)

        if level == 1:
            if not text:
                response = "CON Welcome to MlimiZone Farmers\n1. See market prices\n2. List your produce"
            elif inputs[0] == '1':
                session_data['previous_levels'].append(1)
                session_data['level'] = 11
                response = "CON Select City:\n1. Limbe\n2. Lilongwe\n0. Back"
            elif inputs[0] == '2':
                session_data['previous_levels'].append(1)
                session_data['level'] = 21
                response = "CON Select crop:\n1. Beans\n2. Maize\n3. Peas\n0. Back"
            elif inputs[0] == '00':
                session_data['level'] = 1
                session_data['previous_levels'] = []
                response = "CON Welcome to MlimiZone Farmers\n1. See market prices\n2. List your produce"
            else:
                response = "END Invalid option."
                USSDSession.objects.filter(session_id=session_id).delete()

        elif level == 11:
            if inputs[-1] == '0':
                session_data['level'] = session_data['previous_levels'].pop() if session_data['previous_levels'] else 1
                response = "CON Welcome to MlimiZone Farmers\n1. See market prices\n2. List your produce\n00. Main menu"
            elif inputs[-1] == '00':
                session_data['level'] = 1
                session_data['previous_levels'] = []
                response = "CON Welcome to MlimiZone Farmers\n1. See market prices\n2. List your produce\n00. Main menu"
            else:
                city_map = {'1': 'Limbe', '2': 'Lilongwe'}
                selected_city = city_map.get(inputs[-1])
                if selected_city:
                    prices = MarketPrice.objects.filter(location=selected_city).order_by('crop__crop_name')
                    if not prices:
                        response = f"END No market prices available for {selected_city}."
                    else:
                        prices_str = "\n".join([f"{price.crop.crop_name} - {price.price_per_unit} MWK" for price in prices])
                        response = f"CON Market prices in {selected_city}:\n{prices_str}\n0. Back\n00. Main menu"
                        session_data['previous_levels'].append(11)
                        session_data['level'] = 12
                else:
                    response = "END Invalid city option."
                    USSDSession.objects.filter(session_id=session_id).delete()

        elif level == 12:
            if inputs[-1] == '0':
                session_data['level'] = session_data['previous_levels'].pop() if session_data['previous_levels'] else 1
                response = "CON Select City:\n1. Limbe\n2. Lilongwe\n0. Back\n00. Main menu"
            elif inputs[-1] == '00':
                session_data['level'] = 1
                session_data['previous_levels'] = []
                response = "CON Welcome to MlimiZone Farmers\n1. See market prices\n2. List your produce\n00. Main menu"
            else:
                response = "END Invalid option."
                USSDSession.objects.filter(session_id=session_id).delete()

        elif level == 21:
            if inputs[-1] == '0':
                session_data['level'] = session_data['previous_levels'].pop() if session_data['previous_levels'] else 1
                response = "CON Welcome to MlimiZone Farmers\n1. See market prices\n2. List your produce\n00. Main menu"
            elif inputs[-1] == '00':
                session_data['level'] = 1
                session_data['previous_levels'] = []
                response = "CON Welcome to MlimiZone Farmers\n1. See market prices\n2. List your produce\n00. Main menu"
            else:
                crop_map = {'1': 'Beans', '2': 'Maize', '3': 'Peas'}
                selected_crop = crop_map.get(inputs[-1])
                if selected_crop:
                    session_data['crop'] = selected_crop
                    session_data['previous_levels'].append(21)
                    session_data['level'] = 22
                    response = f"CON Enter quantity in KG for {selected_crop}:\n0. Back\n00. Main menu"
                else:
                    response = "END Invalid crop option."
                    USSDSession.objects.filter(session_id=session_id).delete()

        elif level == 22:
            if inputs[-1] == '0':
                session_data['level'] = session_data['previous_levels'].pop() if session_data['previous_levels'] else 1
                response = "CON Select crop:\n1. Beans\n2. Maize\n3. Peas\n0. Back\n00. Main menu"
            elif inputs[-1] == '00':
                session_data['level'] = 1
                session_data['previous_levels'] = []
                response = "CON Welcome to MlimiZone Farmers\n1. See market prices\n2. List your produce\n00. Main menu"
            else:
                try:
                    quantity = float(inputs[-1])
                    crop = session_data.get('crop')
                    price = MarketPrice.objects.filter(crop__crop_name=crop, location='Limbe').first()
                    price_per_kg = price.price_per_unit if price else Decimal('0.00')
                    user = User.objects.get(phone_number=phone_number)
                    Croplisting.objects.create(
                        farmer=user,
                        crop=crop,
                        quantity=quantity,
                        price_per_kg=price_per_kg
                    )
                    total_price = quantity * float(price_per_kg)
                    response = f"END You have listed {quantity} KG of {crop} at {price_per_kg} MWK/kg.\nTotal price: {total_price} MWK."
                    USSDSession.objects.filter(session_id=session_id).delete()
                except ValueError:
                    response = f"CON Invalid quantity. Enter quantity in KG for {session_data.get('crop')}:\n0. Back\n00. Main menu"

        else:
            response = "END Invalid session state."
            USSDSession.objects.filter(session_id=session_id).delete()

        if 'END' not in response:
            session.data = session_data
            session.save()

        logger.info(f"Sending response: {response}")
        return HttpResponse(response, content_type='text/plain')

    except Exception as e:
        logger.error(f"Error in farmer_ussd_callback: {e}")
        USSDSession.objects.filter(session_id=session_id).delete()
        return HttpResponse("END Session error", status=500)

@csrf_exempt
def wholesaler_ussd_callback(request):
    try:
        if request.method != 'POST':
            logger.warning(f"Invalid request method: {request.method}")
            return HttpResponse("Method Not Allowed", status=405)

        session_id = request.POST.get('sessionId', '')
        phone_number = request.POST.get('phoneNumber', '').strip()
        service_code = request.POST.get('serviceCode', '')
        text = request.POST.get('text', '').strip()
        inputs = text.split('*') if text else ['']

        logger.info(f"Received USSD request: sessionId={session_id}, phoneNumber={phone_number}, serviceCode={service_code}, text={text}")

        try:
            session = USSDSession.objects.get(session_id=session_id)
            session_data = session.data or {'level': 1, 'previous_levels': []}
        except USSDSession.DoesNotExist:
            session_data = {'level': 1, 'previous_levels': []}
            session = USSDSession.objects.create(session_id=session_id, phone_number=phone_number, data=session_data)

        if Crop.objects.count() == 0:
            Crop.objects.bulk_create([
                Crop(crop_name='Beans'),
                Crop(crop_name='Maize'),
                Crop(crop_name='Peas'),
            ])

        if MarketPrice.objects.count() == 0:
            beans = Crop.objects.get(crop_name='Beans')
            maize = Crop.objects.get(crop_name='Maize')
            peas = Crop.objects.get(crop_name='Peas')
            MarketPrice.objects.bulk_create([
                MarketPrice(crop=beans, location='Limbe', price_per_unit=Decimal('500.00')),
                MarketPrice(crop=maize, location='Limbe', price_per_unit=Decimal('2000.00')),
                MarketPrice(crop=peas, location='Limbe', price_per_unit=Decimal('700.00')),
                MarketPrice(crop=beans, location='Lilongwe', price_per_unit=Decimal('550.00')),
                MarketPrice(crop=maize, location='Lilongwe', price_per_unit=Decimal('2100.00')),
                MarketPrice(crop=peas, location='Lilongwe', price_per_unit=Decimal('750.00')),
            ])

        if Croplisting.objects.filter(booked=False).count() == 0:
            Croplisting.objects.all().delete()
            user = User.objects.filter(phone_number='+254789234566', role='farmer').first()
            if not user:
                user = User.objects.create(name="Test Farmer", role="farmer", location="Limbe", phone_number="+254789234566")
            Croplisting.objects.create(farmer=user, crop='Beans', quantity=50, price_per_kg=700)
            Croplisting.objects.create(farmer=user, crop='Beans', quantity=30, price_per_kg=500)
            Croplisting.objects.create(farmer=user, crop='Beans', quantity=70, price_per_kg=900)
            Croplisting.objects.create(farmer=user, crop='Maize', quantity=100, price_per_kg=2000)
            Croplisting.objects.create(farmer=user, crop='Maize', quantity=150, price_per_kg=3000)
            Croplisting.objects.create(farmer=user, crop='Peas', quantity=40, price_per_kg=700)
            Croplisting.objects.create(farmer=user, crop='Peas', quantity=70, price_per_kg=1000)

        if session_data.get('level') == 1:
            if not text:
                response = "CON Welcome to MlimiZone Wholesaler\n1. See market prices\n2. Book produce\n3. Pay for orders"
            elif inputs[0] == '1':
                session_data['previous_levels'].append(1)
                session_data['level'] = 1.1
                response = "CON Select a location for market prices:\n1. Limbe\n2. Lilongwe\n0. Back"
            elif inputs[0] == '2':
                session_data['previous_levels'].append(1)
                session_data['level'] = 2
                response = "CON Which crop do you want to buy?\n1. Beans\n2. Maize\n3. Peas\n0. Back"
            elif inputs[0] == '3':
                session_data['previous_levels'].append(1)
                session_data['level'] = 5
                user = User.objects.get(phone_number=phone_number)
                orders = Order.objects.filter(wholesaler=user, status='booked')
                if not orders:
                    response = "END You have no booked orders."
                    USSDSession.objects.filter(session_id=session_id).delete()
                else:
                    session_data['orders'] = [order.id for order in orders]
                    order_list = "\n".join([f"{i+1}. {order.croplisting.crop} from {order.croplisting.farmer.phone_number} - {order.croplisting.quantity} KG" for i, order in enumerate(orders)])
                    response = f"CON Your booked orders:\n{order_list}\n0. Back\n00. Main menu"
            elif inputs[0] == '00':
                session_data['level'] = 1
                session_data['previous_levels'] = []
                response = "CON Welcome to MlimiZone Wholesaler\n1. See market prices\n2. Book produce\n3. Pay for orders\n00. Main menu"
            else:
                response = "END Invalid option"
                USSDSession.objects.filter(session_id=session_id).delete()

        elif session_data.get('level') == 1.1:
            if inputs[-1] == '0':
                session_data['level'] = session_data['previous_levels'].pop() if session_data['previous_levels'] else 1
                response = "CON Welcome to MlimiZone Wholesaler\n1. See market prices\n2. Book produce\n3. Pay for orders\n00. Main menu"
            elif inputs[-1] == '00':
                session_data['level'] = 1
                session_data['previous_levels'] = []
                response = "CON Welcome to MlimiZone Wholesaler\n1. See market prices\n2. Book produce\n3. Pay for orders\n00. Main menu"
            else:
                location_map = {'1': 'Limbe', '2': 'Lilongwe'}
                if inputs[-1] in location_map:
                    session_data['location'] = location_map[inputs[-1]]
                    session_data['previous_levels'].append(1.1)
                    session_data['level'] = 1.2
                    prices = MarketPrice.objects.filter(location=session_data['location']).order_by('crop__crop_name')
                    if not prices:
                        response = f"END No market prices available for {session_data['location']}."
                        USSDSession.objects.filter(session_id=session_id).delete()
                    else:
                        price_list = "\n".join([f"{price.crop.crop_name} - {price.price_per_unit} MWK" for price in prices])
                        response = f"CON Market prices in {session_data['location']}:\n{price_list}\n0. Back\n00. Main menu"
                else:
                    response = "END Invalid location"
                    USSDSession.objects.filter(session_id=session_id).delete()

        elif session_data.get('level') == 1.2:
            if inputs[-1] == '0':
                session_data['level'] = session_data['previous_levels'].pop() if session_data['previous_levels'] else 1
                response = "CON Select a location for market prices:\n1. Limbe\n2. Lilongwe\n0. Back\n00. Main menu"
            elif inputs[-1] == '00':
                session_data['level'] = 1
                session_data['previous_levels'] = []
                response = "CON Welcome to MlimiZone Wholesaler\n1. See market prices\n2. Book produce\n3. Pay for orders\n00. Main menu"
            else:
                response = "END Invalid option"
                USSDSession.objects.filter(session_id=session_id).delete()

        elif session_data.get('level') == 2:
            if inputs[-1] == '0':
                session_data['level'] = session_data['previous_levels'].pop() if session_data['previous_levels'] else 1
                response = "CON Welcome to MlimiZone Wholesaler\n1. See market prices\n2. Book produce\n3. Pay for orders\n00. Main menu"
            elif inputs[-1] == '00':
                session_data['level'] = 1
                session_data['previous_levels'] = []
                response = "CON Welcome to MlimiZone Wholesaler\n1. See market prices\n2. Book produce\n3. Pay for orders\n00. Main menu"
            else:
                crop_map = {'1': 'Beans', '2': 'Maize', '3': 'Peas'}
                if inputs[-1] in crop_map:
                    session_data['crop'] = crop_map[inputs[-1]]
                    session_data['previous_levels'].append(2)
                    session_data['level'] = 3
                    listings = Croplisting.objects.filter(crop=session_data['crop'], booked=False)
                    if not listings:
                        response = f"END No available {session_data['crop']} listings."
                        USSDSession.objects.filter(session_id=session_id).delete()
                    else:
                        session_data['listings'] = [listing.id for listing in listings]
                        listing_str = "\n".join(
                            [f"{i+1}. {listing.farmer.phone_number} - {listing.quantity} KG at {listing.price_per_kg} MWK, total {listing.quantity * listing.price_per_kg} MWK"
                             for i, listing in enumerate(listings)])
                        response = f"CON Available {session_data['crop']} for sale:\n{listing_str}\n0. Back\n00. Main menu"
                else:
                    response = "END Invalid crop selection"
                    USSDSession.objects.filter(session_id=session_id).delete()

        elif session_data.get('level') == 3:
            if inputs[-1] == '0':
                session_data['level'] = session_data['previous_levels'].pop() if session_data['previous_levels'] else 1
                response = "CON Which crop do you want to buy?\n1. Beans\n2. Maize\n3. Peas\n0. Back\n00. Main menu"
            elif inputs[-1] == '00':
                session_data['level'] = 1
                session_data['previous_levels'] = []
                response = "CON Welcome to MlimiZone Wholesaler\n1. See market prices\n2. Book produce\n3. Pay for orders\n00. Main menu"
            else:
                try:
                    selection = int(inputs[-1]) - 1
                    if 0 <= selection < len(session_data.get('listings', [])):
                        listing_id = session_data['listings'][selection]
                        listing = Croplisting.objects.get(id=listing_id)
                        session_data['selected_listing'] = listing_id
                        session_data['previous_levels'].append(3)
                        session_data['level'] = 4
                        response = f"CON Confirm booking for {listing.crop} from {listing.farmer.phone_number} - {listing.quantity} KG at {listing.price_per_kg} MWK?\n1. Yes\n2. No\n0. Back\n00. Main menu"
                    else:
                        response = "END Invalid selection"
                        USSDSession.objects.filter(session_id=session_id).delete()
                except ValueError:
                    response = "END Invalid input"
                    USSDSession.objects.filter(session_id=session_id).delete()

        elif session_data.get('level') == 4:
            if inputs[-1] == '0':
                session_data['level'] = session_data['previous_levels'].pop() if session_data['previous_levels'] else 1
                listings = Croplisting.objects.filter(crop=session_data.get('crop', 'Beans'), booked=False)
                if not listings:
                    response = f"END No available {session_data.get('crop', 'Beans')} listings."
                    USSDSession.objects.filter(session_id=session_id).delete()
                else:
                    session_data['listings'] = [listing.id for listing in listings]
                    listing_str = "\n".join(
                        [f"{i+1}. {listing.farmer.phone_number} - {listing.quantity} KG at {listing.price_per_kg} MWK, total {listing.quantity * listing.price_per_kg} MWK"
                         for i, listing in enumerate(listings)])
                    response = f"CON Available {session_data.get('crop', 'Beans')} for sale:\n{listing_str}\n0. Back\n00. Main menu"
            elif inputs[-1] == '00':
                session_data['level'] = 1
                session_data['previous_levels'] = []
                response = "CON Welcome to MlimiZone Wholesaler\n1. See market prices\n2. Book produce\n3. Pay for orders\n00. Main menu"
            else:
                if inputs[-1] == '1':
                    listing_id = session_data.get('selected_listing')
                    if listing_id:
                        listing = Croplisting.objects.get(id=listing_id)
                        user = User.objects.get(phone_number=phone_number)
                        listing.booked = True
                        listing.save()
                        Order.objects.create(wholesaler=user, croplisting=listing, status='booked')
                        response = "END Booking successful. Go to Pay to complete payment."
                    else:
                        response = "END Error booking."
                    USSDSession.objects.filter(session_id=session_id).delete()
                else:
                    response = "END Booking cancelled."
                    USSDSession.objects.filter(session_id=session_id).delete()

        elif session_data.get('level') == 5:
            if inputs[-1] == '0':
                session_data['level'] = session_data['previous_levels'].pop() if session_data['previous_levels'] else 1
                response = "CON Welcome to MlimiZone Wholesaler\n1. See market prices\n2. Book produce\n3. Pay for orders\n00. Main menu"
            elif inputs[-1] == '00':
                session_data['level'] = 1
                session_data['previous_levels'] = []
                response = "CON Welcome to MlimiZone Wholesaler\n1. See market prices\n2. Book produce\n3. Pay for orders\n00. Main menu"
            else:
                try:
                    selection = int(inputs[-1]) - 1
                    if 0 <= selection < len(session_data.get('orders', [])):
                        order_id = session_data['orders'][selection]
                        order = Order.objects.get(id=order_id)
                        session_data['selected_order'] = order_id
                        session_data['previous_levels'].append(5)
                        session_data['level'] = 6
                        response = f"CON Pay for {order.croplisting.crop} from {order.croplisting.farmer.phone_number} - {order.croplisting.quantity} KG ({order.croplisting.quantity * order.croplisting.price_per_kg} MWK)?\n1. Yes\n2. No\n0. Back\n00. Main menu"
                    else:
                        response = "END Invalid selection"
                        USSDSession.objects.filter(session_id=session_id).delete()
                except ValueError:
                    response = "END Invalid input"
                    USSDSession.objects.filter(session_id=session_id).delete()

        elif session_data.get('level') == 6:
            if inputs[-1] == '0':
                session_data['level'] = session_data['previous_levels'].pop() if session_data['previous_levels'] else 1
                user = User.objects.get(phone_number=phone_number)
                orders = Order.objects.filter(wholesaler=user, status='booked')
                if not orders:
                    response = "END You have no booked orders."
                    USSDSession.objects.filter(session_id=session_id).delete()
                else:
                    session_data['orders'] = [order.id for order in orders]
                    order_list = "\n".join([f"{i+1}. {order.croplisting.crop} from {order.croplisting.farmer.phone_number} - {order.croplisting.quantity} KG" for i, order in enumerate(orders)])
                    response = f"CON Your booked orders:\n{order_list}\n0. Back\n00. Main menu"
            elif inputs[-1] == '00':
                session_data['level'] = 1
                session_data['previous_levels'] = []
                response = "CON Welcome to MlimiZone Wholesaler\n1. See market prices\n2. Book produce\n3. Pay for orders\n00. Main menu"
            else:
                if inputs[-1] == '1':
                    order_id = session_data.get('selected_order')
                    if order_id:
                        order = Order.objects.get(id=order_id)
                        amount = int(order.croplisting.quantity * order.croplisting.price_per_kg)
                        phone = phone_number
                        account_reference = f"Order{order_id}"
                        transaction_desc = "Payment for MlimiZone order"
                        callback_url = "https://yourdomain.com/api/mpesa/callback"
                        mpesa_client = MpesaClient()
                        response_stk = mpesa_client.stk_push(phone, amount, account_reference, transaction_desc, callback_url)


                        if response_stk.response_code == '0':
                            response = ("CON Payment prompt sent to your phone. "
                                        "Please enter your M-Pesa PIN to complete the payment.\n"
                                        "Enter 0 to cancel or wait for confirmation.")
                            session_data['level'] = 7
                            session_data['checkout_request_id'] = response_stk.checkout_request_id
                            session.save()
                        else:
                            response = f"END Payment initiation failed: {response_stk.response_description}"
                            USSDSession.objects.filter(session_id=session_id).delete()

                    else:
                        response = "END Error processing payment."
                        USSDSession.objects.filter(session_id=session_id).delete()
                else:
                    response = "END Payment cancelled."
                    USSDSession.objects.filter(session_id=session_id).delete()

        if 'END' not in response:
            session.data = session_data
            session.save()

        logger.info(f"Sending response: {response}")
        return HttpResponse(response, content_type='text/plain')

    except Exception as e:
        logger.error(f"Error in wholesaler_ussd_callback: {str(e)}")
        try:
            USSDSession.objects.filter(session_id=session_id).delete()
        except Exception as cleanup_error:
            logger.error(f"Error cleaning up session: {str(cleanup_error)}")
        return HttpResponse("END Session error", status=500)

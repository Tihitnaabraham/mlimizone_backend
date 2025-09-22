from rest_framework.views import APIView
from rest_framework.response import Response
from .models import User

class USSDView(APIView):
    permission_classes = []

    def post(self, request, *args, **kwargs):
        session_id = request.data.get('sessionId') or request.POST.get('sessionId')
        service_code = request.data.get('serviceCode') or request.POST.get('serviceCode')
        phone = request.data.get('phoneNumber') or request.POST.get('phoneNumber')
        text = request.data.get('text') or request.POST.get('text') 
        text = text.strip()
        parts = text.split('*') if text else []

        if parts and parts[-1] == '0':
            parts = parts[:-1]

        user = User.objects.filter(phone_number=phone).first()

        if not user:
            return self.handle_registration(parts)

        if user.role == 'farmer':
            return self.farmer_ussd_callback(request)
        elif user.role == 'wholesaler':
            return self.wholesaler_ussd_callback(request)
        else:
            return Response('END Role not supported.', content_type='text/plain')

    def handle_registration(self, parts):
        if len(parts) == 0:
            msg = "CON Welcome to MlimiZone. Register as:\n1. Farmer\n2. Wholesaler"
            return Response(msg, content_type='text/plain')

        if len(parts) == 1:
            role_choice = parts[0]
            if role_choice not in ['1', '2']:
                return Response('CON Invalid choice.\n1. Farmer\n2. Wholesaler', content_type='text/plain')
            msg = 'CON Enter your full name:'
            return Response(msg, content_type='text/plain')

        if len(parts) == 2:
            role_choice = parts[0]
            name = parts[1].strip()
            if role_choice == '1':
                role = 'farmer'
            else:
                role = 'wholesaler'
            msg = 'CON Enter your location:'
            return Response(msg, content_type='text/plain')

        if len(parts) >= 3:
            role_choice = parts[0]
            name = parts[1].strip()
            location = parts[2].strip().upper()
            if role_choice == '1':
                role = 'farmer'
            else:
                role = 'wholesaler'
            user = User.objects.create(name=name, role=role, location=location, phone_number=self.request.data.get('phoneNumber') or self.request.POST.get('phoneNumber'))
            if role == 'farmer':
                self.farmer_ussd_callback(user, [])
            elif role == 'wholesaler':
                self.wholesaler_ussd_callback(user, [])
            else:
                return Response('END Role not supported.', content_type='text/plain')

   
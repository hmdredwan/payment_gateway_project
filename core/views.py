from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
import requests
import uuid
from .models import FileUpload, PaymentTransaction, ActivityLog
from .serializers import FileUploadSerializer, PaymentTransactionSerializer, ActivityLogSerializer
from .tasks import process_file_word_count
from django.conf import settings

@login_required
def dashboard(request):
    payment = PaymentTransaction.objects.filter(user=request.user, status='Completed').last()
    files = FileUpload.objects.filter(user=request.user)
    activities = ActivityLog.objects.filter(user=request.user)
    transactions = PaymentTransaction.objects.filter(user=request.user)
    return render(request, 'core/dashboard.html', {
        'has_payment': bool(payment),
        'files': files,
        'activities': activities,
        'transactions': transactions
    })

class InitiatePaymentView(APIView):
    permission_classes = [IsAuthenticated]

    @csrf_exempt
    def post(self, request):
        transaction_id = str(uuid.uuid4())
        payload = {
            'store_id': settings.AAMARPAY_STORE_ID,
            'signature_key': settings.AAMARPAY_SIGNATURE_KEY,
            'tran_id': transaction_id,
            'amount': '100',
            'currency': 'BDT',
            'desc': 'File Upload Payment',
            'cus_name': request.user.username,
            'cus_email': request.user.email or 'user@example.com',
            'cus_phone': '01700000000',
            'success_url': request.build_absolute_uri('/api/payment/success/'),
            'fail_url': request.build_absolute_uri('/api/payment/fail/'),
            'cancel_url': request.build_absolute_uri('/api/payment/cancel/'),
            'type': 'json'
        }
        response = requests.post(settings.AAMARPAY_ENDPOINT, json=payload)
        if response.status_code == 200:
            data = response.json()
            PaymentTransaction.objects.create(
                user=request.user,
                transaction_id=transaction_id,
                amount=100,
                status='Initiated',
                gateway_response=str(data)
            )
            return Response({'payment_url': data.get('payment_url')}, status=status.HTTP_200_OK)
        return Response({'error': 'Payment initiation failed'}, status=status.HTTP_400_BAD_REQUEST)

class PaymentSuccessView(APIView):
    def get(self, request):
        transaction_id = request.GET.get('mer_txnid')
        if transaction_id:
            transaction = PaymentTransaction.objects.get(transaction_id=transaction_id)
            transaction.status = 'Completed'
            transaction.gateway_response = str(request.GET)
            transaction.save()
            ActivityLog.objects.create(
                user=transaction.user,
                action='payment_completed',
                metadata={'transaction_id': transaction_id}
            )
            return redirect('dashboard')
        return Response({'error': 'Invalid transaction'}, status=status.HTTP_400_BAD_REQUEST)

class FileUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        payment = PaymentTransaction.objects.filter(user=request.user, status='Completed').exists()
        if not payment:
            return Response({'error': 'Payment required'}, status=status.HTTP_403_FORBIDDEN)
        
        file = request.FILES.get('file')
        if not file or not file.name.endswith(('.txt', '.docx')):
            return Response({'error': 'Invalid file format'}, status=status.HTTP_400_BAD_REQUEST)
        
        file_upload = FileUpload.objects.create(
            user=request.user,
            file=file,
            filename=file.name
        )
        process_file_word_count.delay(file_upload.id)
        ActivityLog.objects.create(
            user=request.user,
            action='file_uploaded',
            metadata={'file_id': file_upload.id}
        )
        return Response({'message': 'File uploaded successfully'}, status=status.HTTP_201_CREATED)

class FileListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        files = FileUpload.objects.filter(user=request.user)
        serializer = FileUploadSerializer(files, many=True)
        return Response(serializer.data)

class ActivityLogView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        activities = ActivityLog.objects.filter(user=request.user)
        serializer = ActivityLogSerializer(activities, many=True)
        return Response(serializer.data)

class TransactionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        transactions = PaymentTransaction.objects.filter(user=request.user)
        serializer = PaymentTransactionSerializer(transactions, many=True)
        return Response(serializer.data)
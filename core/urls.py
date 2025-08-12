from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('api/initiate-payment/', views.InitiatePaymentView.as_view(), name='initiate_payment'),
    path('api/payment/success/', views.PaymentSuccessView.as_view(), name='payment_success'),
    path('api/upload/', views.FileUploadView.as_view(), name='file_upload'),
    path('api/files/', views.FileListView.as_view(), name='file_list'),
    path('api/activity/', views.ActivityLogView.as_view(), name='activity_log'),
    path('api/transactions/', views.TransactionListView.as_view(), name='transaction_list'),
]
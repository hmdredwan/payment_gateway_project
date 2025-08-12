from django.contrib import admin
from .models import FileUpload, PaymentTransaction, ActivityLog

class ReadOnlyAdminMixin:
    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(FileUpload)
class FileUploadAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = ('filename', 'user', 'status', 'word_count', 'upload_time')
    list_filter = ('status', 'user')
    search_fields = ('filename',)

@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = ('transaction_id', 'user', 'amount', 'status', 'timestamp')
    list_filter = ('status', 'user')
    search_fields = ('transaction_id',)

@admin.register(ActivityLog)
class ActivityLogAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = ('action', 'user', 'timestamp')
    list_filter = ('action', 'user')
    search_fields = ('action',)
from django.urls import path
from .views import dashboard, raise_complaint, my_complaints, delete_complaint, admin_complaints, update_status

urlpatterns = [
    path('dashboard/', dashboard, name='dashboard'),
    path('raise/', raise_complaint, name='raise_complaint'),
    path('my-complaints/', my_complaints, name='my_complaints'),
    path('delete/<int:id>/', delete_complaint, name='delete_complaint'),
    path('admin-complaints/', admin_complaints, name='admin_complaints'),
    path('update-status/<int:id>/', update_status, name='update_status'),
]

from django.urls import path
from . import views

app_name = 'attrition'

urlpatterns = [
    # Dashboard and main views
    path('', views.dashboard, name='dashboard'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Employee management
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/<str:employee_id>/', views.employee_detail, name='employee_detail'),
    
    # Prediction views
    path('predict/', views.predict_attrition, name='predict_attrition'),
    path('bulk-predict/', views.bulk_predict, name='bulk_predict'),
    
    # Analytics
    path('analytics/', views.analytics, name='analytics'),
    
    # API endpoints
    path('api/predict/', views.api_predict_attrition, name='api_predict'),
    
    # Legacy URLs (for backward compatibility)
    path('show_attrition/', views.Attrition_rate_finder, name='attrition_show'),
    path('attrition-form/', views.Attrition_rate_finder, name='attrition_form'),
]
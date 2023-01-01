from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Employee, PredictionLog, AttritionFactor, Attrition_table


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = [
        'employee_id', 'name', 'department', 'designation', 'city',
        'performance_rating', 'job_satisfaction', 'attrition_status',
        'risk_level', 'created_at'
    ]
    list_filter = [
        'department', 'city', 'gender', 'attrition', 'education_level',
        'marital_status', 'promotion_last_2_years'
    ]
    search_fields = ['name', 'employee_id', 'designation']
    readonly_fields = ['employee_id', 'created_at', 'updated_at', 'risk_score_display']
    
    fieldsets = (
        ('Personal Information', {
            'fields': ('employee_id', 'name', 'age', 'gender', 'city', 
                      'marital_status', 'dependents', 'education_level')
        }),
        ('Professional Information', {
            'fields': ('department', 'designation', 'experience_years', 
                      'salary_pkr', 'promotion_last_2_years')
        }),
        ('Performance Metrics', {
            'fields': ('performance_rating', 'training_completion', 
                      'work_life_balance', 'manager_rating', 'job_satisfaction')
        }),
        ('Work Environment', {
            'fields': ('commute_time', 'overtime_hours')
        }),
        ('Attrition', {
            'fields': ('attrition', 'risk_score_display')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def attrition_status(self, obj):
        if obj.attrition == 'Left':
            return format_html(
                '<span style="color: #dc3545; font-weight: bold;">Left</span>'
            )
        else:
            return format_html(
                '<span style="color: #28a745; font-weight: bold;">Stay</span>'
            )
    attrition_status.short_description = 'Status'
    
    def risk_level(self, obj):
        risk = obj.risk_category
        colors = {
            'Low Risk': '#28a745',
            'Medium Risk': '#ffc107', 
            'High Risk': '#dc3545'
        }
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            colors.get(risk, '#6c757d'),
            risk
        )
    risk_level.short_description = 'Risk Level'
    
    def risk_score_display(self, obj):
        score = obj.risk_score
        return format_html(
            '<div style="width: 100px; background: #e9ecef; border-radius: 10px; padding: 2px;">'
            '<div style="width: {}%; background: {}; height: 20px; border-radius: 8px; '
            'display: flex; align-items: center; justify-content: center; color: white; font-size: 12px;">'
            '{}%</div></div>',
            score,
            '#dc3545' if score > 60 else '#ffc107' if score > 30 else '#28a745',
            score
        )
    risk_score_display.short_description = 'Risk Score'
    
    actions = ['predict_attrition', 'export_selected']
    
    def predict_attrition(self, request, queryset):
        # This would trigger predictions for selected employees
        count = queryset.count()
        self.message_user(request, f'Prediction triggered for {count} employees.')
    predict_attrition.short_description = 'Predict attrition for selected employees'
    
    def export_selected(self, request, queryset):
        # This would export selected employees
        count = queryset.count()
        self.message_user(request, f'Export initiated for {count} employees.')
    export_selected.short_description = 'Export selected employees'


@admin.register(PredictionLog)
class PredictionLogAdmin(admin.ModelAdmin):
    list_display = [
        'employee', 'predicted_attrition', 'confidence_score', 
        'model_version', 'prediction_date', 'accuracy_status'
    ]
    list_filter = [
        'predicted_attrition', 'model_version', 'prediction_date',
        'actual_outcome'
    ]
    search_fields = ['employee__name', 'employee__employee_id']
    readonly_fields = ['prediction_date']
    
    def accuracy_status(self, obj):
        if obj.actual_outcome:
            if obj.predicted_attrition == obj.actual_outcome:
                return format_html(
                    '<span style="color: #28a745;">✓ Correct</span>'
                )
            else:
                return format_html(
                    '<span style="color: #dc3545;">✗ Incorrect</span>'
                )
        return format_html('<span style="color: #6c757d;">Pending</span>')
    accuracy_status.short_description = 'Accuracy'


@admin.register(AttritionFactor)
class AttritionFactorAdmin(admin.ModelAdmin):
    list_display = ['name', 'weight', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
    list_editable = ['weight', 'is_active']


# Legacy model admin (for backward compatibility)
@admin.register(Attrition_table)
class AttritionTableAdmin(admin.ModelAdmin):
    list_display = [
        'table_id', 'name', 'location', 'emp_group', 'function', 
        'gender', 'age', 'experience'
    ]
    list_filter = ['emp_group', 'function', 'gender', 'location']
    search_fields = ['name']
    readonly_fields = ['table_id']


# Customize admin site
admin.site.site_header = 'Employee Attrition Prediction System'
admin.site.site_title = 'Attrition Admin'
admin.site.index_title = 'Administration Dashboard'

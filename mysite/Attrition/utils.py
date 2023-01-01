"""
Utility functions for the Employee Attrition Prediction System
"""

import pandas as pd
import numpy as np
from django.db.models import Count, Avg, Q
from .models import Employee, PredictionLog
import logging

logger = logging.getLogger(__name__)


def generate_insights(employee):
    """Generate personalized insights for an employee"""
    insights = []
    
    # Performance insights
    if employee.performance_rating >= 4.5:
        insights.append({
            'type': 'positive',
            'title': 'High Performer',
            'description': 'Excellent performance rating indicates strong job competency.',
            'icon': 'fas fa-star'
        })
    elif employee.performance_rating <= 3.0:
        insights.append({
            'type': 'warning',
            'title': 'Performance Concern',
            'description': 'Below average performance may indicate need for additional support.',
            'icon': 'fas fa-exclamation-triangle'
        })
    
    # Work-life balance insights
    if employee.work_life_balance <= 3.0:
        insights.append({
            'type': 'danger',
            'title': 'Work-Life Balance Risk',
            'description': 'Poor work-life balance is a strong predictor of attrition.',
            'icon': 'fas fa-balance-scale'
        })
    elif employee.work_life_balance >= 4.5:
        insights.append({
            'type': 'positive',
            'title': 'Excellent Work-Life Balance',
            'description': 'Great work-life balance contributes to job satisfaction.',
            'icon': 'fas fa-heart'
        })
    
    # Career progression insights
    if employee.experience_years > 3 and not employee.promotion_last_2_years:
        insights.append({
            'type': 'warning',
            'title': 'Career Progression Concern',
            'description': 'No recent promotion despite experience may affect retention.',
            'icon': 'fas fa-arrow-up'
        })
    
    # Salary insights (Pakistani context)
    dept_avg_salary = Employee.objects.filter(
        department=employee.department
    ).aggregate(avg_salary=Avg('salary_pkr'))['avg_salary']
    
    if dept_avg_salary and employee.salary_pkr < dept_avg_salary * 0.9:
        insights.append({
            'type': 'warning',
            'title': 'Below Market Salary',
            'description': f'Salary is below department average of PKR {dept_avg_salary:,.0f}.',
            'icon': 'fas fa-money-bill-wave'
        })
    
    # Overtime insights
    if employee.overtime_hours > 25:
        insights.append({
            'type': 'danger',
            'title': 'Excessive Overtime',
            'description': 'High overtime hours may lead to burnout and attrition.',
            'icon': 'fas fa-clock'
        })
    
    # Commute insights
    if employee.commute_time > 60:
        insights.append({
            'type': 'warning',
            'title': 'Long Commute',
            'description': 'Extended commute time affects work-life balance.',
            'icon': 'fas fa-car'
        })
    
    # Job satisfaction insights
    if employee.job_satisfaction <= 3.0:
        insights.append({
            'type': 'danger',
            'title': 'Low Job Satisfaction',
            'description': 'Low satisfaction is a critical attrition risk factor.',
            'icon': 'fas fa-frown'
        })
    elif employee.job_satisfaction >= 4.5:
        insights.append({
            'type': 'positive',
            'title': 'High Job Satisfaction',
            'description': 'Excellent job satisfaction indicates strong engagement.',
            'icon': 'fas fa-smile'
        })
    
    # Manager relationship insights
    if employee.manager_rating <= 3.0:
        insights.append({
            'type': 'warning',
            'title': 'Manager Relationship Issue',
            'description': 'Poor manager relationship significantly impacts retention.',
            'icon': 'fas fa-user-tie'
        })
    
    # Training insights
    if employee.training_completion < 70:
        insights.append({
            'type': 'info',
            'title': 'Low Training Engagement',
            'description': 'Consider encouraging participation in learning programs.',
            'icon': 'fas fa-graduation-cap'
        })
    elif employee.training_completion >= 90:
        insights.append({
            'type': 'positive',
            'title': 'High Learning Engagement',
            'description': 'Excellent training completion shows growth mindset.',
            'icon': 'fas fa-book'
        })
    
    return insights


def calculate_department_stats():
    """Calculate comprehensive department statistics"""
    departments = Employee.objects.values('department').annotate(
        total_employees=Count('employee_id'),
        attrition_count=Count('employee_id', filter=Q(attrition='Left')),
        avg_age=Avg('age'),
        avg_experience=Avg('experience_years'),
        avg_salary=Avg('salary_pkr'),
        avg_performance=Avg('performance_rating'),
        avg_satisfaction=Avg('job_satisfaction'),
        avg_wlb=Avg('work_life_balance'),
        avg_overtime=Avg('overtime_hours')
    )
    
    stats = []
    for dept in departments:
        attrition_rate = (dept['attrition_count'] / dept['total_employees'] * 100) if dept['total_employees'] > 0 else 0
        
        # Risk assessment
        risk_level = 'Low'
        if attrition_rate > 20:
            risk_level = 'High'
        elif attrition_rate > 10:
            risk_level = 'Medium'
        
        stats.append({
            'department': dept['department'],
            'total_employees': dept['total_employees'],
            'attrition_rate': round(attrition_rate, 1),
            'risk_level': risk_level,
            'avg_age': round(dept['avg_age'], 1) if dept['avg_age'] else 0,
            'avg_experience': round(dept['avg_experience'], 1) if dept['avg_experience'] else 0,
            'avg_salary': round(dept['avg_salary'], 0) if dept['avg_salary'] else 0,
            'avg_performance': round(dept['avg_performance'], 2) if dept['avg_performance'] else 0,
            'avg_satisfaction': round(dept['avg_satisfaction'], 2) if dept['avg_satisfaction'] else 0,
            'avg_wlb': round(dept['avg_wlb'], 2) if dept['avg_wlb'] else 0,
            'avg_overtime': round(dept['avg_overtime'], 1) if dept['avg_overtime'] else 0
        })
    
    return sorted(stats, key=lambda x: x['attrition_rate'], reverse=True)


def get_city_insights():
    """Get insights by city (Pakistani context)"""
    cities = Employee.objects.values('city').annotate(
        total_employees=Count('employee_id'),
        attrition_count=Count('employee_id', filter=Q(attrition='Left')),
        avg_salary=Avg('salary_pkr'),
        avg_commute=Avg('commute_time'),
        avg_satisfaction=Avg('job_satisfaction')
    )
    
    insights = []
    for city in cities:
        attrition_rate = (city['attrition_count'] / city['total_employees'] * 100) if city['total_employees'] > 0 else 0
        
        insights.append({
            'city': city['city'],
            'total_employees': city['total_employees'],
            'attrition_rate': round(attrition_rate, 1),
            'avg_salary': round(city['avg_salary'], 0) if city['avg_salary'] else 0,
            'avg_commute': round(city['avg_commute'], 1) if city['avg_commute'] else 0,
            'avg_satisfaction': round(city['avg_satisfaction'], 2) if city['avg_satisfaction'] else 0
        })
    
    return sorted(insights, key=lambda x: x['total_employees'], reverse=True)


def generate_retention_recommendations(employee):
    """Generate specific retention recommendations for an employee"""
    recommendations = []
    
    # Performance-based recommendations
    if employee.performance_rating < 3.5:
        recommendations.append({
            'category': 'Performance',
            'priority': 'High',
            'action': 'Performance Improvement Plan',
            'description': 'Implement structured performance improvement with clear goals and regular feedback.',
            'timeline': '3 months'
        })
    
    # Work-life balance recommendations
    if employee.work_life_balance < 3.5:
        recommendations.append({
            'category': 'Work-Life Balance',
            'priority': 'High',
            'action': 'Flexible Work Arrangements',
            'description': 'Offer remote work options or flexible hours to improve work-life balance.',
            'timeline': 'Immediate'
        })
    
    # Career development recommendations
    if employee.experience_years > 2 and not employee.promotion_last_2_years:
        recommendations.append({
            'category': 'Career Development',
            'priority': 'Medium',
            'action': 'Career Path Discussion',
            'description': 'Schedule career development meeting to discuss promotion opportunities.',
            'timeline': '1 month'
        })
    
    # Compensation recommendations
    dept_avg = Employee.objects.filter(department=employee.department).aggregate(
        avg_salary=Avg('salary_pkr')
    )['avg_salary']
    
    if dept_avg and employee.salary_pkr < dept_avg * 0.9:
        recommendations.append({
            'category': 'Compensation',
            'priority': 'High',
            'action': 'Salary Review',
            'description': f'Consider salary adjustment to align with department average (PKR {dept_avg:,.0f}).',
            'timeline': '2 months'
        })
    
    # Overtime recommendations
    if employee.overtime_hours > 25:
        recommendations.append({
            'category': 'Workload',
            'priority': 'Medium',
            'action': 'Workload Assessment',
            'description': 'Review and redistribute workload to reduce excessive overtime.',
            'timeline': '1 month'
        })
    
    # Manager relationship recommendations
    if employee.manager_rating < 3.5:
        recommendations.append({
            'category': 'Management',
            'priority': 'High',
            'action': 'Manager Training',
            'description': 'Provide manager with training on employee relations and feedback techniques.',
            'timeline': '2 months'
        })
    
    # Training recommendations
    if employee.training_completion < 70:
        recommendations.append({
            'category': 'Development',
            'priority': 'Low',
            'action': 'Learning Engagement',
            'description': 'Encourage participation in relevant training programs aligned with career goals.',
            'timeline': '3 months'
        })
    
    return recommendations


def export_employee_data(queryset, format='csv'):
    """Export employee data in various formats"""
    if format == 'csv':
        df = pd.DataFrame(list(queryset.values()))
        return df.to_csv(index=False)
    elif format == 'excel':
        df = pd.DataFrame(list(queryset.values()))
        return df.to_excel(index=False)
    else:
        raise ValueError("Unsupported format. Use 'csv' or 'excel'.")


def calculate_prediction_accuracy():
    """Calculate model prediction accuracy based on actual outcomes"""
    predictions = PredictionLog.objects.exclude(actual_outcome__isnull=True)
    
    if predictions.count() == 0:
        return None
    
    correct_predictions = predictions.filter(
        predicted_attrition=models.F('actual_outcome')
    ).count()
    
    accuracy = correct_predictions / predictions.count() * 100
    
    return {
        'accuracy': round(accuracy, 2),
        'total_predictions': predictions.count(),
        'correct_predictions': correct_predictions
    }


def get_risk_distribution():
    """Get distribution of employees by risk category"""
    employees = Employee.objects.all()
    
    risk_counts = {'Low Risk': 0, 'Medium Risk': 0, 'High Risk': 0}
    
    for employee in employees:
        risk_category = employee.risk_category
        risk_counts[risk_category] += 1
    
    total = sum(risk_counts.values())
    
    if total > 0:
        risk_percentages = {
            category: round(count / total * 100, 1)
            for category, count in risk_counts.items()
        }
    else:
        risk_percentages = {'Low Risk': 0, 'Medium Risk': 0, 'High Risk': 0}
    
    return {
        'counts': risk_counts,
        'percentages': risk_percentages,
        'total': total
    }


def generate_executive_summary():
    """Generate executive summary for leadership dashboard"""
    total_employees = Employee.objects.count()
    high_risk_employees = sum(1 for emp in Employee.objects.all() if emp.risk_category == 'High Risk')
    
    avg_satisfaction = Employee.objects.aggregate(
        avg_satisfaction=Avg('job_satisfaction')
    )['avg_satisfaction'] or 0
    
    recent_predictions = PredictionLog.objects.filter(
        prediction_date__gte=pd.Timestamp.now() - pd.Timedelta(days=30)
    ).count()
    
    dept_with_highest_risk = calculate_department_stats()[0] if calculate_department_stats() else None
    
    summary = {
        'total_employees': total_employees,
        'high_risk_count': high_risk_employees,
        'high_risk_percentage': round(high_risk_employees / total_employees * 100, 1) if total_employees > 0 else 0,
        'avg_satisfaction': round(avg_satisfaction, 2),
        'recent_predictions': recent_predictions,
        'highest_risk_department': dept_with_highest_risk['department'] if dept_with_highest_risk else 'N/A',
        'highest_risk_rate': dept_with_highest_risk['attrition_rate'] if dept_with_highest_risk else 0
    }
    
    return summary


# Pakistani-specific utility functions
def get_pakistani_salary_benchmarks():
    """Get salary benchmarks for Pakistani market"""
    benchmarks = {
        'IT': {
            'Junior Developer': {'min': 45000, 'avg': 65000, 'max': 85000},
            'Senior Developer': {'min': 70000, 'avg': 95000, 'max': 120000},
            'Team Lead': {'min': 90000, 'avg': 120000, 'max': 150000},
            'Manager': {'min': 120000, 'avg': 160000, 'max': 200000}
        },
        'Finance': {
            'Junior Analyst': {'min': 40000, 'avg': 55000, 'max': 70000},
            'Senior Analyst': {'min': 60000, 'avg': 80000, 'max': 100000},
            'Manager': {'min': 90000, 'avg': 120000, 'max': 150000},
            'Director': {'min': 150000, 'avg': 200000, 'max': 250000}
        },
        'Sales': {
            'Sales Executive': {'min': 35000, 'avg': 50000, 'max': 70000},
            'Senior Sales Rep': {'min': 50000, 'avg': 70000, 'max': 90000},
            'Sales Manager': {'min': 80000, 'avg': 110000, 'max': 140000},
            'Director': {'min': 140000, 'avg': 180000, 'max': 220000}
        }
    }
    return benchmarks


def get_city_cost_of_living_index():
    """Get cost of living index for Pakistani cities"""
    return {
        'Karachi': 1.0,      # Base city
        'Lahore': 0.85,      # 15% lower than Karachi
        'Islamabad': 1.15,   # 15% higher than Karachi
        'Rawalpindi': 0.80,  # 20% lower than Karachi
        'Faisalabad': 0.70,  # 30% lower than Karachi
        'Multan': 0.65,      # 35% lower than Karachi
        'Peshawar': 0.75,    # 25% lower than Karachi
        'Quetta': 0.70,      # 30% lower than Karachi
        'Sialkot': 0.68,     # 32% lower than Karachi
        'Gujranwala': 0.65   # 35% lower than Karachi
    }
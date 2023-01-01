from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Employee(models.Model):
    """Enhanced Employee model with comprehensive Pakistani corporate data"""
    
    # Personal Information
    employee_id = models.CharField(max_length=20, unique=True, primary_key=True)
    name = models.CharField(max_length=100)
    age = models.IntegerField(validators=[MinValueValidator(18), MaxValueValidator(65)])
    gender = models.CharField(max_length=10, choices=[
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other')
    ])
    
    # Location
    city = models.CharField(max_length=50, choices=[
        ('Karachi', 'Karachi'),
        ('Lahore', 'Lahore'),
        ('Islamabad', 'Islamabad'),
        ('Rawalpindi', 'Rawalpindi'),
        ('Faisalabad', 'Faisalabad'),
        ('Multan', 'Multan'),
        ('Peshawar', 'Peshawar'),
        ('Quetta', 'Quetta'),
        ('Sialkot', 'Sialkot'),
        ('Gujranwala', 'Gujranwala')
    ])
    
    # Professional Information
    department = models.CharField(max_length=50, choices=[
        ('IT', 'Information Technology'),
        ('Finance', 'Finance'),
        ('HR', 'Human Resources'),
        ('Operations', 'Operations'),
        ('Sales', 'Sales'),
        ('Marketing', 'Marketing'),
        ('Legal', 'Legal'),
        ('Admin', 'Administration')
    ])
    
    designation = models.CharField(max_length=100)
    experience_years = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(40)])
    salary_pkr = models.IntegerField(validators=[MinValueValidator(30000), MaxValueValidator(500000)])
    
    # Performance Metrics
    performance_rating = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(5.0)],
        help_text="Performance rating from 1.0 to 5.0"
    )
    training_completion = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Training completion percentage"
    )
    work_life_balance = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(5.0)],
        help_text="Work-life balance score from 1.0 to 5.0"
    )
    manager_rating = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(5.0)],
        help_text="Manager relationship rating from 1.0 to 5.0"
    )
    
    # Career Development
    promotion_last_2_years = models.BooleanField(default=False)
    education_level = models.CharField(max_length=20, choices=[
        ('Bachelors', 'Bachelor\'s Degree'),
        ('Masters', 'Master\'s Degree'),
        ('PhD', 'PhD'),
        ('Diploma', 'Diploma'),
        ('Intermediate', 'Intermediate')
    ])
    
    # Personal Circumstances
    marital_status = models.CharField(max_length=20, choices=[
        ('Single', 'Single'),
        ('Married', 'Married'),
        ('Divorced', 'Divorced'),
        ('Widowed', 'Widowed')
    ])
    dependents = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(10)])
    
    # Work Environment
    commute_time = models.IntegerField(
        validators=[MinValueValidator(5), MaxValueValidator(120)],
        help_text="Daily commute time in minutes"
    )
    overtime_hours = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(60)],
        help_text="Average overtime hours per month"
    )
    job_satisfaction = models.FloatField(
        validators=[MinValueValidator(1.0), MaxValueValidator(5.0)],
        help_text="Job satisfaction score from 1.0 to 5.0"
    )
    
    # Attrition
    attrition = models.CharField(max_length=10, choices=[
        ('Stay', 'Stay'),
        ('Left', 'Left')
    ])
    
    # Metadata
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'employees'
        ordering = ['name']
        indexes = [
            models.Index(fields=['department', 'attrition']),
            models.Index(fields=['city', 'attrition']),
            models.Index(fields=['performance_rating']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.designation}"
    
    @property
    def risk_score(self):
        """Calculate attrition risk score based on various factors"""
        score = 0
        
        # Performance factors
        if self.performance_rating < 3.5:
            score += 20
        elif self.performance_rating > 4.2:
            score -= 10
            
        # Work-life balance
        if self.work_life_balance < 3.0:
            score += 25
        elif self.work_life_balance > 4.0:
            score -= 15
            
        # Manager relationship
        if self.manager_rating < 3.5:
            score += 20
            
        # Job satisfaction
        if self.job_satisfaction < 3.5:
            score += 30
            
        # Career progression
        if not self.promotion_last_2_years and self.experience_years > 2:
            score += 15
            
        # Overtime
        if self.overtime_hours > 25:
            score += 15
            
        # Commute
        if self.commute_time > 60:
            score += 10
            
        return max(0, min(100, score))
    
    @property
    def risk_category(self):
        """Categorize risk level"""
        score = self.risk_score
        if score < 30:
            return "Low Risk"
        elif score < 60:
            return "Medium Risk"
        else:
            return "High Risk"


class PredictionLog(models.Model):
    """Log predictions for monitoring and analysis"""
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='predictions')
    predicted_attrition = models.CharField(max_length=10)
    confidence_score = models.FloatField()
    model_version = models.CharField(max_length=20, default='v1.0')
    prediction_date = models.DateTimeField(default=timezone.now)
    actual_outcome = models.CharField(max_length=10, null=True, blank=True)
    
    class Meta:
        db_table = 'prediction_logs'
        ordering = ['-prediction_date']
    
    def __str__(self):
        return f"Prediction for {self.employee.name} - {self.predicted_attrition}"


class AttritionFactor(models.Model):
    """Track key factors contributing to attrition"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    weight = models.FloatField(default=1.0)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'attrition_factors'
    
    def __str__(self):
        return self.name


# Legacy model for backward compatibility
class Attrition_table(models.Model):
    """Legacy model - kept for backward compatibility"""
    table_id = models.AutoField(primary_key=True)
    name = models.CharField(null=True, blank=True, max_length=200)
    location = models.CharField(null=True, blank=True, max_length=50)
    emp_group = models.CharField(null=True, blank=True, max_length=20)
    function = models.CharField(null=True, blank=True, max_length=20)
    gender = models.CharField(null=True, blank=True, max_length=10)
    tenure_group = models.CharField(null=True, blank=True, max_length=10, default="< =1")
    experience = models.FloatField(null=True, blank=True, default=0.0)
    maritial = models.CharField(null=True, blank=True, max_length=30)
    age = models.FloatField(null=True, blank=True, default=25.0)
    hiring_source = models.CharField(max_length=40)
    promoted_before = models.CharField(null=True, blank=True, max_length=40)
    job_role = models.CharField(null=True, blank=True, max_length=10)

    def __str__(self):
        return self.name or "Unknown"
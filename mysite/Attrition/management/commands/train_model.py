"""
Management command to train the attrition prediction model
"""

import os
from django.core.management.base import BaseCommand, CommandError
from Attrition.ml_pipeline import AttritionPredictor
from Attrition.models import Employee
import pandas as pd


class Command(BaseCommand):
    help = 'Train the attrition prediction model'

    def add_arguments(self, parser):
        parser.add_argument(
            '--csv-file',
            type=str,
            help='Path to CSV file for training (optional, uses database data if not provided)'
        )
        parser.add_argument(
            '--force-retrain',
            action='store_true',
            help='Force retraining even if model already exists'
        )

    def handle(self, *args, **options):
        self.stdout.write('Starting model training...')

        try:
            predictor = AttritionPredictor()

            # Check if model already exists
            if predictor.is_trained and not options['force_retrain']:
                self.stdout.write(
                    self.style.WARNING(
                        'Model already exists. Use --force-retrain to retrain.'
                    )
                )
                return

            # Prepare training data
            if options['csv_file']:
                # Train from CSV file
                csv_file = options['csv_file']
                if not os.path.exists(csv_file):
                    raise CommandError(f'CSV file not found: {csv_file}')
                
                self.stdout.write(f'Training from CSV file: {csv_file}')
                results = predictor.train_model(csv_path=csv_file)
                
            else:
                # Train from database
                employees = Employee.objects.all()
                if not employees.exists():
                    raise CommandError(
                        'No employee data found in database. '
                        'Load data first using: python manage.py load_pakistani_data'
                    )

                self.stdout.write(f'Training from database with {employees.count()} records')
                
                # Convert to DataFrame
                data = []
                for emp in employees:
                    data.append({
                        'employee_id': emp.employee_id,
                        'name': emp.name,
                        'age': emp.age,
                        'gender': emp.gender,
                        'city': emp.city,
                        'department': emp.department,
                        'designation': emp.designation,
                        'experience_years': emp.experience_years,
                        'salary_pkr': emp.salary_pkr,
                        'performance_rating': emp.performance_rating,
                        'training_completion': emp.training_completion,
                        'work_life_balance': emp.work_life_balance,
                        'manager_rating': emp.manager_rating,
                        'promotion_last_2_years': emp.promotion_last_2_years,
                        'education_level': emp.education_level,
                        'marital_status': emp.marital_status,
                        'dependents': emp.dependents,
                        'commute_time': emp.commute_time,
                        'overtime_hours': emp.overtime_hours,
                        'job_satisfaction': emp.job_satisfaction,
                        'attrition': emp.attrition
                    })

                df = pd.DataFrame(data)
                results = predictor.train_model(df=df)

            # Display results
            self.stdout.write(self.style.SUCCESS('\nModel training completed!'))
            self.stdout.write(f'Accuracy: {results["accuracy"]:.3f}')
            self.stdout.write(f'AUC Score: {results["auc_score"]:.3f}')
            
            self.stdout.write('\nTop 10 Important Features:')
            for i, feature in enumerate(results['feature_importance'][:10]):
                self.stdout.write(
                    f'{i+1:2d}. {feature["feature"]:<25} {feature["importance"]:.4f}'
                )

            # Test prediction with sample data
            self.stdout.write('\nTesting prediction with sample data...')
            sample_data = {
                'name': 'Test Employee',
                'age': 28,
                'gender': 'Male',
                'city': 'Karachi',
                'department': 'IT',
                'designation': 'Software Engineer',
                'experience_years': 3.0,
                'salary_pkr': 75000,
                'performance_rating': 3.8,
                'training_completion': 85,
                'work_life_balance': 3.5,
                'manager_rating': 4.0,
                'promotion_last_2_years': False,
                'education_level': 'Bachelors',
                'marital_status': 'Single',
                'dependents': 0,
                'commute_time': 45,
                'overtime_hours': 15,
                'job_satisfaction': 3.7
            }

            prediction = predictor.predict_single(sample_data)
            self.stdout.write(f'Sample prediction: {prediction["prediction"]} '
                            f'(probability: {prediction["probability"]:.3f})')

            self.stdout.write(self.style.SUCCESS('\nModel is ready for use!'))

        except Exception as e:
            raise CommandError(f'Model training failed: {str(e)}')
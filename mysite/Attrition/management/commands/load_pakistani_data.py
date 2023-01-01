"""
Management command to load Pakistani employee dataset into the database
"""

import pandas as pd
import os
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from Attrition.models import Employee, AttritionFactor


class Command(BaseCommand):
    help = 'Load Pakistani employee dataset into the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--csv-file',
            type=str,
            default='pakistani_employee_dataset.csv',
            help='Path to the CSV file containing employee data'
        )
        parser.add_argument(
            '--clear-existing',
            action='store_true',
            help='Clear existing employee data before loading new data'
        )

    def handle(self, *args, **options):
        csv_file = options['csv_file']
        
        # Check if file exists
        if not os.path.exists(csv_file):
            # Try to find it in the project root
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            csv_file = os.path.join(project_root, csv_file)
            
            if not os.path.exists(csv_file):
                raise CommandError(f'CSV file not found: {csv_file}')

        self.stdout.write(f'Loading data from: {csv_file}')

        try:
            # Clear existing data if requested
            if options['clear_existing']:
                self.stdout.write('Clearing existing employee data...')
                Employee.objects.all().delete()
                self.stdout.write(self.style.SUCCESS('Existing data cleared.'))

            # Load CSV data
            df = pd.read_csv(csv_file)
            self.stdout.write(f'Found {len(df)} records in CSV file.')

            # Process and save data
            created_count = 0
            updated_count = 0
            error_count = 0

            for index, row in df.iterrows():
                try:
                    # Convert row to dictionary and handle missing values
                    employee_data = {
                        'employee_id': str(row.get('employee_id', f'EMP_{index+1:04d}')),
                        'name': str(row['name']),
                        'age': int(row['age']),
                        'gender': str(row['gender']),
                        'city': str(row['city']),
                        'department': str(row['department']),
                        'designation': str(row['designation']),
                        'experience_years': float(row['experience_years']),
                        'salary_pkr': int(row['salary_pkr']),
                        'performance_rating': float(row['performance_rating']),
                        'training_completion': int(row['training_completion']),
                        'work_life_balance': float(row['work_life_balance']),
                        'manager_rating': float(row['manager_rating']),
                        'promotion_last_2_years': bool(row.get('promotion_last_2_years', False)),
                        'education_level': str(row['education_level']),
                        'marital_status': str(row['marital_status']),
                        'dependents': int(row.get('dependents', 0)),
                        'commute_time': int(row['commute_time']),
                        'overtime_hours': int(row['overtime_hours']),
                        'job_satisfaction': float(row['job_satisfaction']),
                        'attrition': str(row['attrition'])
                    }

                    # Create or update employee
                    employee, created = Employee.objects.update_or_create(
                        employee_id=employee_data['employee_id'],
                        defaults=employee_data
                    )

                    if created:
                        created_count += 1
                    else:
                        updated_count += 1

                    if (created_count + updated_count) % 10 == 0:
                        self.stdout.write(f'Processed {created_count + updated_count} records...')

                except Exception as e:
                    error_count += 1
                    self.stdout.write(
                        self.style.ERROR(f'Error processing row {index + 1}: {str(e)}')
                    )

            # Summary
            self.stdout.write(self.style.SUCCESS(
                f'\nData loading completed!\n'
                f'Created: {created_count} employees\n'
                f'Updated: {updated_count} employees\n'
                f'Errors: {error_count} records\n'
                f'Total processed: {created_count + updated_count}'
            ))

            # Load attrition factors
            self.load_attrition_factors()

        except Exception as e:
            raise CommandError(f'Error loading data: {str(e)}')

    def load_attrition_factors(self):
        """Load predefined attrition factors"""
        self.stdout.write('Loading attrition factors...')
        
        factors = [
            {
                'name': 'Low Performance Rating',
                'description': 'Performance rating below 3.5 indicates potential attrition risk',
                'weight': 0.25
            },
            {
                'name': 'Poor Work-Life Balance',
                'description': 'Work-life balance score below 3.0 is a strong attrition predictor',
                'weight': 0.30
            },
            {
                'name': 'Low Job Satisfaction',
                'description': 'Job satisfaction below 3.5 significantly increases attrition risk',
                'weight': 0.35
            },
            {
                'name': 'Poor Manager Relationship',
                'description': 'Manager rating below 3.5 affects employee retention',
                'weight': 0.20
            },
            {
                'name': 'Excessive Overtime',
                'description': 'More than 25 hours of overtime per month leads to burnout',
                'weight': 0.15
            },
            {
                'name': 'Long Commute',
                'description': 'Commute time over 60 minutes affects work-life balance',
                'weight': 0.10
            },
            {
                'name': 'No Recent Promotion',
                'description': 'No promotion in 2+ years despite experience affects motivation',
                'weight': 0.18
            },
            {
                'name': 'Low Training Engagement',
                'description': 'Training completion below 70% indicates disengagement',
                'weight': 0.12
            },
            {
                'name': 'Below Market Salary',
                'description': 'Salary significantly below department average',
                'weight': 0.22
            }
        ]

        created_factors = 0
        for factor_data in factors:
            factor, created = AttritionFactor.objects.get_or_create(
                name=factor_data['name'],
                defaults={
                    'description': factor_data['description'],
                    'weight': factor_data['weight']
                }
            )
            if created:
                created_factors += 1

        self.stdout.write(self.style.SUCCESS(
            f'Loaded {created_factors} attrition factors.'
        ))
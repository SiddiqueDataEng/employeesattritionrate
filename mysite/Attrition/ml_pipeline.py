"""
Enhanced Machine Learning Pipeline for Employee Attrition Prediction
Supports Pakistani corporate context with advanced feature engineering
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import joblib
import os
import logging
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)


class AttritionPredictor:
    """Advanced attrition prediction with feature engineering"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = []
        self.model_version = "v2.0"
        self.is_trained = False
        
        # Load pre-trained model if available
        self.load_model()
    
    def create_features(self, df):
        """Advanced feature engineering for Pakistani corporate context"""
        df = df.copy()
        
        # Age-based features
        df['age_group'] = pd.cut(df['age'], bins=[0, 25, 30, 35, 40, 100], 
                                labels=['young', 'early_career', 'mid_career', 'senior', 'veteran'])
        
        # Experience-based features
        df['experience_group'] = pd.cut(df['experience_years'], bins=[0, 2, 5, 10, 100],
                                       labels=['junior', 'intermediate', 'senior', 'expert'])
        
        # Salary analysis (Pakistani context)
        salary_percentiles = df['salary_pkr'].quantile([0.25, 0.5, 0.75])
        df['salary_quartile'] = pd.cut(df['salary_pkr'], 
                                      bins=[0, salary_percentiles[0.25], salary_percentiles[0.5], 
                                           salary_percentiles[0.75], float('inf')],
                                      labels=['low', 'medium_low', 'medium_high', 'high'])
        
        # Performance indicators
        df['high_performer'] = (df['performance_rating'] >= 4.0).astype(int)
        df['low_performer'] = (df['performance_rating'] <= 3.0).astype(int)
        
        # Work-life balance indicators
        df['poor_wlb'] = (df['work_life_balance'] <= 3.0).astype(int)
        df['excellent_wlb'] = (df['work_life_balance'] >= 4.5).astype(int)
        
        # Career progression
        df['promotion_eligible'] = ((df['experience_years'] >= 2) & 
                                   (df['promotion_last_2_years'] == False)).astype(int)
        
        # Commute stress
        df['long_commute'] = (df['commute_time'] > 60).astype(int)
        df['excessive_overtime'] = (df['overtime_hours'] > 25).astype(int)
        
        # Job satisfaction categories
        df['dissatisfied'] = (df['job_satisfaction'] <= 3.0).astype(int)
        df['highly_satisfied'] = (df['job_satisfaction'] >= 4.5).astype(int)
        
        # Manager relationship
        df['poor_manager_relation'] = (df['manager_rating'] <= 3.0).astype(int)
        
        # Training engagement
        df['training_engaged'] = (df['training_completion'] >= 85).astype(int)
        
        # City-based features (Pakistani context)
        major_cities = ['Karachi', 'Lahore', 'Islamabad']
        df['major_city'] = df['city'].isin(major_cities).astype(int)
        
        # Department risk (based on typical attrition patterns)
        high_risk_depts = ['Sales', 'IT']
        df['high_risk_dept'] = df['department'].isin(high_risk_depts).astype(int)
        
        # Composite risk scores
        df['performance_risk'] = (df['low_performer'] + df['poor_wlb'] + 
                                 df['dissatisfied'] + df['poor_manager_relation'])
        
        df['career_risk'] = (df['promotion_eligible'] + 
                            (df['salary_quartile'] == 'low').astype(int))
        
        df['lifestyle_risk'] = (df['long_commute'] + df['excessive_overtime'] + 
                               (df['dependents'] > 3).astype(int))
        
        return df
    
    def prepare_features(self, df):
        """Prepare features for model training/prediction"""
        df = self.create_features(df)
        
        # Categorical encoding
        categorical_cols = ['gender', 'city', 'department', 'education_level', 
                           'marital_status', 'age_group', 'experience_group', 'salary_quartile']
        
        for col in categorical_cols:
            if col in df.columns:
                if col not in self.label_encoders:
                    self.label_encoders[col] = LabelEncoder()
                    df[f'{col}_encoded'] = self.label_encoders[col].fit_transform(df[col].astype(str))
                else:
                    # Handle unseen categories
                    try:
                        df[f'{col}_encoded'] = self.label_encoders[col].transform(df[col].astype(str))
                    except ValueError:
                        # Assign default value for unseen categories
                        df[f'{col}_encoded'] = 0
        
        # Select features for model
        feature_cols = [
            'age', 'experience_years', 'salary_pkr', 'performance_rating',
            'training_completion', 'work_life_balance', 'manager_rating',
            'dependents', 'commute_time', 'overtime_hours', 'job_satisfaction',
            'promotion_last_2_years', 'high_performer', 'low_performer',
            'poor_wlb', 'excellent_wlb', 'promotion_eligible', 'long_commute',
            'excessive_overtime', 'dissatisfied', 'highly_satisfied',
            'poor_manager_relation', 'training_engaged', 'major_city',
            'high_risk_dept', 'performance_risk', 'career_risk', 'lifestyle_risk'
        ]
        
        # Add encoded categorical features
        for col in categorical_cols:
            if f'{col}_encoded' in df.columns:
                feature_cols.append(f'{col}_encoded')
        
        # Select only available columns
        available_cols = [col for col in feature_cols if col in df.columns]
        
        return df[available_cols]
    
    def train_model(self, csv_path=None, df=None):
        """Train the attrition prediction model"""
        try:
            # Load data
            if df is None:
                if csv_path is None:
                    csv_path = 'pakistani_employee_dataset.csv'
                df = pd.read_csv(csv_path)
            
            logger.info(f"Training model with {len(df)} samples")
            
            # Prepare features
            X = self.prepare_features(df)
            y = (df['attrition'] == 'Left').astype(int)
            
            self.feature_names = X.columns.tolist()
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train ensemble model
            rf_model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                class_weight='balanced'
            )
            
            gb_model = GradientBoostingClassifier(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=6,
                random_state=42
            )
            
            # Train models
            rf_model.fit(X_train_scaled, y_train)
            gb_model.fit(X_train_scaled, y_train)
            
            # Ensemble prediction (average probabilities)
            rf_pred_proba = rf_model.predict_proba(X_test_scaled)[:, 1]
            gb_pred_proba = gb_model.predict_proba(X_test_scaled)[:, 1]
            ensemble_proba = (rf_pred_proba + gb_pred_proba) / 2
            ensemble_pred = (ensemble_proba > 0.5).astype(int)
            
            # Store models
            self.model = {
                'rf': rf_model,
                'gb': gb_model,
                'ensemble_weights': [0.5, 0.5]
            }
            
            # Evaluate model
            accuracy = (ensemble_pred == y_test).mean()
            auc_score = roc_auc_score(y_test, ensemble_proba)
            
            logger.info(f"Model trained successfully!")
            logger.info(f"Accuracy: {accuracy:.3f}")
            logger.info(f"AUC Score: {auc_score:.3f}")
            
            # Feature importance
            feature_importance = pd.DataFrame({
                'feature': self.feature_names,
                'importance': rf_model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            logger.info("Top 10 Important Features:")
            logger.info(feature_importance.head(10))
            
            self.is_trained = True
            self.save_model()
            
            return {
                'accuracy': accuracy,
                'auc_score': auc_score,
                'feature_importance': feature_importance.to_dict('records')
            }
            
        except Exception as e:
            logger.error(f"Model training failed: {str(e)}")
            raise
    
    def predict_single(self, employee_data):
        """Predict attrition for a single employee"""
        try:
            if not self.is_trained and self.model is None:
                # Train model with default data if not available
                self.train_model()
            
            # Convert to DataFrame
            df = pd.DataFrame([employee_data])
            
            # Fill missing values with defaults
            defaults = {
                'age': 28,
                'experience_years': 3.0,
                'salary_pkr': 60000,
                'performance_rating': 3.5,
                'training_completion': 80,
                'work_life_balance': 3.5,
                'manager_rating': 3.5,
                'dependents': 1,
                'commute_time': 45,
                'overtime_hours': 15,
                'job_satisfaction': 3.5,
                'promotion_last_2_years': False,
                'gender': 'Male',
                'city': 'Karachi',
                'department': 'IT',
                'education_level': 'Bachelors',
                'marital_status': 'Single'
            }
            
            for key, value in defaults.items():
                if key not in df.columns or pd.isna(df[key].iloc[0]):
                    df[key] = value
            
            # Prepare features
            X = self.prepare_features(df)
            
            # Ensure all required features are present
            for feature in self.feature_names:
                if feature not in X.columns:
                    X[feature] = 0
            
            # Reorder columns to match training
            X = X[self.feature_names]
            
            # Scale features
            X_scaled = self.scaler.transform(X)
            
            # Make ensemble prediction
            rf_proba = self.model['rf'].predict_proba(X_scaled)[0, 1]
            gb_proba = self.model['gb'].predict_proba(X_scaled)[0, 1]
            
            ensemble_proba = (rf_proba + gb_proba) / 2
            prediction = 'Left' if ensemble_proba > 0.5 else 'Stay'
            
            # Generate risk factors and recommendations
            risk_factors = self._identify_risk_factors(employee_data, X.iloc[0])
            recommendations = self._generate_recommendations(risk_factors)
            
            return {
                'prediction': prediction,
                'probability': float(ensemble_proba),
                'confidence': float(abs(ensemble_proba - 0.5) * 2),
                'risk_factors': risk_factors,
                'recommendations': recommendations,
                'model_version': self.model_version
            }
            
        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}")
            return {
                'prediction': 'Stay',
                'probability': 0.5,
                'confidence': 0.0,
                'risk_factors': ['Prediction error occurred'],
                'recommendations': ['Please check input data'],
                'model_version': self.model_version
            }
    
    def _identify_risk_factors(self, employee_data, features):
        """Identify key risk factors for the employee"""
        risk_factors = []
        
        if employee_data.get('performance_rating', 3.5) < 3.5:
            risk_factors.append("Below average performance rating")
        
        if employee_data.get('work_life_balance', 3.5) < 3.5:
            risk_factors.append("Poor work-life balance")
        
        if employee_data.get('job_satisfaction', 3.5) < 3.5:
            risk_factors.append("Low job satisfaction")
        
        if employee_data.get('manager_rating', 3.5) < 3.5:
            risk_factors.append("Poor manager relationship")
        
        if employee_data.get('overtime_hours', 15) > 25:
            risk_factors.append("Excessive overtime hours")
        
        if employee_data.get('commute_time', 45) > 60:
            risk_factors.append("Long commute time")
        
        if (employee_data.get('experience_years', 3) > 2 and 
            not employee_data.get('promotion_last_2_years', False)):
            risk_factors.append("No recent promotion despite experience")
        
        if employee_data.get('training_completion', 80) < 70:
            risk_factors.append("Low training engagement")
        
        return risk_factors
    
    def _generate_recommendations(self, risk_factors):
        """Generate actionable recommendations based on risk factors"""
        recommendations = []
        
        risk_text = ' '.join(risk_factors).lower()
        
        if 'performance' in risk_text:
            recommendations.append("Provide additional training and mentoring")
            recommendations.append("Set clear performance goals and regular feedback")
        
        if 'work-life balance' in risk_text or 'overtime' in risk_text:
            recommendations.append("Review workload distribution")
            recommendations.append("Implement flexible working arrangements")
        
        if 'satisfaction' in risk_text:
            recommendations.append("Conduct detailed satisfaction survey")
            recommendations.append("Consider role adjustment or new challenges")
        
        if 'manager' in risk_text:
            recommendations.append("Provide manager training on employee relations")
            recommendations.append("Consider team restructuring if needed")
        
        if 'promotion' in risk_text:
            recommendations.append("Discuss career development opportunities")
            recommendations.append("Create clear promotion pathway")
        
        if 'commute' in risk_text:
            recommendations.append("Offer remote work options")
            recommendations.append("Consider relocation assistance")
        
        if 'training' in risk_text:
            recommendations.append("Encourage participation in learning programs")
            recommendations.append("Align training with career goals")
        
        if not recommendations:
            recommendations.append("Continue monitoring employee engagement")
            recommendations.append("Maintain regular check-ins")
        
        return recommendations
    
    def save_model(self):
        """Save trained model to disk"""
        try:
            model_dir = os.path.join(os.path.dirname(__file__), 'models')
            os.makedirs(model_dir, exist_ok=True)
            
            model_data = {
                'model': self.model,
                'scaler': self.scaler,
                'label_encoders': self.label_encoders,
                'feature_names': self.feature_names,
                'model_version': self.model_version,
                'trained_at': datetime.now().isoformat()
            }
            
            model_path = os.path.join(model_dir, 'attrition_model_v2.joblib')
            joblib.dump(model_data, model_path)
            logger.info(f"Model saved to {model_path}")
            
        except Exception as e:
            logger.error(f"Failed to save model: {str(e)}")
    
    def load_model(self):
        """Load pre-trained model from disk"""
        try:
            model_path = os.path.join(os.path.dirname(__file__), 'models', 'attrition_model_v2.joblib')
            
            if os.path.exists(model_path):
                model_data = joblib.load(model_path)
                self.model = model_data['model']
                self.scaler = model_data['scaler']
                self.label_encoders = model_data['label_encoders']
                self.feature_names = model_data['feature_names']
                self.model_version = model_data.get('model_version', 'v2.0')
                self.is_trained = True
                logger.info(f"Model loaded successfully from {model_path}")
            else:
                logger.info("No pre-trained model found. Will train on first prediction.")
                
        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            self.is_trained = False


# Utility function for batch predictions
def batch_predict(csv_path, output_path=None):
    """Perform batch predictions on a CSV file"""
    predictor = AttritionPredictor()
    
    df = pd.read_csv(csv_path)
    results = []
    
    for _, row in df.iterrows():
        employee_data = row.to_dict()
        prediction = predictor.predict_single(employee_data)
        
        result = {
            'employee_id': employee_data.get('employee_id', ''),
            'name': employee_data.get('name', ''),
            'prediction': prediction['prediction'],
            'probability': prediction['probability'],
            'confidence': prediction['confidence'],
            'risk_factors': '; '.join(prediction['risk_factors']),
            'recommendations': '; '.join(prediction['recommendations'])
        }
        results.append(result)
    
    results_df = pd.DataFrame(results)
    
    if output_path:
        results_df.to_csv(output_path, index=False)
        logger.info(f"Batch predictions saved to {output_path}")
    
    return results_df


if __name__ == "__main__":
    # Train model with Pakistani dataset
    predictor = AttritionPredictor()
    
    # Check if dataset exists
    if os.path.exists('pakistani_employee_dataset.csv'):
        results = predictor.train_model('pakistani_employee_dataset.csv')
        print("Model training completed!")
        print(f"Accuracy: {results['accuracy']:.3f}")
        print(f"AUC Score: {results['auc_score']:.3f}")
    else:
        print("Dataset not found. Please ensure 'pakistani_employee_dataset.csv' exists.")
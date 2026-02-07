import pandas as pd
import numpy as np
import sqlite3
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Machine Learning imports
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (classification_report, confusion_matrix, 
                             accuracy_score, mean_absolute_error, r2_score)
from sklearn.cluster import KMeans

# Visualization imports
import matplotlib.pyplot as plt
import seaborn as sns

# Set style
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (12, 6)

class NepalBusAnalytics:
    """
    Comprehensive Analytics System for Nepal Bus Transport
    Handles data ingestion, preprocessing, prediction, and visualization
    """
    
    def __init__(self, db_name='nepal_bus_transport.db'):
        self.db_name = db_name
        self.conn = None
        self.models = {}
        self.encoders = {}
        self.scalers = {}
        
    def create_database(self):
        """Create SQLite database and load CSV data"""
        print("Creating database and loading data...")
        self.conn = sqlite3.connect(self.db_name)
        
        # Load CSVs
        timetable_df = pd.read_csv('nepal_bus_timetable.csv')
        location_df = pd.read_csv('nepal_bus_location.csv')
        disruption_df = pd.read_csv('nepal_bus_disruptions.csv')
        delay_df = pd.read_csv('nepal_bus_delays.csv')
        
        # Store in database
        timetable_df.to_sql('timetable', self.conn, if_exists='replace', index=False)
        location_df.to_sql('location', self.conn, if_exists='replace', index=False)
        disruption_df.to_sql('disruptions', self.conn, if_exists='replace', index=False)
        delay_df.to_sql('delays', self.conn, if_exists='replace', index=False)
        
        print(f"✓ Database created: {self.db_name}")
        print(f"  - Timetable: {len(timetable_df)} records")
        print(f"  - Location: {len(location_df)} records")
        print(f"  - Disruptions: {len(disruption_df)} records")
        print(f"  - Delays: {len(delay_df)} records\n")
        
    def data_preprocessing(self):
        """Clean and preprocess data for analysis"""
        print("Preprocessing data...")
        
        # Load delays data for modeling
        query = """
        SELECT d.*, t.operator_name, t.frequency_mins
        FROM delays d
        LEFT JOIN timetable t ON d.route_id = t.route_id
        """
        self.df = pd.read_sql_query(query, self.conn)
        
        # Handle missing values
        self.df = self.df.fillna(method='ffill')
        
        # Feature engineering
        self.df['hour_category'] = pd.cut(self.df['scheduled_hour'], 
                                           bins=[0, 10, 15, 20, 24],
                                           labels=['Morning', 'Midday', 'Evening', 'Night'])
        
        # Encode categorical variables
        categorical_cols = ['weather', 'traffic_density', 'hour_category']
        for col in categorical_cols:
            le = LabelEncoder()
            self.df[f'{col}_encoded'] = le.fit_transform(self.df[col])
            self.encoders[col] = le
        
        print(f"✓ Preprocessed dataset shape: {self.df.shape}")
        print(f"✓ Features engineered: hour_category\n")
        
    def exploratory_analysis(self):
        """Perform statistical analysis and generate insights"""
        print("Performing Exploratory Data Analysis...")
        
        # Basic statistics
        print("\n1. Delay Statistics by Route:")
        delay_stats = self.df.groupby('route_name')['actual_delay_mins'].agg([
            'mean', 'median', 'std', 'min', 'max', 'count'
        ]).round(2)
        print(delay_stats.head())
        
        # Peak hour analysis
        print("\n2. Peak Hour vs Non-Peak Delay Comparison:")
        peak_analysis = self.df.groupby('is_peak_hour')['actual_delay_mins'].describe()
        print(peak_analysis)
        
        # Weather impact
        print("\n3. Weather Impact on Delays:")
        weather_impact = self.df.groupby('weather')['actual_delay_mins'].mean().sort_values(ascending=False)
        print(weather_impact)
        
        # Disruption analysis
        disruption_query = """
        SELECT disruption_type, COUNT(*) as count, 
               AVG(delay_impact_mins) as avg_delay,
               AVG(duration_hours) as avg_duration
        FROM disruptions
        GROUP BY disruption_type
        ORDER BY avg_delay DESC
        """
        disruption_df = pd.read_sql_query(disruption_query, self.conn)
        print("\n4. Disruption Types Analysis:")
        print(disruption_df)
        
        return delay_stats, disruption_df
    
    def build_delay_prediction_model(self):
        """Build classification model to predict delay categories"""
        print("\nBuilding Delay Prediction Model (Classification)...")
        
        # Select features
        feature_cols = ['distance_km', 'scheduled_hour', 'is_peak_hour', 
                       'is_weekend', 'weather_encoded', 'traffic_density_encoded',
                       'scheduled_duration']
        
        X = self.df[feature_cols]
        y = self.df['delay_category']
        
        # Encode target
        le_target = LabelEncoder()
        y_encoded = le_target.fit_transform(y)
        self.encoders['delay_category'] = le_target
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_encoded, test_size=0.2, random_state=42
        )
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        self.scalers['features'] = scaler
        
        # Train Random Forest model
        rf_model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
        rf_model.fit(X_train_scaled, y_train)
        
        # Predictions
        y_pred = rf_model.predict(X_test_scaled)
        
        # Evaluation
        accuracy = accuracy_score(y_test, y_pred)
        print(f"✓ Model Accuracy: {accuracy:.4f}")
        
        # Cross-validation
        cv_scores = cross_val_score(rf_model, X_train_scaled, y_train, cv=5)
        print(f"✓ Cross-Validation Score: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        # Classification report
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, 
                                   target_names=le_target.classes_))
        
        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': feature_cols,
            'importance': rf_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print("\nTop 5 Important Features:")
        print(feature_importance.head())
        
        self.models['delay_classifier'] = rf_model
        self.models['feature_cols'] = feature_cols
        
        return accuracy, feature_importance, y_test, y_pred
    
    def build_delay_regression_model(self):
        """Build regression model to predict exact delay minutes"""
        print("\nBuilding Delay Regression Model...")
        
        feature_cols = self.models['feature_cols']
        X = self.df[feature_cols]
        y = self.df['actual_delay_mins']
        
        # Split and scale
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        scaler = self.scalers['features']
        X_train_scaled = scaler.transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Gradient Boosting Regressor
        gb_model = GradientBoostingRegressor(n_estimators=100, random_state=42, max_depth=5)
        gb_model.fit(X_train_scaled, y_train)
        
        # Predictions
        y_pred = gb_model.predict(X_test_scaled)
        
        # Metrics
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        print(f"✓ Mean Absolute Error: {mae:.2f} minutes")
        print(f"✓ R² Score: {r2:.4f}")
        
        self.models['delay_regressor'] = gb_model
        
        return mae, r2, y_test, y_pred
    
    def cluster_routes(self):
        """Cluster routes based on performance metrics"""
        print("\nPerforming Route Clustering...")
        
        # Aggregate route metrics
        route_metrics = self.df.groupby('route_name').agg({
            'actual_delay_mins': ['mean', 'std'],
            'distance_km': 'first',
            'is_peak_hour': 'sum'
        }).reset_index()
        
        route_metrics.columns = ['route_name', 'avg_delay', 'delay_std', 'distance', 'peak_trips']
        
        # Prepare for clustering
        X_cluster = route_metrics[['avg_delay', 'delay_std', 'distance']].fillna(0)
        
        # K-Means clustering
        kmeans = KMeans(n_clusters=3, random_state=42)
        route_metrics['cluster'] = kmeans.fit_predict(X_cluster)
        
        # Assign labels
        cluster_labels = {0: 'Efficient', 1: 'Moderate', 2: 'Problematic'}
        route_metrics['cluster_label'] = route_metrics['cluster'].map(cluster_labels)
        
        print("Route Clusters:")
        print(route_metrics.groupby('cluster_label').size())
        
        self.models['route_clusters'] = route_metrics
        
        return route_metrics
    
    def predict_peak_hours(self):
        """Analyze and predict peak travel hours"""
        print("\nAnalyzing Peak Hours...")
        
        hour_analysis = self.df.groupby('scheduled_hour').agg({
            'actual_delay_mins': 'mean',
            'record_id': 'count'
        }).rename(columns={'record_id': 'trip_count'})
        
        # Identify peak hours (high trip count + high delays)
        hour_analysis['is_peak'] = (
            (hour_analysis['trip_count'] > hour_analysis['trip_count'].quantile(0.75)) |
            (hour_analysis['actual_delay_mins'] > hour_analysis['actual_delay_mins'].quantile(0.75))
        )
        
        print("Identified Peak Hours:")
        print(hour_analysis[hour_analysis['is_peak']].sort_values('actual_delay_mins', ascending=False))
        
        return hour_analysis
    
    def generate_visualizations(self, save_plots=True):
        """Create comprehensive visualizations"""
        print("\nGenerating Visualizations...")
        
        # 1. Delay Distribution
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Delay by category
        self.df['delay_category'].value_counts().plot(kind='bar', ax=axes[0, 0], color='steelblue')
        axes[0, 0].set_title('Delay Category Distribution', fontsize=14, fontweight='bold')
        axes[0, 0].set_xlabel('Delay Category')
        axes[0, 0].set_ylabel('Frequency')
        
        # Peak vs Non-Peak
        self.df.groupby('is_peak_hour')['actual_delay_mins'].mean().plot(
            kind='bar', ax=axes[0, 1], color=['green', 'red']
        )
        axes[0, 1].set_title('Average Delay: Peak vs Non-Peak Hours', fontsize=14, fontweight='bold')
        axes[0, 1].set_xticklabels(['Non-Peak', 'Peak'], rotation=0)
        axes[0, 1].set_ylabel('Average Delay (minutes)')
        
        # Weather impact
        weather_data = self.df.groupby('weather')['actual_delay_mins'].mean().sort_values()
        weather_data.plot(kind='barh', ax=axes[1, 0], color='coral')
        axes[1, 0].set_title('Weather Impact on Delays', fontsize=14, fontweight='bold')
        axes[1, 0].set_xlabel('Average Delay (minutes)')
        
        # Hourly pattern
        hourly_delay = self.df.groupby('scheduled_hour')['actual_delay_mins'].mean()
        hourly_delay.plot(kind='line', ax=axes[1, 1], marker='o', color='purple', linewidth=2)
        axes[1, 1].set_title('Average Delay by Hour of Day', fontsize=14, fontweight='bold')
        axes[1, 1].set_xlabel('Hour')
        axes[1, 1].set_ylabel('Average Delay (minutes)')
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        if save_plots:
            plt.savefig('delay_analysis_visualization.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 2. Route Performance
        fig, ax = plt.subplots(figsize=(12, 6))
        route_delays = self.df.groupby('route_name')['actual_delay_mins'].mean().sort_values(ascending=False).head(10)
        route_delays.plot(kind='barh', ax=ax, color='darkred')
        ax.set_title('Top 10 Routes with Highest Average Delays', fontsize=14, fontweight='bold')
        ax.set_xlabel('Average Delay (minutes)')
        plt.tight_layout()
        if save_plots:
            plt.savefig('route_performance.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("✓ Visualizations saved")
    
    def save_predictions(self):
        """Save prediction results to database"""
        print("\nSaving predictions to database...")
        
        # Make predictions on full dataset
        feature_cols = self.models['feature_cols']
        X = self.df[feature_cols]
        X_scaled = self.scalers['features'].transform(X)
        
        # Classification predictions
        delay_pred = self.models['delay_classifier'].predict(X_scaled)
        self.df['predicted_delay_category'] = self.encoders['delay_category'].inverse_transform(delay_pred)
        
        # Regression predictions
        delay_mins_pred = self.models['delay_regressor'].predict(X_scaled)
        self.df['predicted_delay_mins'] = delay_mins_pred.round(2)
        
        # Save to database
        self.df.to_sql('predictions', self.conn, if_exists='replace', index=False)
        print("✓ Predictions saved to 'predictions' table")
    
    def generate_report_summary(self):
        """Generate comprehensive summary for report"""
        print("\n" + "="*70)
        print("NEPAL BUS TRANSPORT ANALYTICS - SUMMARY REPORT")
        print("="*70)
        
        # Dataset statistics
        print("\n1. DATASET OVERVIEW:")
        print(f"   Total Records Analyzed: {len(self.df):,}")
        print(f"   Date Range: {self.df['date'].min()} to {self.df['date'].max()}")
        print(f"   Routes Covered: {self.df['route_name'].nunique()}")
        
        # Delay insights
        print("\n2. DELAY INSIGHTS:")
        print(f"   Average Delay: {self.df['actual_delay_mins'].mean():.2f} minutes")
        print(f"   Median Delay: {self.df['actual_delay_mins'].median():.2f} minutes")
        print(f"   On-Time Performance: {(self.df['delay_category'] == 'On Time').sum() / len(self.df) * 100:.1f}%")
        
        # Peak hour findings
        peak_delays = self.df[self.df['is_peak_hour'] == 1]['actual_delay_mins'].mean()
        non_peak_delays = self.df[self.df['is_peak_hour'] == 0]['actual_delay_mins'].mean()
        print(f"\n3. PEAK HOUR ANALYSIS:")
        print(f"   Peak Hour Avg Delay: {peak_delays:.2f} minutes")
        print(f"   Non-Peak Avg Delay: {non_peak_delays:.2f} minutes")
        print(f"   Peak Hour Impact: +{peak_delays - non_peak_delays:.2f} minutes")
        
        # Model performance
        if 'delay_classifier' in self.models:
            print("\n4. MODEL PERFORMANCE:")
            print(f"   Classification Accuracy: {self.models.get('accuracy', 0):.2%}")
            print(f"   Regression MAE: {self.models.get('mae', 0):.2f} minutes")
        
        print("\n" + "="*70)
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print("\nDatabase connection closed.")

# Main execution
if __name__ == "__main__":
    print("NEPAL BUS TRANSPORT PREDICTIVE ANALYTICS SYSTEM")
    print("=" * 70)
    print()
    
    # Initialize system
    analytics = NepalBusAnalytics()
    
    # Step 1: Create database
    analytics.create_database()
    
    # Step 2: Preprocess data
    analytics.data_preprocessing()
    
    # Step 3: Exploratory analysis
    delay_stats, disruption_df = analytics.exploratory_analysis()
    
    # Step 4: Build prediction models
    accuracy, feature_imp, y_test_cls, y_pred_cls = analytics.build_delay_prediction_model()
    mae, r2, y_test_reg, y_pred_reg = analytics.build_delay_regression_model()
    
    # Store metrics
    analytics.models['accuracy'] = accuracy
    analytics.models['mae'] = mae
    
    # Step 5: Clustering
    route_clusters = analytics.cluster_routes()
    
    # Step 6: Peak hour analysis
    peak_hours = analytics.predict_peak_hours()
    
    # Step 7: Visualizations
    analytics.generate_visualizations(save_plots=True)
    
    # Step 8: Save predictions
    analytics.save_predictions()
    
    # Step 9: Generate report
    analytics.generate_report_summary()
    
    # Close
    analytics.close()
    
    print("\n✓ Analysis Complete! All results saved.")
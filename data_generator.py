import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

# Nepal-specific data
OPERATORS = ['Sajha Yatayat', 'Kathmandu Municipal Transport', 'Valley Transport Service', 
             'Metro Bus', 'Express Transit Nepal']

ROUTES = [
    {'route_id': 'R001', 'name': 'Ratna Park - Kalanki', 'distance_km': 8.5},
    {'route_id': 'R002', 'name': 'Old Buspark - Koteshwor', 'distance_km': 12.3},
    {'route_id': 'R003', 'name': 'Lagankhel - Swayambhu', 'distance_km': 6.8},
    {'route_id': 'R004', 'name': 'Chabahil - Balaju', 'distance_km': 9.2},
    {'route_id': 'R005', 'name': 'Tripureshwor - Maitighar', 'distance_km': 3.5},
    {'route_id': 'R006', 'name': 'Baneswor - Bhaktapur', 'distance_km': 15.7},
    {'route_id': 'R007', 'name': 'Kalimati - Maharajgunj', 'distance_km': 7.9},
    {'route_id': 'R008', 'name': 'Sundhara - Thamel', 'distance_km': 2.3},
]

STOPS = ['Ratna Park', 'Kalanki', 'Old Buspark', 'Koteshwor', 'Lagankhel', 'Swayambhu',
         'Chabahil', 'Balaju', 'Tripureshwor', 'Maitighar', 'Baneswor', 'Bhaktapur',
         'Kalimati', 'Maharajgunj', 'Sundhara', 'Thamel', 'New Road', 'Patan Dhoka']

DISRUPTION_TYPES = ['Traffic Jam', 'Road Construction', 'Festival/Event', 'Accident', 
                    'Vehicle Breakdown', 'Weather', 'Strike/Bandh']


def generate_timetable_data(n_records=5000):
    """Generate realistic Nepal bus timetable data"""
    data = []
    start_date = datetime(2024, 1, 1)
    
    for i in range(n_records):
        route = random.choice(ROUTES)
        operator = random.choice(OPERATORS)
        
        # Generate service times (Nepal buses typically run 6 AM to 8 PM)
        hour = random.randint(6, 20)
        minute = random.choice([0, 15, 30, 45])
        scheduled_time = f"{hour:02d}:{minute:02d}"
        
        # Calculate expected duration based on distance and traffic
        base_duration = route['distance_km'] * 4  # 4 mins per km average
        duration = int(base_duration + random.uniform(-5, 15))
        
        # Service metadata
        service_code = f"{route['route_id']}-{operator[:3].upper()}-{i:04d}"
        
        data.append({
            'service_code': service_code,
            'operator_name': operator,
            'route_id': route['route_id'],
            'route_name': route['name'],  # ✅ fixed
            'distance_km': route['distance_km'],
            'scheduled_departure': scheduled_time,
            'estimated_duration_mins': duration,
            'frequency_mins': random.choice([15, 20, 30, 45]),
            'last_updated': (start_date + timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d'),
            'is_peak_hour': 1 if hour in [8, 9, 10, 17, 18, 19] else 0,
            'weekday': random.choice(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'])
        })
    
    return pd.DataFrame(data)


def generate_location_data(n_records=8000):
    """Generate GPS tracking and location data"""
    data = []
    
    for i in range(n_records):
        route = random.choice(ROUTES)
        operator = random.choice(OPERATORS)
        
        # Kathmandu coordinates (approximate center)
        base_lat, base_lon = 27.7172, 85.3240
        
        data.append({
            'vehicle_id': f"NP-{random.randint(1000, 9999)}",
            'operator_name': operator,
            'route_id': route['route_id'],
            'latitude': base_lat + random.uniform(-0.05, 0.05),
            'longitude': base_lon + random.uniform(-0.05, 0.05),
            'speed_kmh': random.uniform(0, 45),
            'timestamp': datetime.now() - timedelta(minutes=random.randint(0, 1440)),
            'passengers_count': random.randint(5, 45),
            'delay_mins': random.randint(-5, 30),
            'next_stop': random.choice(STOPS),
            'occupancy_rate': round(random.uniform(0.3, 0.95), 2)
        })
    
    return pd.DataFrame(data)


def generate_disruption_data(n_records=1500):
    """Generate traffic disruption and delay data"""
    data = []
    start_date = datetime(2024, 1, 1)
    
    for i in range(n_records):
        route = random.choice(ROUTES)
        disruption_type = random.choice(DISRUPTION_TYPES)
        
        # Severity affects delay
        severity = random.choice(['Low', 'Medium', 'High'])
        severity_multiplier = {'Low': 1, 'Medium': 2, 'High': 4}[severity]
        
        disruption_start = start_date + timedelta(days=random.randint(0, 365), 
                                                   hours=random.randint(6, 20))
        duration_hours = random.uniform(0.5, 8) * severity_multiplier
        
        data.append({
            'disruption_id': f"DIS-{i:05d}",
            'route_id': route['route_id'],
            'route_name': route['name'],  # ✅ fixed
            'disruption_type': disruption_type,
            'severity': severity,
            'start_time': disruption_start,
            'duration_hours': round(duration_hours, 2),
            'affected_stops': random.randint(2, 8),
            'delay_impact_mins': int(random.uniform(5, 60) * severity_multiplier),
            'resolved': random.choice([True, False]) if severity != 'High' else False,
            'reported_by': random.choice(['Driver', 'Passenger', 'Traffic Police', 'System']),
            'description': f"{disruption_type} on {route['name']}"  # ✅ fixed
        })
    
    return pd.DataFrame(data)


def generate_delay_records(n_records=6000):
    """Generate historical delay records for model training"""
    data = []
    
    for i in range(n_records):
        route = random.choice(ROUTES)
        hour = random.randint(6, 20)
        
        # Factors affecting delay
        is_peak = hour in [8, 9, 10, 17, 18, 19]
        is_weekend = random.choice([True, False])
        weather_condition = random.choice(['Clear', 'Rain', 'Fog'])
        
        # Base delay calculation
        base_delay = 0
        if is_peak:
            base_delay += random.randint(10, 25)
        if weather_condition == 'Rain':
            base_delay += random.randint(5, 15)
        if weather_condition == 'Fog':
            base_delay += random.randint(3, 10)
        
        # Random variation
        actual_delay = max(0, base_delay + random.randint(-8, 12))
        
        # Delay classification
        if actual_delay < 5:
            delay_category = 'On Time'
        elif actual_delay < 15:
            delay_category = 'Minor Delay'
        elif actual_delay < 30:
            delay_category = 'Moderate Delay'
        else:
            delay_category = 'Major Delay'
        
        data.append({
            'record_id': f"DL-{i:06d}",
            'route_id': route['route_id'],
            'route_name': route['name'],  # ✅ fixed
            'distance_km': route['distance_km'],
            'scheduled_hour': hour,
            'is_peak_hour': int(is_peak),
            'is_weekend': int(is_weekend),
            'weather': weather_condition,
            'traffic_density': random.choice(['Low', 'Medium', 'High']),
            'scheduled_duration': int(route['distance_km'] * 4),
            'actual_delay_mins': actual_delay,
            'delay_category': delay_category,
            'date': (datetime(2024, 1, 1) + timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d')
        })
    
    return pd.DataFrame(data)


# Generate all datasets
print("Generating Nepal Bus Transport Datasets...")
print("=" * 60)

timetable_df = generate_timetable_data(5000)
location_df = generate_location_data(8000)
disruption_df = generate_disruption_data(1500)
delay_df = generate_delay_records(6000)

# Save to CSV files
timetable_df.to_csv('nepal_bus_timetable.csv', index=False)
location_df.to_csv('nepal_bus_location.csv', index=False)
disruption_df.to_csv('nepal_bus_disruptions.csv', index=False)
delay_df.to_csv('nepal_bus_delays.csv', index=False)

print(f"✓ Timetable Data: {len(timetable_df)} records")
print(f"✓ Location Data: {len(location_df)} records")
print(f"✓ Disruption Data: {len(disruption_df)} records")
print(f"✓ Delay Records: {len(delay_df)} records")
print("=" * 60)
print("All datasets generated successfully!")

# Display sample data
print("\nSample Timetable Data:")
print(timetable_df.head(3))
print("\nSample Delay Data:")
print(delay_df.head(3))

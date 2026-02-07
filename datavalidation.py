# Example validation logic
assert df['actual_delay_mins'].min() >= 0, "Negative delays detected"
assert df['scheduled_hour'].between(6, 20).all(), "Invalid operating hours"
assert df['latitude'].between(27.6, 27.8).all(), "GPS coordinates out of range"
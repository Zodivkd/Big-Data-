SELECT 
    d.record_id,
    d.actual_delay_mins,
    t.operator_name,
    t.route_name,
    dis.disruption_type,
    dis.severity
FROM delays d
LEFT JOIN timetable t ON d.route_id = t.route_id
LEFT JOIN disruptions dis ON d.route_id = dis.route_id 
    AND d.date = DATE(dis.start_time)
WHERE d.is_peak_hour = 1
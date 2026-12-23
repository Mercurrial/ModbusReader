for i in range(1, 6):
    t = read("Temperature")
    raw = read("Setpoint")
    target = round(raw * 0.1, 1)
    record(sample=i, time=timestamp(), temperature=round(t, 1),
           setpoint=target, status="OK" if abs(t - target) <= 0.5 else "CHECK")
    if i < 5:
        wait(0.2)

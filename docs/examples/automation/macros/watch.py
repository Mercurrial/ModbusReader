initial = read("Setpoint")
for i in range(30):
    wait(0.5)
    current = read("Setpoint")
    if current != initial:
        record(time=timestamp(), event="CHANGE", before=initial, after=current)
        break
else:
    record(time=timestamp(), event="UNCHANGED", before=initial, after=initial)

import csv
import random

random.seed(7)

def normal():
    return [random.randint(8, 18), random.choice([0, 0, 0, 1, 2]),
            int(random.random() < 0.05), random.randint(0, 30)]

unusual = [[3, 25, 1, 7000], [2, 0, 1, 5200], [23, 40, 0, 10]]

def save(name, rows):
    with open(name, "w", newline="") as file:
        csv.writer(file).writerows(rows)
    print(f"{name}: {len(rows)} rows")

save("login_train.csv", [normal() for _ in range(1000)])
save("login_test.csv", [normal() for _ in range(7)] + unusual)
print("The last 3 test rows are the unusual ones.")

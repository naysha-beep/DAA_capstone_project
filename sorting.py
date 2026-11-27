"""sorting.py - Merge Sort for parcel prioritisation.

Parcels are ordered by priority (1 = most urgent) and, for equal priority,
by the earliest delivery deadline. Merge Sort is stable, so parcels with an
identical key keep their original order.

Time  : O(n log n) best / average / worst
Space : O(n) for the temporary lists created while merging
"""
import csv
import os

DEFAULT_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "parcels.csv")


def load_parcels(path=DEFAULT_CSV):
    """Read parcels from a CSV file into a list of dictionaries."""
    parcels = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            parcels.append({
                "id": row["id"],
                "weight": int(row["weight"]),
                "value": int(row["value"]),
                "priority": int(row["priority"]),
                "deadline": row["deadline"],        # "HH:MM" (24 h) sorts correctly as text
                "destination": row["destination"],
            })
    return parcels


def default_key(parcel):
    """Sort key: priority first, then earliest deadline."""
    return (parcel["priority"], parcel["deadline"])


def merge(left, right, key=default_key):
    """Merge two sorted lists using two index pointers (O(len(left)+len(right)))."""
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):       # '<=' keeps the sort stable
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def merge_sort(items, key=default_key):
    """Return a NEW sorted list (the input list is not modified)."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return merge(left, right, key)


def print_parcels(parcels, title="Parcels"):
    print(f"\n{title}\n")
    for p in parcels:
        print(f"{p['id']} | Weight: {p['weight']} | Value: {p['value']} | "
              f"Priority: {p['priority']} | Deadline: {p['deadline']} | "
              f"Destination: {p['destination']}")


if __name__ == "__main__":
    data = load_parcels()
    print_parcels(merge_sort(data), "Sorted Parcels (priority, then deadline)")

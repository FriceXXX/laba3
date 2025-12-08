def bubble_sort(a: list[int]) -> list[int]:
    result = a.copy()
    n = len(result)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if result[j] > result[j + 1]:
                result[j], result[j + 1] = result[j + 1], result[j]
                swapped = True
        if not swapped:
            break
    return result

def quick_sort(a: list[int]) -> list[int]:
    if len(a) <= 1:
        return a.copy()

    pivot = a[len(a) // 2]
    left = [x for x in a if x < pivot]
    middle = [x for x in a if x == pivot]
    right = [x for x in a if x > pivot]

    return quick_sort(left) + middle + quick_sort(right)

def counting_sort(a: list[int]) -> list[int]:
    if not a:
        return []

    min_val = min(a)
    max_val = max(a)

    count = [0] * (max_val - min_val + 1)

    for num in a:
        count[num - min_val] += 1

    result = []
    for i in range(len(count)):
        result.extend([i + min_val] * count[i])

    return result

def radix_sort(a: list[int], base: int = 10) -> list[int]:
    if not a:
        return []

    arr = a.copy()
    max_val = max(arr)

    exp = 1
    while max_val // exp > 0:
        buckets = [[] for _ in range(base)]

        for num in arr:
            digit = (num // exp) % base
            buckets[digit].append(num)

        arr = []
        for bucket in buckets:
            arr.extend(bucket)

        exp *= base

    return arr

def bucket_sort(a: list[float], buckets: int | None = None) -> list[float]:
    if not a:
        return []

    arr = a.copy()

    if min(arr) < 0 or max(arr) >= 1:
        min_val = min(arr)
        max_val = max(arr)
        if min_val == max_val:
            return arr
        arr = [(x - min_val) / (max_val - min_val) for x in arr]

    if buckets is None:
        buckets = len(arr)

    bucket_list = [[] for _ in range(buckets)]

    for num in arr:
        index = int(num * buckets)
        if index == buckets:
            index = buckets - 1
        bucket_list[index].append(num)

    for i in range(buckets):
        bucket_list[i] = quick_sort_bucket(bucket_list[i])

    result = []
    for bucket in bucket_list:
        result.extend(bucket)

    if min(a) < 0 or max(a) >= 1:
        result = [x * (max_val - min_val) + min_val for x in result]

    return result

def quick_sort_bucket(arr: list[float]) -> list[float]:
    if len(arr) <= 1:
        return arr.copy()

    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]

    return quick_sort_bucket(left) + middle + quick_sort_bucket(right)

def heap_sort(a: list[int]) -> list[int]:
    arr = a.copy()
    print("arr:", arr)

    def heapify(n, i):
        largest = i
        left = 2 * i + 1
        right = 2 * i + 2

        # левый больше центра
        if left < n and arr[left] > arr[largest]:
            largest = left

        # правый больше центра
        if right < n and arr[right] > arr[largest]:
            largest = right

        # левый или правый больше центра -> меняем местами
        if largest != i:
            arr[i], arr[largest] = arr[largest], arr[i]
            heapify(n, largest) # вызов рекурсии для поддерева

    n = len(arr)

    for i in range(n // 2 - 1, -1, -1):
        heapify(n, i)

    for i in range(n - 1, 0, -1):
        arr[i], arr[0] = arr[0], arr[i]
        heapify(i, 0)

    return arr

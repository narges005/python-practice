def find_duplicates(numbers):
    s=set()
    duplicates=[]
    for num in numbers:
        if num in s:
            if num  not in duplicates:
                duplicates.append(num)
    else:
        s.add(num)

    return duplicates
numbers=[5, 2, 8, 5, 3, 2, 5, 9]
print(find_duplicates(numbers))
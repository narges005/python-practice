def count_vowels(txt):
    c=0
    for ch in txt:
        if ch in "aeiou":
            c+=1
    return c

x=input("txt:")
print(count_vowels(x))
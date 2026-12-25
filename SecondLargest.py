def second_largest(numbers):
     repeat=[]
     for num in numbers:
          found=False
          for x in repeat:
               if num==x:
                    found=True
                    break
          if found==False:
               repeat.append(num)
     if len(repeat)<2:
        return None
     largest=repeat[0]
     second=repeat[0]
     for num in repeat:
         if num>largest:
            second=largest
            largest=num
         elif num >second:
             second=num
     return second
numbers=input("Enter numbers =").split()
new_nums=[]
for num in numbers:
     new_nums.append(int(num))
numbers=new_nums
print(second_largest(numbers))
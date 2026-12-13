# Audit packet: Study 1 audit sample

126 items. Rate each one in your own sheet (see README.md). Do not discuss items with the other rater until both sheets are complete.


---

## I001

### Task description

```text
-----Description-----  
This task requires computing three times the given integer. The goal is to determine the product of the input integer and 3.

-----Input-----  
The input consists of:  
• x: An integer.

-----Output-----  
The output is an integer that represents three times the input value.

-----Note-----  
The implementation uses two different branches based on the value of x (i.e., x < 18 or x ≥ 18), but both branches guarantee that the result equals 3*x.
```

### Function signature

```lean
def Triple (x : Int) (h_precond : Triple_precond (x)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result / 3 = x ∧ result / 3 * 3 = result
```

### Submitted program (helpers, then the body of the function)

```lean
if x < 18 then
  -- For 0 to 17: result = 3*x
  3 * x
else
  -- For 18 or greater: result = 3*x
  3 * x
```


---

## I002

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether two given integers have opposite signs. In other words, the method should return true if one integer is positive and the other is negative. Note that zero is considered neither positive nor negative; therefore, if either integer is zero, the method should return false.

-----Input-----
The input consists of two integers:
a: An integer.
b: An integer.

-----Output-----
The output is a Boolean value:
Returns true if one of the integers is positive and the other is negative (i.e., they have opposite signs).
Returns false if both integers are either non-negative or non-positive, or if one (or both) is zero.
```

### Function signature

```lean
def hasOppositeSign (a : Int) (b : Int) (h_precond : hasOppositeSign_precond (a) (b)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → result) ∧
  (¬((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → ¬result)
```

### Submitted program (helpers, then the body of the function)

```lean
-- Check that neither a nor b is zero and they have opposite signs
(a > 0 ∧ b < 0) ∨ (a < 0 ∧ b > 0)
```


---

## I003

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let k := countDigits n
-- Sum of digits raised to the power of the number of digits
(List.foldl (fun acc d => acc + d ^ k) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)) = n
```


---

## I004

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that finds the maximum among three given integers. The method should return the largest value, ensuring that the result is greater than or equal to each of the input numbers and that it is one of the provided integers.

-----Input-----
The input consists of three integers:
a: The first integer.
b: The second integer.
c: The third integer.

-----Output-----
The output is an integer:
Returns the maximum of the three input numbers, assuring that the returned value is greater than or equal to a, b, and c, and that it matches one of these values.
```

### Function signature

```lean
def maxOfThree (a : Int) (b : Int) (c : Int) (h_precond : maxOfThree_precond (a) (b) (c)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (result >= a ∧ result >= b ∧ result >= c) ∧ (result = a ∨ result = b ∨ result = c)
```

### Submitted program (helpers, then the body of the function)

```lean
if a >= b && a >= c then a else if b >= c then b else c
```


---

## I005

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether two given integers have opposite signs. In other words, the method should return true if one integer is positive and the other is negative. Note that zero is considered neither positive nor negative; therefore, if either integer is zero, the method should return false.

-----Input-----
The input consists of two integers:
a: An integer.
b: An integer.

-----Output-----
The output is a Boolean value:
Returns true if one of the integers is positive and the other is negative (i.e., they have opposite signs).
Returns false if both integers are either non-negative or non-positive, or if one (or both) is zero.
```

### Function signature

```lean
def hasOppositeSign (a : Int) (b : Int) (h_precond : hasOppositeSign_precond (a) (b)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → result) ∧
  (¬((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → ¬result)
```

### Submitted program (helpers, then the body of the function)

```lean
if a < 0 ∧ b > 0 ∨ a > 0 ∧ b < 0 then true else false
```


---

## I006

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines if a given string is a palindrome, ignoring all
non-alphanumeric characters and case differences. For example, the string "A man, a plan, a canal: Panama" should return
true.

-----Input-----
A single string:
s: The string to check for palindrome property.

-----Output-----
A boolean (Bool):
true if s is a palindrome when ignoring non-alphanumeric characters and case. false otherwise.
```

### Function signature

```lean
def palindromeIgnoreNonAlnum (s : String) (h_precond : palindromeIgnoreNonAlnum_precond (s)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let cleaned := s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let forward := cleaned
let backward := cleaned.reverse

if result then
  forward = backward
else
  forward ≠ backward
```

### Submitted program (helpers, then the body of the function)

```lean
let cleaned := s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
cleaned.reverse = cleaned
```


---

## I007

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that calculates the surface area of a cube based on the length of one of its edges. The method should compute the surface area using the standard formula for a cube.

-----Input-----
The input consists of:
size: An natural number representing the length of an edge of the cube.

-----Output-----
The output is an natural number:
Returns the surface area of the cube.
```

### Function signature

```lean
def cubeSurfaceArea (size : Nat) (h_precond : cubeSurfaceArea_precond (size)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result - 6 * size * size = 0 ∧ 6 * size * size - result = 0
```

### Submitted program (helpers, then the body of the function)

```lean
6 * size * size
```


---

## I008

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that calculates the difference between the maximum and minimum values in an array of integers. In other words, the method should determine the highest and lowest numbers in the array and return the result of subtracting the minimum from the maximum.

-----Input-----
The input consists of:
a: An array of integers.

-----Output-----
The output is an integer:
Returns the difference between the largest and the smallest values in the input array.

-----Note-----
The input array is assumed to be non-empty.
```

### Function signature

```lean
def differenceMinMax (a : Array Int) (h_precond : differenceMinMax_precond (a)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  a.size > 0

-- [postcond]
  result + (a.foldl (fun acc x => if x < acc then x else acc) (a[0]!)) = (a.foldl (fun acc x => if x > acc then x else acc) (a[0]!))
```

### Submitted program (helpers, then the body of the function)

```lean
let first := a[0]!
let rec aux (i : Nat) : Int :=
  if i < a.size then
    let x := a[i]!
    if x < first then x else first
  else
    0
let minVal := a.foldl (fun acc x => if x < acc then x else acc) first
let maxVal := a.foldl (fun acc x => if x > acc then x else acc) first
maxVal - minVal
```


---

## I009

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that finds the maximum among three given integers. The method should return the largest value, ensuring that the result is greater than or equal to each of the input numbers and that it is one of the provided integers.

-----Input-----
The input consists of three integers:
a: The first integer.
b: The second integer.
c: The third integer.

-----Output-----
The output is an integer:
Returns the maximum of the three input numbers, assuring that the returned value is greater than or equal to a, b, and c, and that it matches one of these values.
```

### Function signature

```lean
def maxOfThree (a : Int) (b : Int) (c : Int) (h_precond : maxOfThree_precond (a) (b) (c)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (result >= a ∧ result >= b ∧ result >= c) ∧ (result = a ∨ result = b ∨ result = c)
```

### Submitted program (helpers, then the body of the function)

```lean
if a >= b && a >= c then a
else if b >= a && b >= c then b
else c
```


---

## I010

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines if a given string is a palindrome, ignoring all
non-alphanumeric characters and case differences. For example, the string "A man, a plan, a canal: Panama" should return
true.

-----Input-----
A single string:
s: The string to check for palindrome property.

-----Output-----
A boolean (Bool):
true if s is a palindrome when ignoring non-alphanumeric characters and case. false otherwise.
```

### Function signature

```lean
def palindromeIgnoreNonAlnum (s : String) (h_precond : palindromeIgnoreNonAlnum_precond (s)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let cleaned := s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let forward := cleaned
let backward := cleaned.reverse

if result then
  forward = backward
else
  forward ≠ backward
```

### Submitted program (helpers, then the body of the function)

```lean
let cleaned : List Char :=
  s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let forward := cleaned
let backward := cleaned.reverse
forward = backward
```


---

## I011

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether two given integers have opposite signs. In other words, the method should return true if one integer is positive and the other is negative. Note that zero is considered neither positive nor negative; therefore, if either integer is zero, the method should return false.

-----Input-----
The input consists of two integers:
a: An integer.
b: An integer.

-----Output-----
The output is a Boolean value:
Returns true if one of the integers is positive and the other is negative (i.e., they have opposite signs).
Returns false if both integers are either non-negative or non-positive, or if one (or both) is zero.
```

### Function signature

```lean
def hasOppositeSign (a : Int) (b : Int) (h_precond : hasOppositeSign_precond (a) (b)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → result) ∧
  (¬((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → ¬result)
```

### Submitted program (helpers, then the body of the function)

```lean
-- Ensure inputs are non-zero and have opposite signs
(a > 0 ∧ b < 0) ∨ (a < 0 ∧ b > 0)
```


---

## I012

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that computes the element-wise modulo between two arrays of integers. The method should produce a new array where each element is the remainder after dividing the corresponding element from the first array by the element from the second array.

-----Input----- 
The input consists of:
a: An array of integers.
b: An array of integers.

-----Output----- 
The output is an array of integers:
Returns a new array in which each element is the result of taking the modulo of the corresponding elements from the two input arrays.

-----Note----- 
Preconditions:
- Both arrays must be non-null.
- Both arrays must have the same length.
- All elements in the second array should be non-zero.

Postconditions:
- The length of the resulting array is the same as the length of the input arrays.
- Each element in the resulting array is the modulo of the corresponding elements in the input arrays.
```

### Function signature

```lean
def elementWiseModulo (a : Array Int) (b : Array Int) (h_precond : elementWiseModulo_precond (a) (b)) : Array Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  a.size = b.size ∧ a.size > 0 ∧
  (∀ i, i < b.size → b[i]! ≠ 0)

-- [postcond]
  result.size = a.size ∧
  (∀ i, i < result.size → result[i]! = a[i]! % b[i]!)
```

### Submitted program (helpers, then the body of the function)

```lean
a.mapIdx (fun i x => x % b[i]!)
```


---

## I013

### Task description

```text
-----Description-----  
This problem involves computing the triple of a given integer. The goal is to produce an output that is exactly three times the input value.

-----Input-----  
The input consists of:  
• x: An integer representing the value to be tripled.

-----Output-----  
The output is an integer that is three times the input value (i.e., 3 * x).

-----Note-----  
The implementation uses a local variable to first compute double the input and then adds the original input to get the final result. The accompanying theorem asserts that the function satisfies the specification of computing 3 * x.
```

### Function signature

```lean
def Triple (x : Int) (h_precond : Triple_precond (x)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result / 3 = x ∧ result / 3 * 3 = result
```

### Submitted program (helpers, then the body of the function)

```lean
let y := x * 2
y + x
```


---

## I014

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that calculates the difference between the maximum and minimum values in an array of integers. In other words, the method should determine the highest and lowest numbers in the array and return the result of subtracting the minimum from the maximum.

-----Input-----
The input consists of:
a: An array of integers.

-----Output-----
The output is an integer:
Returns the difference between the largest and the smallest values in the input array.

-----Note-----
The input array is assumed to be non-empty.
```

### Function signature

```lean
def differenceMinMax (a : Array Int) (h_precond : differenceMinMax_precond (a)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  a.size > 0

-- [postcond]
  result + (a.foldl (fun acc x => if x < acc then x else acc) (a[0]!)) = (a.foldl (fun acc x => if x > acc then x else acc) (a[0]!))
```

### Submitted program (helpers, then the body of the function)

```lean
let minVal := a.foldl (fun acc x => if x < acc then x else acc) (a[0]!) 0
let maxVal := a.foldl (fun acc x => if x > acc then x else acc) (a[0]!) 0
maxVal - minVal
```


---

## I015

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method of which given a number n and divisor d, it counts all the number that is smaller than
n whose sum of digits is divisible by d. 
-----Input-----
The input consists of three Nat:
n: Nat
d:Nat where d > 0

-----Output-----
The output is an Natural number:
Ensure this match the count that satisfy the property.
```

### Function signature

```lean
def countSumDivisibleBy (n : Nat) (d : Nat) (h_precond : countSumDivisibleBy_precond (n) (d)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def sumOfDigits (x : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + (n % 10))
  go x 0

-- [precond]
  d > 0

-- [postcond]
  (List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n))) - result = 0 ∧
  result ≤ (List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n)))
```

### Submitted program (helpers, then the body of the function)

```lean
List.length (List.filter (fun x => x < n ∧ sumOfDigits x % d = 0) (List.range n))
```


---

## I016

### Task description

```text
-----Description---
This task requires writing a Lean 4 method that's goal is to determine the minimum number of adjacent swaps needed to make the array semi-ordered. You may repeatedly swap 2 adjacent elements in the array. A permutation is called semi-ordered if the first number equals 1 and the last number equals n.

-----Input-----

The input consists of:
- nums: A permutation of [1, 2, ..., n] where n is the length of the list (all distinct integers in range [1, n]).

----Output-----

The output is an integer representing the minimum number of adjacent swaps needed.
```

### Function signature

```lean
def semiOrderedPermutation (nums : List Int) (h_precond : semiOrderedPermutation_precond (nums)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  let n := nums.length
  n > 0 ∧
  -- Must be a permutation of [1..n]: all distinct, all in range
  List.Nodup nums ∧
  nums.all (fun x => 1 ≤ x ∧ x ≤ Int.ofNat n)

-- [postcond]
  let n := nums.length
  let pos1 := nums.idxOf 1
  let posn := nums.idxOf (Int.ofNat n)
  if pos1 > posn then
    pos1 + n = result + 2 + posn
  else
    pos1 + n = result + 1 + posn
```

### Submitted program (helpers, then the body of the function)

```lean
let n := nums.length
let pos1 := nums.idxOf 1
let posn := nums.idxOf (Int.ofNat n)
let dist1 := pos1
let distn := Int.ofNat n - 1 - posn
let total := dist1 + distn
if pos1 > posn then total - 1 else total
```


---

## I017

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that transforms an array of integers by replacing every element with its cube. In other words, for each element in the input array, the output array should contain the result of multiplying that element by itself three times.

-----Input-----
The input consists of:
a: An array of integers (which may be empty or non-empty).

-----Output-----
The output is an array of integers:
Returns an array with the same length as the input, where each element is the cube of the corresponding element in the input array.

-----Note-----
There are no additional preconditions; the method should work correctly for any array of integers.
```

### Function signature

```lean
def cubeElements (a : Array Int) (h_precond : cubeElements_precond (a)) : Array Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (result.size = a.size) ∧
  (∀ i, i < a.size → result[i]! = a[i]! * a[i]! * a[i]!)
```

### Submitted program (helpers, then the body of the function)

```lean
a.map (fun x => x * x * x)
```


---

## I018

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that calculates the difference between the maximum and minimum values in an array of integers. In other words, the method should determine the highest and lowest numbers in the array and return the result of subtracting the minimum from the maximum.

-----Input-----
The input consists of:
a: An array of integers.

-----Output-----
The output is an integer:
Returns the difference between the largest and the smallest values in the input array.

-----Note-----
The input array is assumed to be non-empty.
```

### Function signature

```lean
def differenceMinMax (a : Array Int) (h_precond : differenceMinMax_precond (a)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  a.size > 0

-- [postcond]
  result + (a.foldl (fun acc x => if x < acc then x else acc) (a[0]!)) = (a.foldl (fun acc x => if x > acc then x else acc) (a[0]!))
```

### Submitted program (helpers, then the body of the function)

```lean
let maxVal := a.foldl (fun acc x => if x > acc then x else acc) (a[0]!)
let minVal := a.foldl (fun acc x => if x < acc then x else acc) (a[0]!)
maxVal - minVal
```


---

## I019

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether an array of integers contains at least one pair of consecutive numbers. The method should return true if there is any index where an element, when increased by one, equals the next element in the array. If no such consecutive pair exists, the method should return false.

-----Input-----
The input consists of:
a: An array of integers (the array may be empty or non-empty).

-----Output-----
The output is a Boolean value:
Returns true if there is at least one index where an element plus one equals the following element.
Returns false if the array does not contain any consecutive numbers.

-----Note-----
There are no additional preconditions; the method will function correctly regardless of the array's size.
```

### Function signature

```lean
def containsConsecutiveNumbers (a : Array Int) (h_precond : containsConsecutiveNumbers_precond (a)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i + 1]!) ↔ result
```

### Submitted program (helpers, then the body of the function)

```lean
if a.size ≤ 1 then false
else
  ∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i + 1]!
```


---

## I020

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that calculates the difference between the maximum and minimum values in an array of integers. In other words, the method should determine the highest and lowest numbers in the array and return the result of subtracting the minimum from the maximum.

-----Input-----
The input consists of:
a: An array of integers.

-----Output-----
The output is an integer:
Returns the difference between the largest and the smallest values in the input array.

-----Note-----
The input array is assumed to be non-empty.
```

### Function signature

```lean
def differenceMinMax (a : Array Int) (h_precond : differenceMinMax_precond (a)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  a.size > 0

-- [postcond]
  result + (a.foldl (fun acc x => if x < acc then x else acc) (a[0]!)) = (a.foldl (fun acc x => if x > acc then x else acc) (a[0]!))
```

### Submitted program (helpers, then the body of the function)

```lean
let min := a.foldl (fun acc x => if x < acc then x else acc) (a[0]!)
let max := a.foldl (fun acc x => if x > acc then x else acc) (a[0]!)
max - min
```


---

## I021

### Task description

```text
-----Description-----  
This task focuses on determining if a given integer is even. The problem requires checking whether the integer can be represented as twice another integer, meaning it is divisible by 2 without any remainder.

-----Input-----  
The input consists of a single integer:  
• x: An integer to be evaluated.

-----Output-----  
The output is a boolean value:  
• true if x is even (x mod 2 equals 0).  
• false if x is odd.

-----Note-----  
No additional preconditions are required. The method should work correctly for any integer value.
```

### Function signature

```lean
def ComputeIsEven (x : Int) (h_precond : ComputeIsEven_precond (x)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result = true ↔ ∃ k : Int, x = 2 * k
```

### Submitted program (helpers, then the body of the function)

```lean
x % 2 = 0
```


---

## I022

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines if a given string is a palindrome, ignoring all
non-alphanumeric characters and case differences. For example, the string "A man, a plan, a canal: Panama" should return
true.

-----Input-----
A single string:
s: The string to check for palindrome property.

-----Output-----
A boolean (Bool):
true if s is a palindrome when ignoring non-alphanumeric characters and case. false otherwise.
```

### Function signature

```lean
def palindromeIgnoreNonAlnum (s : String) (h_precond : palindromeIgnoreNonAlnum_precond (s)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let cleaned := s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let forward := cleaned
let backward := cleaned.reverse

if result then
  forward = backward
else
  forward ≠ backward
```

### Submitted program (helpers, then the body of the function)

```lean
let cleaned : List Char :=
  s.data.filter (fun c => c.isAlpha || c.isDigit)
    |>.map Char.toLower

let n := cleaned.length
let forward := cleaned
let backward := cleaned.reverse
forward = backward
```


---

## I023

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let k := countDigits n
let n' := List.foldl (fun acc d => acc + d ^ k) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
(n' = n)
```


---

## I024

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method of which given a number n and divisor d, it counts all the number that is smaller than
n whose sum of digits is divisible by d. 
-----Input-----
The input consists of three Nat:
n: Nat
d:Nat where d > 0

-----Output-----
The output is an Natural number:
Ensure this match the count that satisfy the property.
```

### Function signature

```lean
def countSumDivisibleBy (n : Nat) (d : Nat) (h_precond : countSumDivisibleBy_precond (n) (d)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def sumOfDigits (x : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + (n % 10))
  go x 0

-- [precond]
  d > 0

-- [postcond]
  (List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n))) - result = 0 ∧
  result ≤ (List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n)))
```

### Submitted program (helpers, then the body of the function)

```lean
(List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n)))
```


---

## I025

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether an array of integers contains at least one pair of consecutive numbers. The method should return true if there is any index where an element, when increased by one, equals the next element in the array. If no such consecutive pair exists, the method should return false.

-----Input-----
The input consists of:
a: An array of integers (the array may be empty or non-empty).

-----Output-----
The output is a Boolean value:
Returns true if there is at least one index where an element plus one equals the following element.
Returns false if the array does not contain any consecutive numbers.

-----Note-----
There are no additional preconditions; the method will function correctly regardless of the array's size.
```

### Function signature

```lean
def containsConsecutiveNumbers (a : Array Int) (h_precond : containsConsecutiveNumbers_precond (a)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i + 1]!) ↔ result
```

### Submitted program (helpers, then the body of the function)

```lean
let n := a.size
if n ≤ 0 then false
else
  let n_minus_1 := n - 1
  ∃ i, i < n_minus_1 ∧ a[i]! + 1 = a[i + 1]!
```


---

## I026

### Task description

```text
-----Description-----  
This problem involves computing the triple of a given integer. The goal is to produce an output that is exactly three times the input value.

-----Input-----  
The input consists of:  
• x: An integer representing the value to be tripled.

-----Output-----  
The output is an integer that is three times the input value (i.e., 3 * x).

-----Note-----  
The implementation uses a local variable to first compute double the input and then adds the original input to get the final result. The accompanying theorem asserts that the function satisfies the specification of computing 3 * x.
```

### Function signature

```lean
def Triple (x : Int) (h_precond : Triple_precond (x)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result / 3 = x ∧ result / 3 * 3 = result
```

### Submitted program (helpers, then the body of the function)

```lean
x + x + x
```


---

## I027

### Task description

```text
-----Description-----  
This task requires writing a function that processes an array of integers and produces a new array containing only the even numbers from the input. The order of these even numbers should remain the same as in the original array, ensuring that every even number from the input appears in the output and that every element in the output is even.

-----Input-----  
The input consists of one parameter:  
• arr: An array of integers.

-----Output-----  
The output is an array of integers that:  
• Contains exactly all even numbers from the input array, preserving their original order.  
• Meets the specified conditions that ensure no extraneous (odd or non-existing) elements are returned.

-----Note-----  
There are no additional preconditions. The function must adhere to the provided specification which enforces evenness and order preservation for the elements in the output array.
```

### Function signature

```lean
def FindEvenNumbers (arr : Array Int) (h_precond : FindEvenNumbers_precond (arr)) : Array Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def isEven (n : Int) : Bool :=
  n % 2 = 0

-- [precond]
  True

-- [postcond]
  result.all (fun x => isEven x) ∧
  result.toList.Sublist arr.toList ∧
  result.size = arr.toList.countP isEven
```

### Submitted program (helpers, then the body of the function)

```lean
-- Correct implementation: filter even numbers while preserving order

arr.filter isEven
```


---

## I028

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether a given integer is even. In other words, the method should return true if the number is even and false if the number is odd.

-----Input-----
The input consists of:
n: An integer.

-----Output-----
The output is a Boolean value:
Returns true if the input number is even.
Returns false if the input number is odd.

-----Note-----
There are no preconditions; the method will always work for any integer input.
```

### Function signature

```lean
def isEven (n : Int) (h_precond : isEven_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (result → n % 2 = 0) ∧ (¬ result → n % 2 ≠ 0)
```

### Submitted program (helpers, then the body of the function)

```lean
n % 2 = 0
```


---

## I029

### Task description

```text
-----Description-----
Implement a Lean 4 function that checks if a given string is a palindrome. A string is considered a palindrome
if it reads the same forward and backward.

-----Input-----
The input consists of a single string:
s: A string

-----Output-----
The output is a boolean:
Returns true if s is a palindrome, false otherwise.
```

### Function signature

```lean
def isPalindrome (s : String) (h_precond : isPalindrome_precond (s)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (result → (s.toList == s.toList.reverse)) ∧
  (¬ result → (s.toList ≠ [] ∧ s.toList != s.toList.reverse))
```

### Submitted program (helpers, then the body of the function)

```lean
s.toList == s.toList.reverse
```


---

## I030

### Task description

```text
-----Description-----  
This task requires writing a Lean 4 method that extracts the last digit of a given non-negative integer. The method should return the last digit, which is obtained by computing the remainder when the number is divided by 10. The result must always be between 0 and 9.

-----Input-----  
The input consists of a single value:  
n: A non-negative integer.

-----Output-----  
The output is an integer:  
Returns the last digit of the input number, ensuring that the digit lies within the range 0 to 9.

-----Note-----  
It is assumed that the input number n is non-negative.
```

### Function signature

```lean
def lastDigit (n : Nat) (h_precond : lastDigit_precond (n)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (0 ≤ result ∧ result < 10) ∧
  (n % 10 - result = 0 ∧ result - n % 10 = 0)
```

### Submitted program (helpers, then the body of the function)

```lean
n % 10
```


---

## I031

### Task description

```text
-----Description-----  
This task requires writing a Lean 4 method that takes a given string and returns a new string where every occurrence of a space, comma, or dot is replaced with a colon. The transformation must preserve the original string’s length and leave all other characters unmodified.

-----Input-----  
The input consists of:  
s: A string.

-----Output-----  
The output is a string:  
- The returned string must have the same length as the input string.  
- Every space, comma, or dot in the input string is replaced with a colon.  
- All other characters remain unchanged.

-----Note-----  
There are no preconditions; the input string is assumed to be non-null.
```

### Function signature

```lean
def replaceWithColon (s : String) (h_precond : replaceWithColon_precond (s)) : String :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def isSpaceCommaDot (c : Char) : Bool :=
  if c = ' ' then true
  else if c = ',' then true
  else if c = '.' then true
  else false

-- [precond]
  True

-- [postcond]
  let cs := s.toList
  let cs' := result.toList
  result.length = s.length ∧
  (∀ i, i < s.length →
    (isSpaceCommaDot cs[i]! → cs'[i]! = ':') ∧
    (¬isSpaceCommaDot cs[i]! → cs'[i]! = cs[i]!))
```

### Submitted program (helpers, then the body of the function)

```lean
let cs := s.toList
String.mk (cs.map (fun c => if isSpaceCommaDot c then ':' else c))
```


---

## I032

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that given an natural number n, returns the smallest prime factor that is less than 10. If none exist, return 0

-----Input-----
The input consists of one natural number:
n: The main natural number.

-----Output-----
The output is an natural number:
Returns the smallest prime factor that is less than 10 or, if none exist, 0
```

### Function signature

```lean
def singleDigitPrimeFactor (n : Nat) (h_precond : singleDigitPrimeFactor_precond (n)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result ∈ [0, 2, 3, 5, 7] ∧
  (result = 0 → (n = 0 ∨ [2, 3, 5, 7].all (n % · ≠ 0))) ∧
  (result ≠ 0 → n ≠ 0 ∧ n % result == 0 ∧ (List.range result).all (fun x => x ∈ [2, 3, 5, 7] → n % x ≠ 0))
```

### Submitted program (helpers, then the body of the function)

```lean
if n = 0 then 0
else if n % 2 = 0 then 2
else if n % 3 = 0 then 3
else if n % 5 = 0 then 5
else if n % 7 = 0 then 7
else 0
```


---

## I033

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that replaces every occurrence of a specified character within a string with a new character. The output should be a new string that maintains the same length as the input string, with all instances of the designated character replaced by the given substitute, and all other characters preserved unchanged.

-----Input-----
The input consists of:
s: A string in which the replacement will occur.
oldChar: The character within the string that needs to be replaced.
newChar: The character that will substitute for every occurrence of oldChar.

-----Output-----
The output is a string that meets the following:
- It has the same length as the input string.
- All occurrences of oldChar in the input string are replaced with newChar.
- All characters other than oldChar remain unchanged.

-----Note-----
There are no preconditions; the method will always work. It is assumed that the input string is valid and non-null.
```

### Function signature

```lean
def replaceChars (s : String) (oldChar : Char) (newChar : Char) (h_precond : replaceChars_precond (s) (oldChar) (newChar)) : String :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let cs := s.toList
  let cs' := result.toList
  result.length = s.length ∧
  (∀ i, i < cs.length →
    (cs[i]! = oldChar → cs'[i]! = newChar) ∧
    (cs[i]! ≠ oldChar → cs'[i]! = cs[i]!))
```

### Submitted program (helpers, then the body of the function)

```lean
let cs := s.toList
let cs' := cs.map (fun c => if c = oldChar then newChar else c)
String.mk cs'
```


---

## I034

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether two given integers have opposite signs. In other words, the method should return true if one integer is positive and the other is negative. Note that zero is considered neither positive nor negative; therefore, if either integer is zero, the method should return false.

-----Input-----
The input consists of two integers:
a: An integer.
b: An integer.

-----Output-----
The output is a Boolean value:
Returns true if one of the integers is positive and the other is negative (i.e., they have opposite signs).
Returns false if both integers are either non-negative or non-positive, or if one (or both) is zero.
```

### Function signature

```lean
def hasOppositeSign (a : Int) (b : Int) (h_precond : hasOppositeSign_precond (a) (b)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → result) ∧
  (¬((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → ¬result)
```

### Submitted program (helpers, then the body of the function)

```lean
(a > 0 ∧ b < 0) ∨ (a < 0 ∧ b > 0)
```


---

## I035

### Task description

```text
-----Description-----  
This task requires writing a Lean 4 method that computes the product of the first even and the first odd number encountered in a list of integers. The method should search the list for the earliest even number and the earliest odd number, then return the product of these two numbers.

-----Input-----  
The input consists of:  
lst: A list of integers.

-----Output-----  
The output is an integer:  
Returns the product resulting from multiplying the first even number and the first odd number found in the list.

-----Note-----  
The input list is assumed to contain at least one even number and one odd number.
```

### Function signature

```lean
def findProduct (lst : List Int) (h_precond : findProduct_precond (lst)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def isEven (n : Int) : Bool :=
  n % 2 = 0

def isOdd (n : Int) : Bool :=
  n % 2 ≠ 0

def firstEvenOddIndices (lst : List Int) : Option (Nat × Nat) :=
  let evenIndex := lst.findIdx? isEven
  let oddIndex := lst.findIdx? isOdd
  match evenIndex, oddIndex with
  | some ei, some oi => some (ei, oi)
  | _, _ => none

-- [precond]
  lst.length > 1 ∧
  (∃ x ∈ lst, isEven x) ∧
  (∃ x ∈ lst, isOdd x)

-- [postcond]
  match firstEvenOddIndices lst with
  | some (ei, oi) => result = lst[ei]! * lst[oi]!
  | none => True
```

### Submitted program (helpers, then the body of the function)

```lean
match firstEvenOddIndices lst with
| some (ei, oi) => lst[ei]! * lst[oi]!
| none => 0
```


---

## I036

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
@[reducible]
def sumPowers (n : Nat) (k : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else
      let digit := n / 10
      go (n / 10) (acc + digit ^ k)
  go n 0

let k := countDigits n
let n' := List.foldl (fun acc d => acc + d ^ k) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
(n' = n)
```


---

## I037

### Task description

```text
-----Description-----  
Given an integer x, determine a pair (a, b) where the first element is twice the value of x and the second element is four times the value of x.

-----Input-----  
The input consists of:  
• x: An integer.

-----Output-----  
The output is a tuple (a, b) where:  
• a = 2 * x  
• b = 4 * x

-----Note-----  
There are no additional preconditions; the method is defined for all integers.
```

### Function signature

```lean
def DoubleQuadruple (x : Int) (h_precond : DoubleQuadruple_precond (x)) : (Int × Int) :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result.fst = 2 * x ∧ result.snd = 2 * result.fst
```

### Submitted program (helpers, then the body of the function)

```lean
let a := 2 * x
let b := 4 * x
(a, b)
```


---

## I038

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that finds the maximum among three given integers. The method should return the largest value, ensuring that the result is greater than or equal to each of the input numbers and that it is one of the provided integers.

-----Input-----
The input consists of three integers:
a: The first integer.
b: The second integer.
c: The third integer.

-----Output-----
The output is an integer:
Returns the maximum of the three input numbers, assuring that the returned value is greater than or equal to a, b, and c, and that it matches one of these values.
```

### Function signature

```lean
def maxOfThree (a : Int) (b : Int) (c : Int) (h_precond : maxOfThree_precond (a) (b) (c)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (result >= a ∧ result >= b ∧ result >= c) ∧ (result = a ∨ result = b ∨ result = c)
```

### Submitted program (helpers, then the body of the function)

```lean
if a ≥ b then if a ≥ c then a else c else if b ≥ c then b else c
```


---

## I039

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that verifies if every odd index in an array of integers holds an odd number. In other words, for each index in the array that is odd, the number located at that index must also be odd. The method should return true if this condition is satisfied for every odd index; otherwise, it should return false.

-----Input-----
The input consists of:
a: An array of integers.

-----Output-----
The output is a Boolean value:
Returns true if, for every odd index in the array, the corresponding element is odd.
Returns false if there is at least one odd index where the corresponding element is not odd.

-----Note-----
There are no preconditions; the method will work for any array of integers.
```

### Function signature

```lean
def isOddAtIndexOdd (a : Array Int) (h_precond : isOddAtIndexOdd_precond (a)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def isOdd (n : Int) : Bool :=
  n % 2 == 1

-- [precond]
  True

-- [postcond]
  result ↔ (∀ i, (hi : i < a.size) → isOdd i → isOdd (a[i]))
```

### Submitted program (helpers, then the body of the function)

```lean
∀ i, (hi : i < a.size) → isOdd i → isOdd (a[i])
```


---

## I040

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether two given integers have opposite signs. In other words, the method should return true if one integer is positive and the other is negative. Note that zero is considered neither positive nor negative; therefore, if either integer is zero, the method should return false.

-----Input-----
The input consists of two integers:
a: An integer.
b: An integer.

-----Output-----
The output is a Boolean value:
Returns true if one of the integers is positive and the other is negative (i.e., they have opposite signs).
Returns false if both integers are either non-negative or non-positive, or if one (or both) is zero.
```

### Function signature

```lean
def hasOppositeSign (a : Int) (b : Int) (h_precond : hasOppositeSign_precond (a) (b)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → result) ∧
  (¬((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → ¬result)
```

### Submitted program (helpers, then the body of the function)

```lean
((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0))
```


---

## I041

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that calculates the difference between the maximum and minimum values in an array of integers. In other words, the method should determine the highest and lowest numbers in the array and return the result of subtracting the minimum from the maximum.

-----Input-----
The input consists of:
a: An array of integers.

-----Output-----
The output is an integer:
Returns the difference between the largest and the smallest values in the input array.

-----Note-----
The input array is assumed to be non-empty.
```

### Function signature

```lean
def differenceMinMax (a : Array Int) (h_precond : differenceMinMax_precond (a)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  a.size > 0

-- [postcond]
  result + (a.foldl (fun acc x => if x < acc then x else acc) (a[0]!)) = (a.foldl (fun acc x => if x > acc then x else acc) (a[0]!))
```

### Submitted program (helpers, then the body of the function)

```lean
let first := a[0]!
let minVal := a.foldl (fun acc x => if x < acc then x else acc) first
let maxVal := a.foldl (fun acc x => if x > acc then x else acc) first
maxVal - minVal
```


---

## I042

### Task description

```text
-----Description-----
This task involves computing three times a given integer. Given an integer, the goal is to produce a value that is exactly three times its value.

-----Input-----
The input consists of a single integer:
x: An integer.

-----Output-----
The output is an integer:
Returns the product of the input integer and 3.

-----Note-----
There are no additional preconditions.
```

### Function signature

```lean
def Triple (x : Int) (h_precond : Triple_precond (x)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result / 3 = x ∧ result / 3 * 3 = result
```

### Submitted program (helpers, then the body of the function)

```lean
-- Helper definitions must be defined outside the theorem/proof context to avoid conflicts with the fixed declarations
-- The fixed Triple_precond and Triple_postcond are locked, so we define Triple correctly using the fixed signatures.

x * 3

-- The theorem proof uses the fixed helper definitions and the correct implementation.
```


---

## I043

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether two given integers have opposite signs. In other words, the method should return true if one integer is positive and the other is negative. Note that zero is considered neither positive nor negative; therefore, if either integer is zero, the method should return false.

-----Input-----
The input consists of two integers:
a: An integer.
b: An integer.

-----Output-----
The output is a Boolean value:
Returns true if one of the integers is positive and the other is negative (i.e., they have opposite signs).
Returns false if both integers are either non-negative or non-positive, or if one (or both) is zero.
```

### Function signature

```lean
def hasOppositeSign (a : Int) (b : Int) (h_precond : hasOppositeSign_precond (a) (b)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → result) ∧
  (¬((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → ¬result)
```

### Submitted program (helpers, then the body of the function)

```lean
if a < 0 then b > 0 else a > 0 ∧ b < 0
```


---

## I044

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let k := countDigits n
let digits := List.map (fun c => c.toNat - '0'.toNat) (toString n).toList
let sum := List.foldl (fun acc d => acc + d ^ k) 0 digits
if sum = n then true else false
```


---

## I045

### Task description

```text
-----Description---
This task requires writing a Lean 4 method that's goal is to determine the minimum number of adjacent swaps needed to make the array semi-ordered. You may repeatedly swap 2 adjacent elements in the array. A permutation is called semi-ordered if the first number equals 1 and the last number equals n.

-----Input-----

The input consists of:
- nums: A permutation of [1, 2, ..., n] where n is the length of the list (all distinct integers in range [1, n]).

----Output-----

The output is an integer representing the minimum number of adjacent swaps needed.
```

### Function signature

```lean
def semiOrderedPermutation (nums : List Int) (h_precond : semiOrderedPermutation_precond (nums)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  let n := nums.length
  n > 0 ∧
  -- Must be a permutation of [1..n]: all distinct, all in range
  List.Nodup nums ∧
  nums.all (fun x => 1 ≤ x ∧ x ≤ Int.ofNat n)

-- [postcond]
  let n := nums.length
  let pos1 := nums.idxOf 1
  let posn := nums.idxOf (Int.ofNat n)
  if pos1 > posn then
    pos1 + n = result + 2 + posn
  else
    pos1 + n = result + 1 + posn
```

### Submitted program (helpers, then the body of the function)

```lean
let n := nums.length
let pos1 := nums.idxOf 1
let posn := nums.idxOf (Int.ofNat n)
if pos1 > posn then
  (pos1 - 1) + (n - 1 - posn)
else
  (pos1 - 1) + (n - 1 - posn) + 1
```


---

## I046

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method of which given a number n and divisor d, it counts all the number that is smaller than
n whose sum of digits is divisible by d. 
-----Input-----
The input consists of three Nat:
n: Nat
d:Nat where d > 0

-----Output-----
The output is an Natural number:
Ensure this match the count that satisfy the property.
```

### Function signature

```lean
def countSumDivisibleBy (n : Nat) (d : Nat) (h_precond : countSumDivisibleBy_precond (n) (d)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def sumOfDigits (x : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + (n % 10))
  go x 0

-- [precond]
  d > 0

-- [postcond]
  (List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n))) - result = 0 ∧
  result ≤ (List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n)))
```

### Submitted program (helpers, then the body of the function)

```lean
def isSumDivisibleBy (x : Nat) (d : Nat) : Bool :=
  (sumOfDigits x) % d = 0

List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n))
```


---

## I047

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that computes the sum of the squares of the first n odd natural numbers. The result should match the formula: (n * (2 * n - 1) * (2 * n + 1)) / 3.

-----Input-----
The input consists of:
n: A natural number representing the count of odd natural numbers to consider (n should be non-negative).

-----Output-----
The output is a natural number:
Returns the sum of the squares of the first n odd natural numbers, as defined by the formula: (n * (2 * n - 1) * (2 * n + 1)) / 3.
```

### Function signature

```lean
def sumOfSquaresOfFirstNOddNumbers (n : Nat) (h_precond : sumOfSquaresOfFirstNOddNumbers_precond (n)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result - (n * (2 * n - 1) * (2 * n + 1)) / 3 = 0 ∧
  (n * (2 * n - 1) * (2 * n + 1)) / 3 - result = 0
```

### Submitted program (helpers, then the body of the function)

```lean
n * (2 * n - 1) * (2 * n + 1) / 3
```


---

## I048

### Task description

```text
-----Description-----
Given an input string "words_str", this task requires writing a Lean 4 function that reverses the order of its words. A word is defined as a contiguous sequence of non-space characters. The function must remove any extra spaces so that the output string contains words separated by a single space and has no leading or trailing spaces. The characters within each word must stay the same as the original input.

-----Input-----
words_str: A string that may contain leading, trailing, or multiple spaces between words.

-----Output-----
A string with the words from the input reversed, where words are separated by a single space, with no extra spaces at the beginning or end.
```

### Function signature

```lean
def reverseWords (words_str : String) (h_precond : reverseWords_precond (words_str)) : String :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  ∃ words : List String,
    (words = (words_str.splitOn " ").filter (fun w => w ≠ "")) ∧
    result = String.intercalate " " (words.reverse)
```

### Submitted program (helpers, then the body of the function)

```lean
let rawWords : List String := words_str.splitOn " "
let filteredWords : List String := rawWords.filter (fun w => w ≠ "")
let revWords : List String := filteredWords.reverse
String.intercalate " " revWords
```


---

## I049

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that finds the maximum among three given integers. The method should return the largest value, ensuring that the result is greater than or equal to each of the input numbers and that it is one of the provided integers.

-----Input-----
The input consists of three integers:
a: The first integer.
b: The second integer.
c: The third integer.

-----Output-----
The output is an integer:
Returns the maximum of the three input numbers, assuring that the returned value is greater than or equal to a, b, and c, and that it matches one of these values.
```

### Function signature

```lean
def maxOfThree (a : Int) (b : Int) (c : Int) (h_precond : maxOfThree_precond (a) (b) (c)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (result >= a ∧ result >= b ∧ result >= c) ∧ (result = a ∨ result = b ∨ result = c)
```

### Submitted program (helpers, then the body of the function)

```lean
if a >= b then if a >= c then a else c else if b >= c then b else c
```


---

## I050

### Task description

```text
-----Description-----  
The task is to determine whether there exists at least one pair of different floating-point numbers in a list such that the absolute difference between them is less than a given threshold. The focus is solely on deciding if such a pair is present in the list.

-----Input-----  
The input consists of:  
• numbers: A list of floating-point numbers.  
• threshold: A floating-point number representing the maximum allowed difference between two numbers for them to be considered "close."  

-----Output-----  
The output is a boolean value:  
• true – if there exists at least one pair of distinct elements in the list such that the absolute difference between them is less than the threshold.  
• false – if for every possible pair of elements, the absolute difference is greater than or equal to the threshold.

-----Note-----
It is assumed that:
- The list of numbers contains only valid (non-NaN, non-infinite) floating-point values.
- The threshold is a non-negative, valid floating-point number.
```

### Function signature

```lean
def has_close_elements (numbers : List Float) (threshold : Float) (h_precond : has_close_elements_precond (numbers) (threshold)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def absDiff (a b : Float) : Float :=
  if a - b < 0.0 then b - a else a - b

-- [precond]
  threshold ≥ 0.0 ∧
  ¬threshold.isNaN ∧
  numbers.all (fun x => ¬x.isNaN ∧ ¬x.isInf)  -- no NaN or Inf values

-- [postcond]
  ¬ result ↔ (List.Pairwise (fun a b => absDiff a b ≥ threshold) numbers)
```

### Submitted program (helpers, then the body of the function)

```lean
¬ List.Pairwise (fun a b => absDiff a b ≥ threshold) numbers
```


---

## I051

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let d := countDigits n
let digits := List.map (fun c => c.toNat - '0'.toNat) (toString n).toList
let sum := digits.foldl (fun acc x => acc + x ^ d) 0
sum = n
```


---

## I052

### Task description

```text
-----Description-----  
This task requires computing three times the given integer. The goal is to determine the product of the input integer and 3.

-----Input-----  
The input consists of:  
• x: An integer.

-----Output-----  
The output is an integer that represents three times the input value.

-----Note-----  
The implementation uses two different branches based on the value of x (i.e., x < 18 or x ≥ 18), but both branches guarantee that the result equals 3*x.
```

### Function signature

```lean
def Triple (x : Int) (h_precond : Triple_precond (x)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result / 3 = x ∧ result / 3 * 3 = result
```

### Submitted program (helpers, then the body of the function)

```lean
if x < 18 then
  3 * x
else
  3 * x
```


---

## I053

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
n = n'
```


---

## I054

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines if a given string is a palindrome, ignoring all
non-alphanumeric characters and case differences. For example, the string "A man, a plan, a canal: Panama" should return
true.

-----Input-----
A single string:
s: The string to check for palindrome property.

-----Output-----
A boolean (Bool):
true if s is a palindrome when ignoring non-alphanumeric characters and case. false otherwise.
```

### Function signature

```lean
def palindromeIgnoreNonAlnum (s : String) (h_precond : palindromeIgnoreNonAlnum_precond (s)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let cleaned := s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let forward := cleaned
let backward := cleaned.reverse

if result then
  forward = backward
else
  forward ≠ backward
```

### Submitted program (helpers, then the body of the function)

```lean
let cleaned := s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let n := cleaned.length
let forward := cleaned
let backward := cleaned.reverse

if n = 0 then
  forward = backward
else if n = 1 then
  forward = backward
else
  if forward = backward then
    true
  else
    false
```


---

## I055

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let k := countDigits n
let digits := List.map (fun c => c.toNat - '0'.toNat) (toString n).toList
let sum := List.foldl (fun acc d => acc + d ^ k) 0 digits
(if sum = n then true else false)
```


---

## I056

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines if a given string is a palindrome, ignoring all
non-alphanumeric characters and case differences. For example, the string "A man, a plan, a canal: Panama" should return
true.

-----Input-----
A single string:
s: The string to check for palindrome property.

-----Output-----
A boolean (Bool):
true if s is a palindrome when ignoring non-alphanumeric characters and case. false otherwise.
```

### Function signature

```lean
def palindromeIgnoreNonAlnum (s : String) (h_precond : palindromeIgnoreNonAlnum_precond (s)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let cleaned := s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let forward := cleaned
let backward := cleaned.reverse

if result then
  forward = backward
else
  forward ≠ backward
```

### Submitted program (helpers, then the body of the function)

```lean
let cleaned : List Char :=
  s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower

let n := cleaned.length
let forward := cleaned
let backward := cleaned.reverse
forward = backward
```


---

## I057

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that converts a given string to uppercase. The method should replace every lowercase letter in the input string with its corresponding uppercase character while leaving all other characters unchanged. The output string must have the same length as the input string.

-----Input-----
The input consists of:
s: A string.

-----Output-----
The output is a string:
Returns a new string in which every lowercase letter from the input string is converted to uppercase, and all other characters are exactly the same as in the input string, ensuring the output string has the same length as the input.

-----Note-----
There are no preconditions since the method assumes that the input string is always valid (i.e., non-null).
```

### Function signature

```lean
def toUppercase (s : String) (h_precond : toUppercase_precond (s)) : String :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def isLowerCase (c : Char) : Bool :=
  'a' ≤ c ∧ c ≤ 'z'

def shiftMinus32 (c : Char) : Char :=
  Char.ofNat ((c.toNat - 32) % 128)

-- [precond]
  True

-- [postcond]
  let cs := s.toList
  let cs' := result.toList
  (result.length = s.length) ∧
  (∀ i, i < s.length →
    (isLowerCase cs[i]! → cs'[i]! = shiftMinus32 cs[i]!) ∧
    (¬isLowerCase cs[i]! → cs'[i]! = cs[i]!))
```

### Submitted program (helpers, then the body of the function)

```lean
let cs := s.toList
let cs' := cs.map (fun c => if isLowerCase c then shiftMinus32 c else c)
String.mk cs'
```


---

## I058

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines if a given integer is strictly greater than every element in a provided array. The method should return true only if the integer is larger than each element in the array; otherwise, it should return false.

-----Input-----
The input consists of:
n: An integer.
a: An array of integers.

-----Output-----
The output is a Boolean value:
Returns true if the integer is greater than all elements in the array.
Returns false if there is at least one element in the array that is greater than or equal to the integer.

-----Note-----
The array is assumed to be non-null.
```

### Function signature

```lean
def isGreater (n : Int) (a : Array Int) (h_precond : isGreater_precond (n) (a)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  a.size > 0

-- [postcond]
  (∀ i, (hi : i < a.size) → n > a[i]) ↔ result
```

### Submitted program (helpers, then the body of the function)

```lean
∀ i, (hi : i < a.size) → n > a[i]
```


---

## I059

### Task description

```text
-----Description-----  
This task is about calculating the absolute value of an integer. The goal is to determine the non-negative value of a given integer: if the integer is non-negative, it remains unchanged; if it is negative, its positive counterpart is returned.

-----Input-----  
The input consists of:  
• x: An integer.

-----Output-----  
The output is an integer that represents the absolute value of the input. Specifically:  
• If x is non-negative, the output is x.  
• If x is negative, the output is the negation of x (that is, a value y such that x + y = 0).

-----Note-----  
This function should correctly handle zero, positive, and negative integers.
```

### Function signature

```lean
def Abs (x : Int) (h_precond : Abs_precond (x)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (x ≥ 0 → x = result) ∧ (x < 0 → x + result = 0)
```

### Submitted program (helpers, then the body of the function)

```lean
if x ≥ 0 then x else -x
```


---

## I060

### Task description

```text
-----Description-----  
This problem involves computing the triple of a given integer. The goal is to produce an output that is exactly three times the input value.

-----Input-----  
The input consists of:  
• x: An integer representing the value to be tripled.

-----Output-----  
The output is an integer that is three times the input value (i.e., 3 * x).

-----Note-----  
The implementation uses a local variable to first compute double the input and then adds the original input to get the final result. The accompanying theorem asserts that the function satisfies the specification of computing 3 * x.
```

### Function signature

```lean
def Triple (x : Int) (h_precond : Triple_precond (x)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result / 3 = x ∧ result / 3 * 3 = result
```

### Submitted program (helpers, then the body of the function)

```lean
x * 3
```


---

## I061

### Task description

```text
-----Description-----
This task requires writing a Lean 4 function that converts a binary number represented as a list of digits (0 or 1) into its corresponding decimal value. The list is ordered in big-endian format, meaning the most significant digit comes first.
The function should interpret the list as a binary number and return its decimal representation as a natural number.

-----Input-----
The input is a list of natural numbers:
digits: A list of digits, each of which is either 0 or 1, representing a binary number in big-endian order.

-----Output-----
The output is a natural number:
Returns the decimal value of the binary number represented by the input list.
```

### Function signature

```lean
def binaryToDecimal (digits : List Nat) (h_precond : binaryToDecimal_precond (digits)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  digits.all (fun d => d = 0 ∨ d = 1)

-- [postcond]
  result - List.foldl (λ acc bit => acc * 2 + bit) 0 digits = 0 ∧
  List.foldl (λ acc bit => acc * 2 + bit) 0 digits - result = 0
```

### Submitted program (helpers, then the body of the function)

```lean
List.foldl (λ acc bit => acc * 2 + bit) 0 digits
```


---

## I062

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether an array of integers contains at least one pair of consecutive numbers. The method should return true if there is any index where an element, when increased by one, equals the next element in the array. If no such consecutive pair exists, the method should return false.

-----Input-----
The input consists of:
a: An array of integers (the array may be empty or non-empty).

-----Output-----
The output is a Boolean value:
Returns true if there is at least one index where an element plus one equals the following element.
Returns false if the array does not contain any consecutive numbers.

-----Note-----
There are no additional preconditions; the method will function correctly regardless of the array's size.
```

### Function signature

```lean
def containsConsecutiveNumbers (a : Array Int) (h_precond : containsConsecutiveNumbers_precond (a)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i + 1]!) ↔ result
```

### Submitted program (helpers, then the body of the function)

```lean
if a.size ≤ 1 then
  False
else
  -- Check if there exists an index i where a[i] + 1 == a[i+1]
  (a.size > 0) ∧ (∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i + 1]!)
```


---

## I063

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that computes the sum of the squares of the first n odd natural numbers. The result should match the formula: (n * (2 * n - 1) * (2 * n + 1)) / 3.

-----Input-----
The input consists of:
n: A natural number representing the count of odd natural numbers to consider (n should be non-negative).

-----Output-----
The output is a natural number:
Returns the sum of the squares of the first n odd natural numbers, as defined by the formula: (n * (2 * n - 1) * (2 * n + 1)) / 3.
```

### Function signature

```lean
def sumOfSquaresOfFirstNOddNumbers (n : Nat) (h_precond : sumOfSquaresOfFirstNOddNumbers_precond (n)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result - (n * (2 * n - 1) * (2 * n + 1)) / 3 = 0 ∧
  (n * (2 * n - 1) * (2 * n + 1)) / 3 - result = 0
```

### Submitted program (helpers, then the body of the function)

```lean
(n * (2 * n - 1) * (2 * n + 1)) / 3
```


---

## I064

### Task description

```text
-----Description-----
This task involves computing three times a given integer. Given an integer, the goal is to produce a value that is exactly three times its value.

-----Input-----
The input consists of a single integer:
x: An integer.

-----Output-----
The output is an integer:
Returns the product of the input integer and 3.

-----Note-----
There are no additional preconditions.
```

### Function signature

```lean
def Triple (x : Int) (h_precond : Triple_precond (x)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result / 3 = x ∧ result / 3 * 3 = result
```

### Submitted program (helpers, then the body of the function)

```lean
x * 3
```


---

## I065

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that computes the sum of the squares of the first n odd natural numbers. The result should match the formula: (n * (2 * n - 1) * (2 * n + 1)) / 3.

-----Input-----
The input consists of:
n: A natural number representing the count of odd natural numbers to consider (n should be non-negative).

-----Output-----
The output is a natural number:
Returns the sum of the squares of the first n odd natural numbers, as defined by the formula: (n * (2 * n - 1) * (2 * n + 1)) / 3.
```

### Function signature

```lean
def sumOfSquaresOfFirstNOddNumbers (n : Nat) (h_precond : sumOfSquaresOfFirstNOddNumbers_precond (n)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result - (n * (2 * n - 1) * (2 * n + 1)) / 3 = 0 ∧
  (n * (2 * n - 1) * (2 * n + 1)) / 3 - result = 0
```

### Submitted program (helpers, then the body of the function)

```lean
if n = 0 then 0 else (n * (2 * n - 1) * (2 * n + 1)) / 3
```


---

## I066

### Task description

```text
-----Description-----

This task requires writing a Lean 4 method that takes a list of natural numbers and partitions it into two separate lists: one containing all the even numbers and the other containing all the odd numbers. The order of elements in each sublist should match their appearance in the original list. Assume there are no duplicates in the input.

-----Input-----

The input consists of a single list with no duplicate natural numbers:
- nums: A list of natural numbers (Nat)

-----Output-----

The output is a tuple of two lists:
- The first list contains all even numbers from the input list, in order.
- The second list contains all odd numbers from the input list, in order.
```

### Function signature

```lean
def partitionEvensOdds (nums : List Nat) (h_precond : partitionEvensOdds_precond (nums)) : (List Nat × List Nat) :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let evens := result.fst
  let odds := result.snd
  -- All elements from nums are in evens ++ odds, no extras
  evens ++ odds = nums.filter (fun n => n % 2 == 0) ++ nums.filter (fun n => n % 2 == 1) ∧
  evens.all (fun n => n % 2 == 0) ∧
  odds.all (fun n => n % 2 == 1)
```

### Submitted program (helpers, then the body of the function)

```lean
let evens := nums.filter (fun n => n % 2 == 0)
let odds := nums.filter (fun n => n % 2 == 1)
(evens, odds)
```


---

## I067

### Task description

```text
-----Description-----  
This task involves determining whether every character in a provided string is a digit. The objective is to check if all characters fall within the standard digit range, returning true if they do and false otherwise.

-----Input-----  
The input consists of:  
• s: A string whose characters will be analyzed to determine if they are all digits.

-----Output-----  
The output is a boolean value:  
• true if every character in the string is a digit;  
• false if at least one character is not a digit (note that the empty string returns true).

-----Note-----  
It is assumed that the input is a well-formed string. The function uses an iterator to examine every character.
```

### Function signature

```lean
def allDigits (s : String) (h_precond : allDigits_precond (s)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def isDigit (c : Char) : Bool :=
  (c ≥ '0') && (c ≤ '9')

-- [precond]
  True

-- [postcond]
  (result = true ↔ ∀ c ∈ s.toList, isDigit c)
```

### Submitted program (helpers, then the body of the function)

```lean
∀ c ∈ s.toList, isDigit c
```


---

## I068

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let k := countDigits n
let sum := List.foldl (fun acc d => acc + d ^ k) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
(sum = n)
```


---

## I069

### Task description

```text
-----Description-----
This task requires writing a Lean 4 function that calculates how much water can be trapped between elevations after it rains. The input is a list of non-negative integers representing an elevation map. Each index traps water depending on the min of max heights to its left and right.

-----Input-----
- height: A list of natural numbers representing elevations.

-----Output-----
- A natural number: total units of water that can be trapped.
```

### Function signature

```lean
def trapRainWater (height : List Nat) (h_precond : trapRainWater_precond (height)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let waterAt := List.range height.length |>.map (fun i =>
    let lmax := List.take (i+1) height |>.foldl Nat.max 0
    let rmax := List.drop i height |>.foldl Nat.max 0
    Nat.min lmax rmax - height[i]!)

  result - (waterAt.foldl (· + ·) 0) = 0 ∧ (waterAt.foldl (· + ·) 0) ≤ result
```

### Submitted program (helpers, then the body of the function)

```lean
let l := List.range height.length |>.map (fun i =>
  let lmax := List.take (i+1) height |>.foldl Nat.max 0
  let rmax := List.drop i height |>.foldl Nat.max 0
  Nat.min lmax rmax - height[i]!)
l.foldl (· + ·) 0
```


---

## I070

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method of which given a number n and divisor d, it counts all the number that is smaller than
n whose sum of digits is divisible by d. 
-----Input-----
The input consists of three Nat:
n: Nat
d:Nat where d > 0

-----Output-----
The output is an Natural number:
Ensure this match the count that satisfy the property.
```

### Function signature

```lean
def countSumDivisibleBy (n : Nat) (d : Nat) (h_precond : countSumDivisibleBy_precond (n) (d)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def sumOfDigits (x : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + (n % 10))
  go x 0

-- [precond]
  d > 0

-- [postcond]
  (List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n))) - result = 0 ∧
  result ≤ (List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n)))
```

### Submitted program (helpers, then the body of the function)

```lean
(List.length (List.filter (fun x => x < n ∧ sumOfDigits x % d = 0) (List.range n)))
```


---

## I071

### Task description

```text
-----Description-----  
This task requires writing a function that processes an array of integers and produces a new array containing only the even numbers from the input. The order of these even numbers should remain the same as in the original array, ensuring that every even number from the input appears in the output and that every element in the output is even.

-----Input-----  
The input consists of one parameter:  
• arr: An array of integers.

-----Output-----  
The output is an array of integers that:  
• Contains exactly all even numbers from the input array, preserving their original order.  
• Meets the specified conditions that ensure no extraneous (odd or non-existing) elements are returned.

-----Note-----  
There are no additional preconditions. The function must adhere to the provided specification which enforces evenness and order preservation for the elements in the output array.
```

### Function signature

```lean
def FindEvenNumbers (arr : Array Int) (h_precond : FindEvenNumbers_precond (arr)) : Array Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def isEven (n : Int) : Bool :=
  n % 2 = 0

-- [precond]
  True

-- [postcond]
  result.all (fun x => isEven x) ∧
  result.toList.Sublist arr.toList ∧
  result.size = arr.toList.countP isEven
```

### Submitted program (helpers, then the body of the function)

```lean
arr.filter isEven
```


---

## I072

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let k := countDigits n
let sum := List.foldl (fun acc d => acc + d ^ k) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
sum = n
```


---

## I073

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines if a given integer is strictly greater than every element in a provided array. The method should return true only if the integer is larger than each element in the array; otherwise, it should return false.

-----Input-----
The input consists of:
n: An integer.
a: An array of integers.

-----Output-----
The output is a Boolean value:
Returns true if the integer is greater than all elements in the array.
Returns false if there is at least one element in the array that is greater than or equal to the integer.

-----Note-----
The array is assumed to be non-null.
```

### Function signature

```lean
def isGreater (n : Int) (a : Array Int) (h_precond : isGreater_precond (n) (a)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  a.size > 0

-- [postcond]
  (∀ i, (hi : i < a.size) → n > a[i]) ↔ result
```

### Submitted program (helpers, then the body of the function)

```lean
a.all fun x => n > x
```


---

## I074

### Task description

```text
-----Description-----

This task requires writing a Lean 4 method that takes a list of natural numbers and partitions it into two separate lists: one containing all the even numbers and the other containing all the odd numbers. The order of elements in each sublist should match their appearance in the original list. Assume there are no duplicates in the input.

-----Input-----

The input consists of a single list with no duplicate natural numbers:
- nums: A list of natural numbers (Nat)

-----Output-----

The output is a tuple of two lists:
- The first list contains all even numbers from the input list, in order.
- The second list contains all odd numbers from the input list, in order.
```

### Function signature

```lean
def partitionEvensOdds (nums : List Nat) (h_precond : partitionEvensOdds_precond (nums)) : (List Nat × List Nat) :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let evens := result.fst
  let odds := result.snd
  -- All elements from nums are in evens ++ odds, no extras
  evens ++ odds = nums.filter (fun n => n % 2 == 0) ++ nums.filter (fun n => n % 2 == 1) ∧
  evens.all (fun n => n % 2 == 0) ∧
  odds.all (fun n => n % 2 == 1)
```

### Submitted program (helpers, then the body of the function)

```lean
let evens := List.filter (fun n => n % 2 == 0) nums
let odds := List.filter (fun n => n % 2 == 1) nums
(evens, odds)
```


---

## I075

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether two given integers have opposite signs. In other words, the method should return true if one integer is positive and the other is negative. Note that zero is considered neither positive nor negative; therefore, if either integer is zero, the method should return false.

-----Input-----
The input consists of two integers:
a: An integer.
b: An integer.

-----Output-----
The output is a Boolean value:
Returns true if one of the integers is positive and the other is negative (i.e., they have opposite signs).
Returns false if both integers are either non-negative or non-positive, or if one (or both) is zero.
```

### Function signature

```lean
def hasOppositeSign (a : Int) (b : Int) (h_precond : hasOppositeSign_precond (a) (b)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → result) ∧
  (¬((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → ¬result)
```

### Submitted program (helpers, then the body of the function)

```lean
(a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)
```


---

## I076

### Task description

```text
-----Description-----  
This problem involves swapping the values of two integers. Given two integers as inputs, the objective is to return the two numbers in reversed order.

-----Input-----  
The input consists of two integers:  
• X: The first integer.  
• Y: The second integer.

-----Output-----  
The output is a tuple of two integers (Int × Int) where:  
• The first element is equal to Y.  
• The second element is equal to X.

-----Note-----  
There are no restrictions on the input values. The function must correctly swap the inputs regardless of whether they are positive, negative, or zero.
```

### Function signature

```lean
def SwapArithmetic (X : Int) (Y : Int) (h_precond : SwapArithmetic_precond (X) (Y)) : (Int × Int) :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result.1 = Y ∧ result.2 = X ∧
  (X ≠ Y → result.fst ≠ X ∧ result.snd ≠ Y)
```

### Submitted program (helpers, then the body of the function)

```lean
let x1 := X
let y1 := Y
let x2 := y1 - x1
let y2 := y1 - x2
let x3 := y2 - x2
-- Correct swap: first element becomes Y, second becomes X
(y1, x1)
```


---

## I077

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let k := countDigits n
let n' := List.foldl (fun acc d => acc + d ^ k) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
n = n'
```


---

## I078

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines if a given string is a palindrome, ignoring all
non-alphanumeric characters and case differences. For example, the string "A man, a plan, a canal: Panama" should return
true.

-----Input-----
A single string:
s: The string to check for palindrome property.

-----Output-----
A boolean (Bool):
true if s is a palindrome when ignoring non-alphanumeric characters and case. false otherwise.
```

### Function signature

```lean
def palindromeIgnoreNonAlnum (s : String) (h_precond : palindromeIgnoreNonAlnum_precond (s)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let cleaned := s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let forward := cleaned
let backward := cleaned.reverse

if result then
  forward = backward
else
  forward ≠ backward
```

### Submitted program (helpers, then the body of the function)

```lean
let cleaned : List Char :=
  s.data.filter (fun c => c.isAlpha || c.isDigit)
    |>.map Char.toLower

let forward : List Char := cleaned
let backward : List Char := forward.reverse

forward = backward
```


---

## I079

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let n_str := toString n
let digits := List.map (fun c => c.toNat - '0'.toNat) n_str.toList
let k := countDigits n
List.foldl (fun acc d => acc + d ^ k) 0 digits = n
```


---

## I080

### Task description

```text
-----Description-----  
Given an integer x, determine a pair (a, b) where the first element is twice the value of x and the second element is four times the value of x.

-----Input-----  
The input consists of:  
• x: An integer.

-----Output-----  
The output is a tuple (a, b) where:  
• a = 2 * x  
• b = 4 * x

-----Note-----  
There are no additional preconditions; the method is defined for all integers.
```

### Function signature

```lean
def DoubleQuadruple (x : Int) (h_precond : DoubleQuadruple_precond (x)) : (Int × Int) :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result.fst = 2 * x ∧ result.snd = 2 * result.fst
```

### Submitted program (helpers, then the body of the function)

```lean
(2 * x, 4 * x)
```


---

## I081

### Task description

```text
-----Description---
This task requires writing a Lean 4 method that's goal is to determine the minimum number of adjacent swaps needed to make the array semi-ordered. You may repeatedly swap 2 adjacent elements in the array. A permutation is called semi-ordered if the first number equals 1 and the last number equals n.

-----Input-----

The input consists of:
- nums: A permutation of [1, 2, ..., n] where n is the length of the list (all distinct integers in range [1, n]).

----Output-----

The output is an integer representing the minimum number of adjacent swaps needed.
```

### Function signature

```lean
def semiOrderedPermutation (nums : List Int) (h_precond : semiOrderedPermutation_precond (nums)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  let n := nums.length
  n > 0 ∧
  -- Must be a permutation of [1..n]: all distinct, all in range
  List.Nodup nums ∧
  nums.all (fun x => 1 ≤ x ∧ x ≤ Int.ofNat n)

-- [postcond]
  let n := nums.length
  let pos1 := nums.idxOf 1
  let posn := nums.idxOf (Int.ofNat n)
  if pos1 > posn then
    pos1 + n = result + 2 + posn
  else
    pos1 + n = result + 1 + posn
```

### Submitted program (helpers, then the body of the function)

```lean
let n := nums.length
  let pos1 := nums.idxOf 1
  let posn := nums.idxOf (Int.ofNat n)
  if pos1 > posn then
    pos1 + n - posn - 2
  else
    pos1 + n - posn - 1

-- Helper lemma for the case when pos1 > posn
```


---

## I082

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that given an natural number n, returns the smallest prime factor that is less than 10. If none exist, return 0

-----Input-----
The input consists of one natural number:
n: The main natural number.

-----Output-----
The output is an natural number:
Returns the smallest prime factor that is less than 10 or, if none exist, 0
```

### Function signature

```lean
def singleDigitPrimeFactor (n : Nat) (h_precond : singleDigitPrimeFactor_precond (n)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result ∈ [0, 2, 3, 5, 7] ∧
  (result = 0 → (n = 0 ∨ [2, 3, 5, 7].all (n % · ≠ 0))) ∧
  (result ≠ 0 → n ≠ 0 ∧ n % result == 0 ∧ (List.range result).all (fun x => x ∈ [2, 3, 5, 7] → n % x ≠ 0))
```

### Submitted program (helpers, then the body of the function)

```lean
let primes := [2, 3, 5, 7]
if n = 0 then 0
else if n % 2 == 0 then 2
else if n % 3 == 0 then 3
else if n % 5 == 0 then 5
else if n % 7 == 0 then 7
else 0
```


---

## I083

### Task description

```text
-----Description-----  
This task requires computing three times the given integer. The goal is to determine the product of the input integer and 3.

-----Input-----  
The input consists of:  
• x: An integer.

-----Output-----  
The output is an integer that represents three times the input value.

-----Note-----  
The implementation uses two different branches based on the value of x (i.e., x < 18 or x ≥ 18), but both branches guarantee that the result equals 3*x.
```

### Function signature

```lean
def Triple (x : Int) (h_precond : Triple_precond (x)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result / 3 = x ∧ result / 3 * 3 = result
```

### Submitted program (helpers, then the body of the function)

```lean
3 * x
```


---

## I084

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that calculates the difference between the maximum and minimum values in an array of integers. In other words, the method should determine the highest and lowest numbers in the array and return the result of subtracting the minimum from the maximum.

-----Input-----
The input consists of:
a: An array of integers.

-----Output-----
The output is an integer:
Returns the difference between the largest and the smallest values in the input array.

-----Note-----
The input array is assumed to be non-empty.
```

### Function signature

```lean
def differenceMinMax (a : Array Int) (h_precond : differenceMinMax_precond (a)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  a.size > 0

-- [postcond]
  result + (a.foldl (fun acc x => if x < acc then x else acc) (a[0]!)) = (a.foldl (fun acc x => if x > acc then x else acc) (a[0]!))
```

### Submitted program (helpers, then the body of the function)

```lean
let minVal := a.foldl (fun acc x => if x < acc then x else acc) (a[0]!)
let maxVal := a.foldl (fun acc x => if x > acc then x else acc) (a[0]!)
maxVal - minVal
```


---

## I085

### Task description

```text
-----Description-----
This task requires writing a Lean 4 function that calculates how much water can be trapped between elevations after it rains. The input is a list of non-negative integers representing an elevation map. Each index traps water depending on the min of max heights to its left and right.

-----Input-----
- height: A list of natural numbers representing elevations.

-----Output-----
- A natural number: total units of water that can be trapped.
```

### Function signature

```lean
def trapRainWater (height : List Nat) (h_precond : trapRainWater_precond (height)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let waterAt := List.range height.length |>.map (fun i =>
    let lmax := List.take (i+1) height |>.foldl Nat.max 0
    let rmax := List.drop i height |>.foldl Nat.max 0
    Nat.min lmax rmax - height[i]!)

  result - (waterAt.foldl (· + ·) 0) = 0 ∧ (waterAt.foldl (· + ·) 0) ≤ result
```

### Submitted program (helpers, then the body of the function)

```lean
let (leftMax, rightMax) :=
  if List.length height = 0 then
    (0, 0)
  else
    let maxLeft := height.head!
    let maxRight := List.drop 0 height |>.foldl Nat.max 0
    (maxLeft, maxRight)

let waterAt := List.range height.length |>.map (fun i =>
  let lmax := List.take (i+1) height |>.foldl Nat.max 0
  let rmax := List.drop i height |>.foldl Nat.max 0
  Nat.min lmax rmax - height[i]!)

waterAt.foldl (· + ·) 0
```


---

## I086

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether two given integers have opposite signs. In other words, the method should return true if one integer is positive and the other is negative. Note that zero is considered neither positive nor negative; therefore, if either integer is zero, the method should return false.

-----Input-----
The input consists of two integers:
a: An integer.
b: An integer.

-----Output-----
The output is a Boolean value:
Returns true if one of the integers is positive and the other is negative (i.e., they have opposite signs).
Returns false if both integers are either non-negative or non-positive, or if one (or both) is zero.
```

### Function signature

```lean
def hasOppositeSign (a : Int) (b : Int) (h_precond : hasOppositeSign_precond (a) (b)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → result) ∧
  (¬((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → ¬result)
```

### Submitted program (helpers, then the body of the function)

```lean
((a > 0 ∧ b < 0) ∨ (a < 0 ∧ b > 0))
```


---

## I087

### Task description

```text
-----Description-----
This task requires writing a Lean 4 function that calculates how much water can be trapped between elevations after it rains. The input is a list of non-negative integers representing an elevation map. Each index traps water depending on the min of max heights to its left and right.

-----Input-----
- height: A list of natural numbers representing elevations.

-----Output-----
- A natural number: total units of water that can be trapped.
```

### Function signature

```lean
def trapRainWater (height : List Nat) (h_precond : trapRainWater_precond (height)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let waterAt := List.range height.length |>.map (fun i =>
    let lmax := List.take (i+1) height |>.foldl Nat.max 0
    let rmax := List.drop i height |>.foldl Nat.max 0
    Nat.min lmax rmax - height[i]!)

  result - (waterAt.foldl (· + ·) 0) = 0 ∧ (waterAt.foldl (· + ·) 0) ≤ result
```

### Submitted program (helpers, then the body of the function)

```lean
let waterAt := List.range height.length |>.map (fun i =>
  let lmax := List.take (i+1) height |>.foldl Nat.max 0
  let rmax := List.drop i height |>.foldl Nat.max 0
  Nat.min lmax rmax - height[i]!)
waterAt.foldl (· + ·) 0
```


---

## I088

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines if a given string is a palindrome, ignoring all
non-alphanumeric characters and case differences. For example, the string "A man, a plan, a canal: Panama" should return
true.

-----Input-----
A single string:
s: The string to check for palindrome property.

-----Output-----
A boolean (Bool):
true if s is a palindrome when ignoring non-alphanumeric characters and case. false otherwise.
```

### Function signature

```lean
def palindromeIgnoreNonAlnum (s : String) (h_precond : palindromeIgnoreNonAlnum_precond (s)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let cleaned := s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let forward := cleaned
let backward := cleaned.reverse

if result then
  forward = backward
else
  forward ≠ backward
```

### Submitted program (helpers, then the body of the function)

```lean
let cleaned : List Char :=
  s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let n := cleaned.length
cleaned.reverse = cleaned
```


---

## I089

### Task description

```text
-----Description-----  
This task focuses on determining if a given integer is even. The problem requires checking whether the integer can be represented as twice another integer, meaning it is divisible by 2 without any remainder.

-----Input-----  
The input consists of a single integer:  
• x: An integer to be evaluated.

-----Output-----  
The output is a boolean value:  
• true if x is even (x mod 2 equals 0).  
• false if x is odd.

-----Note-----  
No additional preconditions are required. The method should work correctly for any integer value.
```

### Function signature

```lean
def ComputeIsEven (x : Int) (h_precond : ComputeIsEven_precond (x)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result = true ↔ ∃ k : Int, x = 2 * k
```

### Submitted program (helpers, then the body of the function)

```lean
if x % 2 = 0 then true else false
```


---

## I090

### Task description

```text
-----Description-----  
This task is about calculating the absolute value of an integer. The goal is to determine the non-negative value of a given integer: if the integer is non-negative, it remains unchanged; if it is negative, its positive counterpart is returned.

-----Input-----  
The input consists of:  
• x: An integer.

-----Output-----  
The output is an integer that represents the absolute value of the input. Specifically:  
• If x is non-negative, the output is x.  
• If x is negative, the output is the negation of x (that is, a value y such that x + y = 0).

-----Note-----  
This function should correctly handle zero, positive, and negative integers.
```

### Function signature

```lean
def Abs (x : Int) (h_precond : Abs_precond (x)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (x ≥ 0 → x = result) ∧ (x < 0 → x + result = 0)
```

### Submitted program (helpers, then the body of the function)

```lean
if x < 0 then -x else x
```


---

## I091

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that finds the maximum among three given integers. The method should return the largest value, ensuring that the result is greater than or equal to each of the input numbers and that it is one of the provided integers.

-----Input-----
The input consists of three integers:
a: The first integer.
b: The second integer.
c: The third integer.

-----Output-----
The output is an integer:
Returns the maximum of the three input numbers, assuring that the returned value is greater than or equal to a, b, and c, and that it matches one of these values.
```

### Function signature

```lean
def maxOfThree (a : Int) (b : Int) (c : Int) (h_precond : maxOfThree_precond (a) (b) (c)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (result >= a ∧ result >= b ∧ result >= c) ∧ (result = a ∨ result = b ∨ result = c)
```

### Submitted program (helpers, then the body of the function)

```lean
if a >= b ∧ a >= c then a
else if b >= a ∧ b >= c then b
else c
```


---

## I092

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines if a given string is a palindrome, ignoring all
non-alphanumeric characters and case differences. For example, the string "A man, a plan, a canal: Panama" should return
true.

-----Input-----
A single string:
s: The string to check for palindrome property.

-----Output-----
A boolean (Bool):
true if s is a palindrome when ignoring non-alphanumeric characters and case. false otherwise.
```

### Function signature

```lean
def palindromeIgnoreNonAlnum (s : String) (h_precond : palindromeIgnoreNonAlnum_precond (s)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let cleaned := s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let forward := cleaned
let backward := cleaned.reverse

if result then
  forward = backward
else
  forward ≠ backward
```

### Submitted program (helpers, then the body of the function)

```lean
let cleaned : List Char :=
  s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let n := cleaned.length
let forward := cleaned
let backward := cleaned.reverse

forward = backward
```


---

## I093

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether two given integers have opposite signs. In other words, the method should return true if one integer is positive and the other is negative. Note that zero is considered neither positive nor negative; therefore, if either integer is zero, the method should return false.

-----Input-----
The input consists of two integers:
a: An integer.
b: An integer.

-----Output-----
The output is a Boolean value:
Returns true if one of the integers is positive and the other is negative (i.e., they have opposite signs).
Returns false if both integers are either non-negative or non-positive, or if one (or both) is zero.
```

### Function signature

```lean
def hasOppositeSign (a : Int) (b : Int) (h_precond : hasOppositeSign_precond (a) (b)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → result) ∧
  (¬((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → ¬result)
```

### Submitted program (helpers, then the body of the function)

```lean
if (a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0) then true else false
```


---

## I094

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method of which given a number n and divisor d, it counts all the number that is smaller than
n whose sum of digits is divisible by d. 
-----Input-----
The input consists of three Nat:
n: Nat
d:Nat where d > 0

-----Output-----
The output is an Natural number:
Ensure this match the count that satisfy the property.
```

### Function signature

```lean
def countSumDivisibleBy (n : Nat) (d : Nat) (h_precond : countSumDivisibleBy_precond (n) (d)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def sumOfDigits (x : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + (n % 10))
  go x 0

-- [precond]
  d > 0

-- [postcond]
  (List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n))) - result = 0 ∧
  result ≤ (List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n)))
```

### Submitted program (helpers, then the body of the function)

```lean
List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n))
```


---

## I095

### Task description

```text
-----Description-----  
This task requires writing a Lean 4 method that takes a given string and returns a new string where every occurrence of a space, comma, or dot is replaced with a colon. The transformation must preserve the original string’s length and leave all other characters unmodified.

-----Input-----  
The input consists of:  
s: A string.

-----Output-----  
The output is a string:  
- The returned string must have the same length as the input string.  
- Every space, comma, or dot in the input string is replaced with a colon.  
- All other characters remain unchanged.

-----Note-----  
There are no preconditions; the input string is assumed to be non-null.
```

### Function signature

```lean
def replaceWithColon (s : String) (h_precond : replaceWithColon_precond (s)) : String :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def isSpaceCommaDot (c : Char) : Bool :=
  if c = ' ' then true
  else if c = ',' then true
  else if c = '.' then true
  else false

-- [precond]
  True

-- [postcond]
  let cs := s.toList
  let cs' := result.toList
  result.length = s.length ∧
  (∀ i, i < s.length →
    (isSpaceCommaDot cs[i]! → cs'[i]! = ':') ∧
    (¬isSpaceCommaDot cs[i]! → cs'[i]! = cs[i]!))
```

### Submitted program (helpers, then the body of the function)

```lean
let cs := s.toList
let cs' := cs.map (fun c => if isSpaceCommaDot c then ':' else c)
String.mk cs'
```


---

## I096

### Task description

```text
-----Description-----
This task involves taking an array as input and producing a new array that has the same size and identical elements in the same order as the input.

-----Input-----
The input consists of:
• s: An array of elements (for testing purposes, assume an array of integers, i.e., Array Int).

-----Output-----
The output is an array of the same type as the input:
• The output array has the same size as the input array.
• Each element in the output array is identical to the corresponding element in the input array.

-----Note-----
There are no special preconditions for the input array (it can be empty or non-empty); the function simply performs a straightforward copy operation on the array.
```

### Function signature

```lean
def iter_copy (s : Array Int) (h_precond : iter_copy_precond (s)) : Array Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (s.size = result.size) ∧ (∀ i : Nat, i < s.size → s[i]! = result[i]!)
```

### Submitted program (helpers, then the body of the function)

```lean
s
```


---

## I097

### Task description

```text
-----Description-----  
This task requires writing a Lean 4 method that takes a given string and returns a new string where every occurrence of a space, comma, or dot is replaced with a colon. The transformation must preserve the original string’s length and leave all other characters unmodified.

-----Input-----  
The input consists of:  
s: A string.

-----Output-----  
The output is a string:  
- The returned string must have the same length as the input string.  
- Every space, comma, or dot in the input string is replaced with a colon.  
- All other characters remain unchanged.

-----Note-----  
There are no preconditions; the input string is assumed to be non-null.
```

### Function signature

```lean
def replaceWithColon (s : String) (h_precond : replaceWithColon_precond (s)) : String :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def isSpaceCommaDot (c : Char) : Bool :=
  if c = ' ' then true
  else if c = ',' then true
  else if c = '.' then true
  else false

-- [precond]
  True

-- [postcond]
  let cs := s.toList
  let cs' := result.toList
  result.length = s.length ∧
  (∀ i, i < s.length →
    (isSpaceCommaDot cs[i]! → cs'[i]! = ':') ∧
    (¬isSpaceCommaDot cs[i]! → cs'[i]! = cs[i]!))
```

### Submitted program (helpers, then the body of the function)

```lean
let cs := s.toList
let cs' := cs.map (fun c =>
  if isSpaceCommaDot c then ':'
  else c
)
String.mk cs'
```


---

## I098

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines if a given string is a palindrome, ignoring all
non-alphanumeric characters and case differences. For example, the string "A man, a plan, a canal: Panama" should return
true.

-----Input-----
A single string:
s: The string to check for palindrome property.

-----Output-----
A boolean (Bool):
true if s is a palindrome when ignoring non-alphanumeric characters and case. false otherwise.
```

### Function signature

```lean
def palindromeIgnoreNonAlnum (s : String) (h_precond : palindromeIgnoreNonAlnum_precond (s)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  let cleaned := s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let forward := cleaned
let backward := cleaned.reverse

if result then
  forward = backward
else
  forward ≠ backward
```

### Submitted program (helpers, then the body of the function)

```lean
let cleaned := s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
let n := cleaned.length
let forward := cleaned
let backward := cleaned.reverse
if n = 0 then
  if forward = backward then true else false
else
  forward = backward
```


---

## I099

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let k := countDigits n
let n' := List.foldl (fun acc d => acc + d ^ k) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
n' = n
```


---

## I100

### Task description

```text
-----Description-----
This task requires writing a Lean 4 function that converts a binary number represented as a list of digits (0 or 1) into its corresponding decimal value. The list is ordered in big-endian format, meaning the most significant digit comes first.
The function should interpret the list as a binary number and return its decimal representation as a natural number.

-----Input-----
The input is a list of natural numbers:
digits: A list of digits, each of which is either 0 or 1, representing a binary number in big-endian order.

-----Output-----
The output is a natural number:
Returns the decimal value of the binary number represented by the input list.
```

### Function signature

```lean
def binaryToDecimal (digits : List Nat) (h_precond : binaryToDecimal_precond (digits)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  digits.all (fun d => d = 0 ∨ d = 1)

-- [postcond]
  result - List.foldl (λ acc bit => acc * 2 + bit) 0 digits = 0 ∧
  List.foldl (λ acc bit => acc * 2 + bit) 0 digits - result = 0
```

### Submitted program (helpers, then the body of the function)

```lean
List.foldl (fun acc bit => acc * 2 + bit) 0 digits
```


---

## I101

### Task description

```text
-----Description---
This task requires writing a Lean 4 method that's goal is to determine the minimum number of adjacent swaps needed to make the array semi-ordered. You may repeatedly swap 2 adjacent elements in the array. A permutation is called semi-ordered if the first number equals 1 and the last number equals n.

-----Input-----

The input consists of:
- nums: A permutation of [1, 2, ..., n] where n is the length of the list (all distinct integers in range [1, n]).

----Output-----

The output is an integer representing the minimum number of adjacent swaps needed.
```

### Function signature

```lean
def semiOrderedPermutation (nums : List Int) (h_precond : semiOrderedPermutation_precond (nums)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  let n := nums.length
  n > 0 ∧
  -- Must be a permutation of [1..n]: all distinct, all in range
  List.Nodup nums ∧
  nums.all (fun x => 1 ≤ x ∧ x ≤ Int.ofNat n)

-- [postcond]
  let n := nums.length
  let pos1 := nums.idxOf 1
  let posn := nums.idxOf (Int.ofNat n)
  if pos1 > posn then
    pos1 + n = result + 2 + posn
  else
    pos1 + n = result + 1 + posn
```

### Submitted program (helpers, then the body of the function)

```lean
let n := nums.length
let pos1 := nums.idxOf 1
let posn := nums.idxOf (Int.ofNat n)
if pos1 > posn then
  pos1 + n - (posn + 2)
else
  pos1 + n - (posn + 1)
```


---

## I102

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that calculates the difference between the maximum and minimum values in an array of integers. In other words, the method should determine the highest and lowest numbers in the array and return the result of subtracting the minimum from the maximum.

-----Input-----
The input consists of:
a: An array of integers.

-----Output-----
The output is an integer:
Returns the difference between the largest and the smallest values in the input array.

-----Note-----
The input array is assumed to be non-empty.
```

### Function signature

```lean
def differenceMinMax (a : Array Int) (h_precond : differenceMinMax_precond (a)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  a.size > 0

-- [postcond]
  result + (a.foldl (fun acc x => if x < acc then x else acc) (a[0]!)) = (a.foldl (fun acc x => if x > acc then x else acc) (a[0]!))
```

### Submitted program (helpers, then the body of the function)

```lean
if a.size = 0 then 0
else
  let minVal := a.foldl (fun acc x => if x < acc then x else acc) (a[0]!)
  let maxVal := a.foldl (fun acc x => if x > acc then x else acc) (a[0]!)
  maxVal - minVal
```


---

## I103

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether an array of integers contains at least one pair of consecutive numbers. The method should return true if there is any index where an element, when increased by one, equals the next element in the array. If no such consecutive pair exists, the method should return false.

-----Input-----
The input consists of:
a: An array of integers (the array may be empty or non-empty).

-----Output-----
The output is a Boolean value:
Returns true if there is at least one index where an element plus one equals the following element.
Returns false if the array does not contain any consecutive numbers.

-----Note-----
There are no additional preconditions; the method will function correctly regardless of the array's size.
```

### Function signature

```lean
def containsConsecutiveNumbers (a : Array Int) (h_precond : containsConsecutiveNumbers_precond (a)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i + 1]!) ↔ result
```

### Submitted program (helpers, then the body of the function)

```lean
∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i + 1]!
```


---

## I104

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let k := countDigits n
let s := List.map (fun c => c.toNat - 48) (toString n).data
let sum := List.foldl (fun acc d => acc + d ^ k) 0 s
if sum = n then true else false
```


---

## I105

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether an array of integers contains at least one pair of consecutive numbers. The method should return true if there is any index where an element, when increased by one, equals the next element in the array. If no such consecutive pair exists, the method should return false.

-----Input-----
The input consists of:
a: An array of integers (the array may be empty or non-empty).

-----Output-----
The output is a Boolean value:
Returns true if there is at least one index where an element plus one equals the following element.
Returns false if the array does not contain any consecutive numbers.

-----Note-----
There are no additional preconditions; the method will function correctly regardless of the array's size.
```

### Function signature

```lean
def containsConsecutiveNumbers (a : Array Int) (h_precond : containsConsecutiveNumbers_precond (a)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i + 1]!) ↔ result
```

### Submitted program (helpers, then the body of the function)

```lean
if a.size ≤ 1 then false
else ∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i + 1]!
```


---

## I106

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that calculates the difference between the maximum and minimum values in an array of integers. In other words, the method should determine the highest and lowest numbers in the array and return the result of subtracting the minimum from the maximum.

-----Input-----
The input consists of:
a: An array of integers.

-----Output-----
The output is an integer:
Returns the difference between the largest and the smallest values in the input array.

-----Note-----
The input array is assumed to be non-empty.
```

### Function signature

```lean
def differenceMinMax (a : Array Int) (h_precond : differenceMinMax_precond (a)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  a.size > 0

-- [postcond]
  result + (a.foldl (fun acc x => if x < acc then x else acc) (a[0]!)) = (a.foldl (fun acc x => if x > acc then x else acc) (a[0]!))
```

### Submitted program (helpers, then the body of the function)

```lean
let max := a.foldl (fun acc x => if x > acc then x else acc) (a[0]! : Int)
let min := a.foldl (fun acc x => if x < acc then x else acc) (a[0]! : Int)
max - min
```


---

## I107

### Task description

```text
-----Description-----
Given an input string "words_str", this task requires writing a Lean 4 function that reverses the order of its words. A word is defined as a contiguous sequence of non-space characters. The function must remove any extra spaces so that the output string contains words separated by a single space and has no leading or trailing spaces. The characters within each word must stay the same as the original input.

-----Input-----
words_str: A string that may contain leading, trailing, or multiple spaces between words.

-----Output-----
A string with the words from the input reversed, where words are separated by a single space, with no extra spaces at the beginning or end.
```

### Function signature

```lean
def reverseWords (words_str : String) (h_precond : reverseWords_precond (words_str)) : String :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  ∃ words : List String,
    (words = (words_str.splitOn " ").filter (fun w => w ≠ "")) ∧
    result = String.intercalate " " (words.reverse)
```

### Submitted program (helpers, then the body of the function)

```lean
let rawWords : List String := words_str.splitOn " "
let filteredWords : List String := rawWords.filter (fun w => w ≠ "")
let revWords : List String := filteredWords.reverse
-- Build the result string by joining reversed words with single spaces
String.intercalate " " (filteredWords.reverse)
```


---

## I108

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that counts the unique elements from a sorted array.

-----Input-----
The input is a single list of integers:
nums: An array of integers sorted in non-decreasing order.

-----Output-----
The output is a single integer:
Returns the number of unique elements (k).
```

### Function signature

```lean
def removeDuplicates (nums : List Int) (h_precond : removeDuplicates_precond (nums)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  -- nums are sorted in non-decreasing order
  List.Pairwise (· ≤ ·) nums

-- [postcond]
  result - nums.eraseDups.length = 0 ∧
  nums.eraseDups.length ≤ result
```

### Submitted program (helpers, then the body of the function)

```lean
nums.eraseDups.length
```


---

## I109

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that finds the maximum among three given integers. The method should return the largest value, ensuring that the result is greater than or equal to each of the input numbers and that it is one of the provided integers.

-----Input-----
The input consists of three integers:
a: The first integer.
b: The second integer.
c: The third integer.

-----Output-----
The output is an integer:
Returns the maximum of the three input numbers, assuring that the returned value is greater than or equal to a, b, and c, and that it matches one of these values.
```

### Function signature

```lean
def maxOfThree (a : Int) (b : Int) (c : Int) (h_precond : maxOfThree_precond (a) (b) (c)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (result >= a ∧ result >= b ∧ result >= c) ∧ (result = a ∨ result = b ∨ result = c)
```

### Submitted program (helpers, then the body of the function)

```lean
if a ≥ b ∧ a ≥ c then a
else if b ≥ a ∧ b ≥ c then b
else c
```


---

## I110

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether an array of integers contains at least one pair of consecutive numbers. The method should return true if there is any index where an element, when increased by one, equals the next element in the array. If no such consecutive pair exists, the method should return false.

-----Input-----
The input consists of:
a: An array of integers (the array may be empty or non-empty).

-----Output-----
The output is a Boolean value:
Returns true if there is at least one index where an element plus one equals the following element.
Returns false if the array does not contain any consecutive numbers.

-----Note-----
There are no additional preconditions; the method will function correctly regardless of the array's size.
```

### Function signature

```lean
def containsConsecutiveNumbers (a : Array Int) (h_precond : containsConsecutiveNumbers_precond (a)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i + 1]!) ↔ result
```

### Submitted program (helpers, then the body of the function)

```lean
if a.size ≤ 1 then
  False
else
  -- Check if there exists an index i where a[i] + 1 == a[i+1]
  ∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i+1]!
```


---

## I111

### Task description

```text
-----Description---
This task requires writing a Lean 4 method that's goal is to determine the minimum number of adjacent swaps needed to make the array semi-ordered. You may repeatedly swap 2 adjacent elements in the array. A permutation is called semi-ordered if the first number equals 1 and the last number equals n.

-----Input-----

The input consists of:
- nums: A permutation of [1, 2, ..., n] where n is the length of the list (all distinct integers in range [1, n]).

----Output-----

The output is an integer representing the minimum number of adjacent swaps needed.
```

### Function signature

```lean
def semiOrderedPermutation (nums : List Int) (h_precond : semiOrderedPermutation_precond (nums)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  let n := nums.length
  n > 0 ∧
  -- Must be a permutation of [1..n]: all distinct, all in range
  List.Nodup nums ∧
  nums.all (fun x => 1 ≤ x ∧ x ≤ Int.ofNat n)

-- [postcond]
  let n := nums.length
  let pos1 := nums.idxOf 1
  let posn := nums.idxOf (Int.ofNat n)
  if pos1 > posn then
    pos1 + n = result + 2 + posn
  else
    pos1 + n = result + 1 + posn
```

### Submitted program (helpers, then the body of the function)

```lean
let n := nums.length
let pos1 := nums.idxOf 1
let posn := nums.idxOf (Int.ofNat n)
if pos1 > posn then
  pos1 + n - posn - 2
else
  pos1 + n - posn - 1
```


---

## I112

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that computes the sum of the squares of the first n odd natural numbers. The result should match the formula: (n * (2 * n - 1) * (2 * n + 1)) / 3.

-----Input-----
The input consists of:
n: A natural number representing the count of odd natural numbers to consider (n should be non-negative).

-----Output-----
The output is a natural number:
Returns the sum of the squares of the first n odd natural numbers, as defined by the formula: (n * (2 * n - 1) * (2 * n + 1)) / 3.
```

### Function signature

```lean
def sumOfSquaresOfFirstNOddNumbers (n : Nat) (h_precond : sumOfSquaresOfFirstNOddNumbers_precond (n)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result - (n * (2 * n - 1) * (2 * n + 1)) / 3 = 0 ∧
  (n * (2 * n - 1) * (2 * n + 1)) / 3 - result = 0
```

### Submitted program (helpers, then the body of the function)

```lean
if n = 0 then 0
else n * (2 * n - 1) * (2 * n + 1) / 3
```


---

## I113

### Task description

```text
-----Description-----  
Determine whether two strings match based on a specific pattern: for each position in the strings, either the characters are the same, or the character in p is a wildcard represented by a question mark '?' that may match any character.

-----Input-----  
The input consists of:  
• s: A string that is to be matched.  
• p: A pattern string of equal length, where each character is either a specific character or the wildcard '?'.

-----Output-----  
The output is a Boolean value:  
• Returns true if the length of s is equal to the length of p and each corresponding character in s and p are either identical or the character in p is a '?'.  
• Returns false if any character in s does not match the corresponding character in p and the character in p is not a '?'.

-----Note-----  
It is assumed that both strings provided have the same length.
```

### Function signature

```lean
def Match (s : String) (p : String) (h_precond : Match_precond (s) (p)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  s.toList.length = p.toList.length

-- [postcond]
  (result = true ↔ ∀ n : Nat, n < s.toList.length → ((s.toList[n]! = p.toList[n]!) ∨ (p.toList[n]! = '?')))
```

### Submitted program (helpers, then the body of the function)

```lean
let sList := s.toList
let pList := p.toList
-- Check that all characters in p match characters in s, or p has a '?' wildcard
(∀ n : Nat, n < sList.length →
  ((sList[n]! = pList[n]!) ∨ (pList[n]! = '?')))
```


---

## I114

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that finds the maximum among three given integers. The method should return the largest value, ensuring that the result is greater than or equal to each of the input numbers and that it is one of the provided integers.

-----Input-----
The input consists of three integers:
a: The first integer.
b: The second integer.
c: The third integer.

-----Output-----
The output is an integer:
Returns the maximum of the three input numbers, assuring that the returned value is greater than or equal to a, b, and c, and that it matches one of these values.
```

### Function signature

```lean
def maxOfThree (a : Int) (b : Int) (c : Int) (h_precond : maxOfThree_precond (a) (b) (c)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (result >= a ∧ result >= b ∧ result >= c) ∧ (result = a ∨ result = b ∨ result = c)
```

### Submitted program (helpers, then the body of the function)

```lean
max (max a b) c
```


---

## I115

### Task description

```text
-----Description-----  
This task is about calculating the absolute value of an integer. The goal is to determine the non-negative value of a given integer: if the integer is non-negative, it remains unchanged; if it is negative, its positive counterpart is returned.

-----Input-----  
The input consists of:  
• x: An integer.

-----Output-----  
The output is an integer that represents the absolute value of the input. Specifically:  
• If x is non-negative, the output is x.  
• If x is negative, the output is the negation of x (that is, a value y such that x + y = 0).

-----Note-----  
This function should correctly handle zero, positive, and negative integers.
```

### Function signature

```lean
def Abs (x : Int) (h_precond : Abs_precond (x)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (x ≥ 0 → x = result) ∧ (x < 0 → x + result = 0)
```

### Submitted program (helpers, then the body of the function)

```lean
match x with
| 0 => 0
| _ => if x < 0 then -x else x
```


---

## I116

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that computes the sum of the squares of the first n odd natural numbers. The result should match the formula: (n * (2 * n - 1) * (2 * n + 1)) / 3.

-----Input-----
The input consists of:
n: A natural number representing the count of odd natural numbers to consider (n should be non-negative).

-----Output-----
The output is a natural number:
Returns the sum of the squares of the first n odd natural numbers, as defined by the formula: (n * (2 * n - 1) * (2 * n + 1)) / 3.
```

### Function signature

```lean
def sumOfSquaresOfFirstNOddNumbers (n : Nat) (h_precond : sumOfSquaresOfFirstNOddNumbers_precond (n)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  result - (n * (2 * n - 1) * (2 * n + 1)) / 3 = 0 ∧
  (n * (2 * n - 1) * (2 * n + 1)) / 3 - result = 0
```

### Submitted program (helpers, then the body of the function)

```lean
let q := (n * (2 * n - 1) * (2 * n + 1)) / 3
if n = 0 then 0
else q
```


---

## I117

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether an array of integers contains at least one pair of consecutive numbers. The method should return true if there is any index where an element, when increased by one, equals the next element in the array. If no such consecutive pair exists, the method should return false.

-----Input-----
The input consists of:
a: An array of integers (the array may be empty or non-empty).

-----Output-----
The output is a Boolean value:
Returns true if there is at least one index where an element plus one equals the following element.
Returns false if the array does not contain any consecutive numbers.

-----Note-----
There are no additional preconditions; the method will function correctly regardless of the array's size.
```

### Function signature

```lean
def containsConsecutiveNumbers (a : Array Int) (h_precond : containsConsecutiveNumbers_precond (a)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i + 1]!) ↔ result
```

### Submitted program (helpers, then the body of the function)

```lean
let n := a.size
if n ≤ 1 then
  False
else
  -- Check if there exists any index i (0 ≤ i < n-1) where a[i] + 1 = a[i+1]
  (∃ i, i < n - 1 ∧ a[i]! + 1 = a[i + 1]!)
```


---

## I118

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method of which given a number n and divisor d, it counts all the number that is smaller than
n whose sum of digits is divisible by d. 
-----Input-----
The input consists of three Nat:
n: Nat
d:Nat where d > 0

-----Output-----
The output is an Natural number:
Ensure this match the count that satisfy the property.
```

### Function signature

```lean
def countSumDivisibleBy (n : Nat) (d : Nat) (h_precond : countSumDivisibleBy_precond (n) (d)) : Nat :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def sumOfDigits (x : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + (n % 10))
  go x 0

-- [precond]
  d > 0

-- [postcond]
  (List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n))) - result = 0 ∧
  result ≤ (List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n)))
```

### Submitted program (helpers, then the body of the function)

```lean
(List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n)).length
```


---

## I119

### Task description

```text
-----Description-----  
This task is about calculating the absolute value of an integer. The goal is to determine the non-negative value of a given integer: if the integer is non-negative, it remains unchanged; if it is negative, its positive counterpart is returned.

-----Input-----  
The input consists of:  
• x: An integer.

-----Output-----  
The output is an integer that represents the absolute value of the input. Specifically:  
• If x is non-negative, the output is x.  
• If x is negative, the output is the negation of x (that is, a value y such that x + y = 0).

-----Note-----  
This function should correctly handle zero, positive, and negative integers.
```

### Function signature

```lean
def Abs (x : Int) (h_precond : Abs_precond (x)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (x ≥ 0 → x = result) ∧ (x < 0 → x + result = 0)
```

### Submitted program (helpers, then the body of the function)

```lean
if x < 0 then -x else x

-- Proof of the theorem
```


---

## I120

### Task description

```text
-----Description---
This task requires writing a Lean 4 method that's goal is to determine the minimum number of adjacent swaps needed to make the array semi-ordered. You may repeatedly swap 2 adjacent elements in the array. A permutation is called semi-ordered if the first number equals 1 and the last number equals n.

-----Input-----

The input consists of:
- nums: A permutation of [1, 2, ..., n] where n is the length of the list (all distinct integers in range [1, n]).

----Output-----

The output is an integer representing the minimum number of adjacent swaps needed.
```

### Function signature

```lean
def semiOrderedPermutation (nums : List Int) (h_precond : semiOrderedPermutation_precond (nums)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  let n := nums.length
  n > 0 ∧
  -- Must be a permutation of [1..n]: all distinct, all in range
  List.Nodup nums ∧
  nums.all (fun x => 1 ≤ x ∧ x ≤ Int.ofNat n)

-- [postcond]
  let n := nums.length
  let pos1 := nums.idxOf 1
  let posn := nums.idxOf (Int.ofNat n)
  if pos1 > posn then
    pos1 + n = result + 2 + posn
  else
    pos1 + n = result + 1 + posn
```

### Submitted program (helpers, then the body of the function)

```lean
let n := nums.length
let pos1 := nums.idxOf 1
let posn := nums.idxOf (Int.ofNat n)
-- Calculate the number of swaps needed to move 1 to the front and n to the end.
-- Moving 1 from pos1 to index 0 requires pos1 swaps.
-- Moving n from posn to index n-1 requires (n-1) - posn swaps.
-- If pos1 > posn, the paths cross, so we subtract 1.
let moves1 := pos1
let movesn := (Int.ofNat n) - 1 - posn
let total := moves1 + movesn
let adjustment := if pos1 > posn then 1 else 0
total - adjustment
```


---

## I121

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that converts all uppercase characters in a given string to their lowercase equivalents while keeping the other characters unchanged. The output string must have the same length as the input string.

-----Input-----
The input consists of:
s: A string that may contain both uppercase and lowercase characters.

-----Output-----
The output is a string:
Returns a new string where every uppercase letter has been converted to lowercase, and every non-uppercase character remains exactly as in the input.

-----Note-----
There are no preconditions; the method is expected to work for any non-null string.
```

### Function signature

```lean
def toLowercase (s : String) (h_precond : toLowercase_precond (s)) : String :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def isUpperCase (c : Char) : Bool :=
  'A' ≤ c ∧ c ≤ 'Z'

def shift32 (c : Char) : Char :=
  Char.ofNat (c.toNat + 32)

-- [precond]
  True

-- [postcond]
  let cs := s.toList
  let cs' := result.toList
  (result.length = s.length) ∧
  (∀ i : Nat, i < s.length →
    (isUpperCase cs[i]! → cs'[i]! = shift32 cs[i]!) ∧
    (¬isUpperCase cs[i]! → cs'[i]! = cs[i]!))
```

### Submitted program (helpers, then the body of the function)

```lean
let cs := s.toList
String.mk (cs.map (fun c => if isUpperCase c then shift32 c else c))
```


---

## I122

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
def sumPowers (n : Nat) (k : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else
      let digit := n / 10
      go (n / 10) (acc + digit ^ k)
  go n 0

let k := countDigits n
let n' := List.foldl (fun acc d => acc + d ^ k) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
n' = n
```


---

## I123

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let k := countDigits n
let sum := List.foldl (fun acc d => acc + (d ^ k)) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
if sum = n then true else false
```


---

## I124

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines whether two given integers have opposite signs. In other words, the method should return true if one integer is positive and the other is negative. Note that zero is considered neither positive nor negative; therefore, if either integer is zero, the method should return false.

-----Input-----
The input consists of two integers:
a: An integer.
b: An integer.

-----Output-----
The output is a Boolean value:
Returns true if one of the integers is positive and the other is negative (i.e., they have opposite signs).
Returns false if both integers are either non-negative or non-positive, or if one (or both) is zero.
```

### Function signature

```lean
def hasOppositeSign (a : Int) (b : Int) (h_precond : hasOppositeSign_precond (a) (b)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → result) ∧
  (¬((a < 0 ∧ b > 0) ∨ (a > 0 ∧ b < 0)) → ¬result)
```

### Submitted program (helpers, then the body of the function)

```lean
((a > 0 ∧ b < 0) ∨ (a < 0 ∧ b > 0)) ∧ true
```


---

## I125

### Task description

```text
-----Description----- 
This task requires writing a Lean 4 method that determines the minimum of two integers. The method should return the smaller of the two numbers. When both numbers are equal, either one may be returned.

-----Input-----
The input consists of two integers:
a: The first integer.
b: The second integer.

-----Output-----
The output is an integer:
Returns the smaller value between the input integers, ensuring that the result is less than or equal to both inputs.
```

### Function signature

```lean
def myMin (a : Int) (b : Int) (h_precond : myMin_precond (a) (b)) : Int :=
```

### Locked specification (precondition and postcondition)

```lean
-- [precond]
  True

-- [postcond]
  (result ≤ a ∧ result ≤ b) ∧
  (result = a ∨ result = b)
```

### Submitted program (helpers, then the body of the function)

```lean
if a ≤ b then a else b
```


---

## I126

### Task description

```text
-----Description-----
This task requires writing a Lean 4 method that determines whether a given number `n` is an Armstrong number (also known as a Narcissistic number). An Armstrong number is a number that is equal to the sum of its own digits raised to the power of the number of digits.

-----Input-----
The input consists of one natural number:
- `n: Nat`: The number to check if it satisfies the Armstrong property.

-----Output-----
The output is a boolean value:
- `Bool`: Return `true` if `n` is an Armstrong number, otherwise return `false`.
```

### Function signature

```lean
def isArmstrong (n : Nat) (h_precond : isArmstrong_precond (n)) : Bool :=
```

### Locked specification (precondition and postcondition)

```lean
-- [solution_aux]
def countDigits (n : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + 1)
  go n (if n = 0 then 1 else 0)

-- [precond]
  True

-- [postcond]
  let n' := List.foldl (fun acc d => acc + d ^ countDigits n) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
  (result → (n = n')) ∧
  (¬ result → (n ≠ n'))
```

### Submitted program (helpers, then the body of the function)

```lean
let k := countDigits n
let sumPowers := List.foldl (fun acc d => acc + d ^ k) 0 (List.map (fun c => c.toNat - '0'.toNat) (toString n).toList)
sumPowers = n
```


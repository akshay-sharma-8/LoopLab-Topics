"""Array practice set. Expected values are computed locally, including custom cases."""
from collections import Counter
from math import prod

def problem(title, method, kind, text, hint, samples, extra, param=None):
    return dict(title=title, method=method, kind=kind, text=text, hint=hint, samples=samples, extra=extra, param=param)

problems = [
 problem("Second Largest Element","secondLargest","int",
 "Given an integer array nums, return the second-largest distinct element in the array. You can assume that at least two distinct values exist.",
 "A repeated maximum cannot take second place. What two values could you keep while scanning from left to right?",
 [[10,25,15,40,30],[5,5,3,2],[-8,-2,-5]],[[2,1],[1,2,2,2],[0,-1,0,-5],[-2147483648,2147483647],[9,8,7,6],[1,1,5,5,7,7]]),
 problem("Reverse Array","reverse","void",
 "Reverse nums in place. Modify the original array without creating a second array.",
 "Try exchanging elements from opposite ends. When should the two indices stop?",
 [[1,2,3,4,5],[7],[1,2]],[[],[2,2,3,2],[0,1,-1,2,-2],[6,6]]),
 problem("Missing Number","missingNumber","int",
 "An array nums contains distinct integers from 1 through n with exactly one value missing. Return that value. Here n equals the array length plus one.",
 "Think about the sum of all integers from 1 through n, including the missing value.",
 [[1,2,4,5,6],[2,3,4],[1,2,3]],[[1],[2],[6,4,2,1,3],[4,1,3],[5,2,1,3]]),
 problem("Move Zeroes","moveZeroes","void",
 "Move all zeroes in nums to the end in place. Preserve the relative order of all non-zero elements.",
 "Keep track of the next position that should receive a non-zero value.",
 [[0,1,0,3,12],[0,0,1],[1,2,3]],[[0],[0,0,0],[],[-1,0,-2,0,3],[4,0,4,0]]),
 problem("Two Sum","twoSum","array",
 "Return the zero-based indices of two different elements in nums whose sum equals target. Exactly one pair exists. Either index order is accepted.",
 "For each value, think about which matching value you would need to have seen earlier.",
 [([2,7,11,15],9),([3,2,4],6),([3,3],6)],[([-5,0,4,2],-1),([0,0],0),([7,3,8,9],17),([8,1,-3,9],6)],"target"),
 problem("Rotate Array","rotate","void",
 "Rotate nums to the right by k positions in place. A value that moves past the end wraps back to the beginning.",
 "A full rotation leaves the array unchanged. How many shifts really matter?",
 [([1,2,3,4,5,6,7],3),([1,2,3],4),([1,2],0)],[([0],100),([1,2,3],3),([-2,0,4,6],2),([5,9],21)],"k"),
 problem("Maximum Subarray Sum","maxSubArray","int",
 "Return the largest sum of a non-empty contiguous subarray of nums. The elements can all be negative.",
 "At each position, decide whether to extend the previous segment or start a new one.",
 [[-2,1,-3,4,-1,2,1,-5,4],[-5,-2,-8],[1,2,3]],[[0],[-12],[5,-10,8],[4,-1,2,1],[-1,0,-2]]),
 problem("Majority Element","majorityElement","int",
 "Return the value that occurs more than half the time in nums. A majority element is guaranteed to exist.",
 "What happens to the majority if you repeatedly remove pairs of different values?",
 [[2,2,1,1,1,2,2],[3,3,4],[7]],[[0,1,0],[-2,-2,1,3,-2],[5,4,4,4],[8,8]]),
 problem("Sort Colors","sortColors","void",
 "Sort nums in place in ascending order. Each element is 0, 1 or 2. Avoid built-in sorting functions.",
 "Try keeping separate regions for zeroes, unknown values and twos.",
 [[2,0,2,1,1,0],[2,1,0],[1,1,1]],[[2,2,0,0],[],[0],[1,2,0,2,1],[0,1,2]]),
 problem("Product Except Self","productExceptSelf","array",
 "For each position in nums, return the product of every other element. Return the resulting array without using division.",
 "Consider the product to the left of each position and the product to its right.",
 [[1,2,3,4],[-1,1,0,-3,3],[2,5]],[[0,0,1,2],[0,3],[-3,-4,-5],[1,1,1],[2,-3,4,0]])
]
def check(ok,msg):
    if not ok: raise ValueError(msg)
def integer(x):
    return type(x) is int and -2147483648<=x<=2147483647
def expected(i,a,b):
    check(isinstance(a,list) and len(a)<=500 and all(map(integer,a)), "Enter an array of up to 500 signed 32-bit integers.")
    n=len(a)
    if problems[i]['param']: check(integer(b),"The second argument must be a 32-bit integer.")
    if i==0:
        check(len(set(a))>=2,"Use at least two distinct integers.")
        return sorted(set(a))[-2]
    if i==1: return a[::-1]
    if i==2:
        diff=set(range(1,n+2))-set(a)
        check(n and len(diff)==1,"Use distinct values from 1 through length + 1 with one missing.")
        return diff.pop()
    if i==3: return [v for v in a if v]+[0]*a.count(0)
    if i==4:
        pairs=[[j,k] for k in range(n) for j in range(k) if a[j]+a[k]==b]
        check(len(pairs)==1,"Exactly one pair must sum to the target.")
        return pairs[0]
    if i==5:
        check(n and b>=0,"Use a non-empty array and a non-negative k.")
        k=b%n
        return a[-k:]+a[:-k]
    if i==6:
        check(n,"Enter at least one element.")
        running=best=a[0]
        for v in a[1:]:
            running=max(v,running+v)
            best=max(running,best)
        check(integer(best),"The maximum sum must fit a Java int.")
        return best
    if i==7:
        check(n,"Enter at least one element.")
        value,count=Counter(a).most_common(1)[0]
        check(count*2>n,"One element must occur more than half the time.")
        return value
    if i==8:
        check(set(a)<={0,1,2},"Only 0, 1 and 2 are allowed.")
        return sorted(a)
    check(n>=2,"Enter at least two elements.")
    out=[prod(a[:j]+a[j+1:]) for j in range(n)]
    check(all(map(integer,out)),"Every output must fit a Java int.")
    return out

def case(i,x):
    a,b=x if problems[i]['param'] else (x,None)
    return dict(nums=a,arg=b,expected=expected(i,a,b))
def catalog():
    return [dict({k:v for k,v in p.items() if k not in ('samples','extra')},
                 samples=[case(i,x) for x in p['samples']]) for i,p in enumerate(problems)]

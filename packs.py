"""Trusted local practice packs. The browser receives descriptions and examples only."""
from collections import Counter
from bisect import bisect_left,bisect_right
from math import isqrt
from itertools import accumulate
import re
from problems import check,integer

def brackets(s):
    check(set(s)<=set('()[]{}'),'Use only parentheses, square brackets and braces.')
    stack=[]
    for c in s:
        if c in '([{':stack.append(c)
        elif not stack or stack.pop()!='([{'[')]}'.index(c)]: return False
    return not stack

def bigger(a):
    return [next((x for x in a[i+1:] if x>v),-1) for i,v in enumerate(a)]

def cancel(s):
    stack=[]
    for ch in s:
        if stack and stack[-1]==ch:stack.pop()
        else:stack.append(ch)
    return ''.join(stack)

def factorial_zeros(n):
    check(n>=0,'Use a non-negative number.')
    count=0
    while n:
        n//=5
        count+=n
    return count

def best_window(a,k):
    check(1<=k<=len(a),'Use 1 ≤ k ≤ array length.')
    return max(sum(a[j:j+k]) for j in range(len(a)-k+1))

def unique_run(s):
    seen={}
    left=ans=0
    for i,c in enumerate(s):
        left=max(left,seen.get(c,-1)+1)
        seen[c]=i
        ans=max(ans,i-left+1)
    return ans

def top(a):
    check(len(a)>0,'Use a non-empty array.')
    return Counter(a).most_common(1)[0][0]

PACKS={}
def group(topic,key):
    PACKS[key]=dict(topic=topic,items=[])
    def add(title,method,inp,kind,text,hint,tests,fn,param=None):
        PACKS[key]['items'].append(dict(topic=topic,title=title,method=method,input=inp,kind=kind,
            text=text,hint=hint,difficulty='Easy' if len(PACKS[key]['items'])<2 else 'Medium',
            param=param,tests=tests,fn=fn,pack=key))
    return add
q=group('Strings','strings')
q('Reverse a String','reverseText','str','str','Return the characters of s in reverse order. Keep spaces and punctuation.','Think about reading from the end.',['hello','a b','', 'x','level','Code!'],lambda s:s[::-1])
q('Palindrome Check','isPalindrome','str','bool','Return true if s reads the same in both directions. Compare characters exactly. The empty string counts as a palindrome.','Compare characters at opposite ends.',['level','hello','Aba','','a','aa','noon'],lambda s:s==s[::-1])
q('First Unique Character','firstUnique','str','int','Return the index of the first character in s that appears exactly once. Return -1 if none exists.','Count first, then check the original order.',['swiss','aabb','apple','','a','a a','test'],lambda s:next((i for i,v in enumerate(s) if s.count(v)==1),-1))
q=group('Hashing','hashing')
q('Contains Duplicate','hasDuplicate','array','bool','Return true if any value in nums occurs more than once.','Which collection stores distinct values?',[[1,4,1],[1,2,3],[],[-1,0,-1],[7],[0,0]],lambda a:len(set(a))<len(a))
q('Count Distinct Values','countDistinct','array','int','Return the number of distinct integers in nums.','Remember each new value once.',[[4,5,5,6],[],[7,7],[-5,1,0,-5],[9],[-1,-2]],lambda a:len(set(a)))
q('Most Frequent Value','mostFrequent','array','int','Find the most frequent integer in non-empty nums. If tied, return the one that first appeared earliest.','Count frequencies before deciding which value wins.',[[3,1,1,3],[8,2,2],[7],[2,3,3,2,3,2],[-2,-2,5],[0,1,0]],top)
q=group('Binary Search','search')
a=[([1,3,3,5],3),([2,4,8],5),([],2),([0],0),([-9,-3,-3,0],-3),([1,1,1],1),([2,4],7),([1],-2)]
q('Search Insert Position','searchInsert','array','int','In sorted nums, return the first index with a value at least target, or the length if none exists. Aim for logarithmic time.','Decide whether the midpoint can still be the first answer.',a,bisect_left,'target')
q('First Occurrence','firstIndex','array','int','Given sorted nums, find the first index of target. Return -1 if absent. Aim for logarithmic time.','Continue to the left when you find a match.',a,lambda a,x:a.index(x) if x in a else -1,'target')
q('Count Occurrences','countTarget','array','int','In sorted nums, count occurrences of target in logarithmic time.','Find the boundaries on both sides of the target.',a,lambda a,x:bisect_right(a,x)-bisect_left(a,x),'target')
q=group('Sorting','sorting')
q('Ascending Order','ascending','array','array','Return nums in non-decreasing order. Implement your own sorting algorithm.','Consider inserting one element at a time.',[[4,-1,2],[2,2,1],[],[7],[-1,2,-5,0],[1,2,3]],sorted)
q('Sorted Squares','sortedSquares','array','array','Return the squares of the elements of sorted nums in ascending order. Use values from -46340 to 46340.','Compare absolute values at each end.',[[-5,-1,2,3],[-2,0,2],[],[-4,-1],[0],[1,7]],lambda a:sorted(x*x for x in a))
q('Inversion Count','inversions','array','int','Count pairs of indices i < j where nums[i] > nums[j]. Equal values are not inversions.','How many smaller right-side values can you count while merging?',[[2,4,1,3,5],[3,2,1],[1,1],[],[4,3,2,1],[-1,-2,0]],lambda a:sum(x>y for i,x in enumerate(a) for y in a[i+1:]))
q=group('Stacks','stacks')
q('Balanced Brackets','isBalanced','str','bool','Return true when brackets in s are correctly paired and nested. Use only ()[]{}. Empty input is balanced.','Closing brackets must match the most recent open bracket.',['([])','([)]','{}[]','',')','(()','{[()]}'],brackets)
q('Cancel Adjacent Pairs','cancelPairs','str','str','Repeatedly remove adjacent identical pairs from s until no more remain. Return the remaining string.','Compare each new character with the last surviving one.',['abbaca','azxxzy','aaaa','','a','abccba','aabbc'],cancel)
q('Next Greater Value','nextGreater','array','array','For every element, return the first strictly greater value to its right or -1 if none exists.','Keep indices that are waiting for a larger number.',[[2,1,2,4,3],[3,3,3],[],[1],[-3,-2,0],[5,4,3,2]],bigger)
q=group('Math','math')
q('Digit Sum','digitSum','int','int','Return the sum of the decimal digits of n, ignoring its sign.','Extract one digit at a time.',[123,-47,0,5,10001,-999],lambda n:sum(map(int,str(abs(n)))))
q('Prime Check','isPrime','int','bool','Return true if n is prime. Integers below 2 are not prime.','Look for a divisor up to the square root of n.',[17,25,1,-7,0,2,49,97],lambda n:n>1 and all(n%d for d in range(2,isqrt(n)+1)))
q('Factorial Trailing Zeroes','trailingZeros','int','int','Return the number of trailing zeroes in n factorial for non-negative n.','Count factors of five contributed by multiples of 5, 25 and higher powers.',[5,25,0,4,100,625],factorial_zeros)
q=group('Sliding Window','window')
q('Maximum Window Sum','maxWindow','array','int','Return the greatest sum of k consecutive integers in nums. Use 1 ≤ k ≤ array length.','Track the element entering and the one leaving.',[([2,4,1,8],2),([-4,-1,-2],2),([3],1),([0,0],2),([9,2,1],3),([5,1,4],1)],best_window,'k')
q('Count Vowels in a Window','maxVowels','str','int','Find the most vowels in any k consecutive characters of s. Count a, e, i, o, u in either case. Use 1 ≤ k ≤ length.','Update a counter when the window moves.',[('abciiidef',3),('AEIOU',2),('xyz',1),('a',1),('Hello',5),('a b',2)],lambda s,k:best_window([c.lower() in 'aeiou' for c in s],k),'k')
q('Longest Unique Substring','longestUnique','str','int','Return the length of the longest contiguous substring of s without repeated characters.','Remember the last index where each character appeared.',['abcabcbb','bbbbb','pwwkew','','abba','a b c','dvdf'],unique_run)

INDEX={p['method']:p for group in PACKS.values() for p in group['items']}
def check_value(kind,value):
    if kind=='array': check(isinstance(value,list) and len(value)<=500 and all(map(integer,value)),'Use an array of up to 500 signed 32-bit integers.')
    elif kind=='int': check(integer(value),'Use a signed 32-bit integer.')
    elif kind=='str': check(type(value) is str and re.fullmatch(r'[ -~]{0,500}',value) is not None,'Use up to 500 printable ASCII characters.')
    elif kind=='bool': check(type(value) is bool,'Use true or false.')
    else: raise ValueError('Unsupported type.')
    return value

def build_case(p,nums,arg=None):
    check_value(p['input'],nums)
    if p['param']:check_value('int',arg)
    if p['pack']=='search' or p['method']=='sortedSquares': check(sorted(nums)==nums,'Use a sorted array.')
    result=p['fn'](nums,arg) if p['param'] else p['fn'](nums)
    return dict(nums=nums,arg=arg,expected=check_value(p['kind'],result))

def packed(p):
    rows=[build_case(p,*v) if p['param'] else build_case(p,v) for v in p['tests']]
    return dict({k:v for k,v in p.items() if k not in ('fn','tests')},samples=rows[:3],extra=rows[3:])

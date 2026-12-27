const estimate = require('./dist/analysis.js');
const assert = require('node:assert/strict');
for (const [lang, code, expected] of [
 ['java','Arrays.sort(nums); return nums[nums.length-2];','O(n log n)'],
 ['java','for(int i=0;i<n;i++){for(int j=0;j<n;j++){x++;}}','O(n²)'],
 ['java','for(int x: nums) a++; for(int y: nums) b++;','O(n)'],
 ['java','// Arrays.sort(nums);\nreturn nums[0];','O(1)'],
 ['python','while n > 0:\n    n //= 2','O(log n)'],
 ['python','for i in nums:\n    for j in nums:\n        print(j)','O(n²)'],
 ['python','for i in nums:\n    nums.sort()','O(n² log n)'],
 ['python','return sorted(nums)','O(n log n)'],
 ['python','def solve(n):\n    return solve(n-1)',undefined],
 ['python','pass',undefined]
]) assert.equal(estimate(code,lang,'solve').time,expected,code);

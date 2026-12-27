"""Run with python3 -B test_questions.py. All new questions go to a temporary database."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import questions
from server import process
from smoke_test import request

class QuestionsTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home=tmp.name
        db=patch.object(questions,'DB',Path(self.home)/'questions.db')
        db.start()
        self.addCleanup(db.stop)
        self.spec=json.loads(Path(__file__).with_name('examples.json').read_text())[0]
        self.token=json.loads(request('/api/session')[1])['token']

    def post(self,**data):
        status,result=request('/api/run',data,self.token)
        self.assertEqual(status,200)
        return json.loads(result)

    def test_install(self):
        self.assertEqual(len(questions.catalog()),10)
        self.assertEqual(self.post(action='install',topic='strings')['added'],[10,11,12])
        self.assertEqual(self.post(action='install',topic='strings')['skipped'],3)
        subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('questions.py')),'add','stacks'],
                       check=True,env=dict(os.environ,LOOPLAB_HOME=self.home))
        self.assertEqual(len(json.loads(request('/api/session')[1])['problems']),16)
        self.assertEqual(len(self.post(action='install',topic='all')['added']),15)
        self.assertEqual(len(questions.catalog()),31)
        self.assertIn('error',self.post(action='install',topic='unknown'))
        self.assertEqual(self.post(action='check',id=10,test={'nums':'code'})['expected'],'edoc')
        self.assertTrue(self.post(action='check',id=13,test={'nums':'[]({})'})['expected'])
        self.assertFalse(self.post(action='check',id=13,test={'nums':'([)]'})['expected'])

    def test_custom(self):
        bad=dict(self.spec,title='Another',tests=[{'input':'text','expected':0}])
        self.assertIn('error',self.post(action='create',spec=[self.spec,bad]))
        self.assertEqual(len(questions.catalog()),10)
        self.assertEqual(self.post(action='create',spec=self.spec)['added'],[10])
        self.assertEqual(self.post(action='create',spec=self.spec)['skipped'],1)
        self.assertEqual(len(questions.catalog()[10]['samples']),3)
        code='class Solution:\n    def solve(self,nums): return sum(x%2==0 for x in nums)'
        rows=self.post(action='submit',id=10,lang='python',code=code)['rows']
        self.assertEqual(len(rows),4)
        self.assertTrue(all(r['passed'] for r in rows))
        x=self.post(action='run',id=10,lang='python',code=code,cases=[{'nums':[2,6,3],'expected':2}])
        self.assertTrue(x['rows'][0]['passed'])
        self.assertIn('error',self.post(action='run',id=10,lang='python',code=code,cases=[{'nums':[2,6,3]}]))

    def test_extra(self):
        self.post(action='install',topic='all')
        tests={'maxWindow':([2,1,5,1,3,2],3,9),'maxVowels':('programming',3,1),
            'isPrime':(91,None,False),'nextGreater':([4,1,2],None,[-1,2,-1]),
            'cancelPairs':('abba',None,''),'inversions':([3,2,1],None,3),
            'countTarget':([0,1,1,1,5],1,3),'mostFrequent':([5,4,4,5],None,5)}
        for i,p in enumerate(questions.catalog()):
            if p['method'] in tests:
                value,arg,result=tests.pop(p['method'])
                self.assertEqual(process(dict(action='check',id=i,test=dict(nums=value,arg=arg)))['expected'],result)
        self.assertFalse(tests)

if __name__=='__main__':unittest.main()

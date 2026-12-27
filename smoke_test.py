import json
import socket
import threading
import unittest
from types import SimpleNamespace
from server import Handler, pack, catalog

def request(route, data=None, token="", origin="http://127.0.0.1:8765"):
    """Exercise HTTP framing and handler logic over a private in-process socket pair."""
    a,b=socket.socketpair()
    def respond():
        with b: Handler(b,('127.0.0.1',10001),SimpleNamespace(server_port=8765))
    thread=threading.Thread(target=respond)
    thread.start()
    with a:
        body=pack(data).encode() if data else b''
        method='POST' if data else 'GET'
        headers=f'{method} {route} HTTP/1.1\r\nHost: 127.0.0.1:8765\r\nOrigin: {origin}\r\nX-LoopLab: {token}\r\nContent-Type: application/json\r\nContent-Length: {len(body)}\r\n\r\n'
        a.sendall(headers.encode()+body)
        with a.makefile('rb') as reader: raw=reader.read()
    thread.join()
    header,body=raw.split(b'\r\n\r\n',1)
    return int(header.split()[1]),body

class PracticeTest(unittest.TestCase):
    def test_assets(self):
        for path in ['/', '/vendor/editor.js','/style.css','/app.js','/icons.js','/vendor/inter.woff2']:
            status,body=request(path)
            self.assertEqual(status,200)
            self.assertTrue(len(body))
    def test_runner(self):
        status,body=request('/api/session')
        data=json.loads(body)
        self.assertEqual(data['problems'],catalog())
        token=data['token']
        req={'id':0,'action':'check','test':{'nums':[9,9,-7]}}
        self.assertEqual(request('/api/run',req)[0],403)
        self.assertEqual(request('/api/run',req,token,'http://example.invalid')[0],403)
        def call(obj):
            status,resp=request('/api/run',obj,token)
            self.assertEqual(status,200)
            return json.loads(resp)
        self.assertEqual(call(req)['expected'],-7)
        self.assertIn('error',call(dict(req,test={'nums':[1,1]})))
        for language,source in [
            ('java','import java.util.*;\nclass Solution { public int secondLargest(int[] nums){ Arrays.sort(nums); return nums[nums.length-2]; }}'),
            ('python','class Solution:\n    def secondLargest(self, nums):\n        return sorted(nums)[-2]')]:
            result=call(dict(id=0,lang=language,action='run',code=source,cases=catalog()[0]['samples']+[req['test']]))
            self.assertNotIn('error',result)
            self.assertEqual([x['passed'] for x in result['rows']],[True,False,True,False])
if __name__=='__main__': unittest.main()

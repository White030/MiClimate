import unittest,struct,os,sys,tempfile
from pathlib import Path
import reader as a
from cryptography.hazmat.primitives.ciphers.aead import AESCCM

class Test(unittest.TestCase):
 def setUp(self):
  self.key=os.urandom(16)
  self.addr=os.urandom(6)
 def make(self,fields):
  hdr=b'\x58\x59\xb5\x55\x04'+self.addr
  count=b'\x03\x00\x00'
  enc=AESCCM(self.key,tag_length=4).encrypt(self.addr+hdr[2:5]+count,fields,b'\x11')
  return hdr+enc[:-4]+count+enc[-4:]
 def test_read(self):
  frame=self.make(struct.pack('<HBfHBBHBB',0x4c01,4,23.25,0x4c02,1,58,0x4803,1,75))
  self.assertEqual(a.parse(frame,self.addr,self.key),('ok',dict(temperature=23.25,humidity=58,battery=75)))
  self.assertEqual(a.parse(frame,self.addr,None),('key',{}))
  self.assertEqual(a.parse(frame,self.addr,os.urandom(16)),('invalid',{}))
  self.assertEqual(a.parse(frame[:-1],self.addr,self.key),('invalid',{}))
  self.assertEqual(a.parse(frame[:2]+b'\0\0'+frame[4:],self.addr,self.key),('other',{}))
 def test_mini(self):
  f=self.make(struct.pack('<HBfHBBHBB',0x4801,4,21.5,0x4802,1,49,0x4803,1,67))
  self.assertEqual(a.parse(f,self.addr,self.key),('ok',dict(temperature=21.5,humidity=49,battery=67)))
  f=self.make(struct.pack('<HBf',0x4808,4,47.5))
  self.assertEqual(a.parse(f,self.addr,self.key),('ok',dict(humidity=47.5)))
 def test_empty(self):
  self.assertEqual(a.parse(b'\x10\x50\xb5\x55\x01',self.addr,None)[0],'pair')
  self.assertEqual(a.parse(self.make(b'\x03\x48\x04\x10'),self.addr,self.key)[0],'bad')
 def test_history(self):
  rows=[]
  for i in range(1600):a.add(rows,60*i,{'temperature':i/100})
  self.assertEqual(len(rows),1440)
  a.add(rows,60*1599+1,{'humidity':59})
  self.assertEqual(rows[-1][1:],[15.99,59,None])
  self.assertEqual(len(a.display(rows,60*1599+1,'ok').splitlines()),145)
  a.add(rows,60*1599+86400,{})
  self.assertFalse(rows)
 def test_key(self):
  tmp=a.protect(self.key)
  self.assertNotIn(self.key,tmp)
  self.assertEqual(self.key,a.protect(tmp,True))
if __name__=='__main__':unittest.main()

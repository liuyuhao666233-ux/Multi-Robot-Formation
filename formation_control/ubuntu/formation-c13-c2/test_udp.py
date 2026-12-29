import unittest,socket,struct
from udp_link import Link,PACKET
class TestUDP(unittest.TestCase):
    def test_link(self):
        a=b=None
        try:
            a=Link(1,["127.0.0.1"]*2,43980)
            b=Link(2,["127.0.0.1"]*2,43980)
            a.send(.45)
            self.assertEqual(b.receive(),.45)
            a.sock.sendto(PACKET.pack(b"FRM1",1,1,.9),("127.0.0.1",43982))
            self.assertIsNone(b.receive())
            a.sock.sendto(PACKET.pack(b"FRM1",1,2,float("nan")),("127.0.0.1",43982))
            self.assertIsNone(b.receive())
            a.sock.sendto(b"bad",("127.0.0.1",43982))
            self.assertIsNone(b.receive())
            a.sock.sendto(PACKET.pack(b"FRM1",1,3,.6),("127.0.0.1",43982))
            self.assertEqual(b.receive(),.6)
        finally:
            if a:a.close()
            if b:b.close()
if __name__=="__main__":unittest.main()

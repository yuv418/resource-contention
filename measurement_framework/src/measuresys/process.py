# https://docs.python.org/3/library/bisect.html
import bisect
from collections import namedtuple
from operator import attrgetter

PCData = namedtuple('PCData', ('pc', 'tsc'))
filename = "/home/nonuser/Projects/cs493/pintool/DynamoRIO-Linux-11.3.0-1/samples/bin/instrace.iperf3.120164.0001.log"

with open(filename) as f:
    q = f.readlines()[1:]

# we want to build a BST where 
data = [PCData(int(j[0], base=16), int(j[2])) for j in [i.split(" ") for i in q]]
data.sort(key=attrgetter('tsc'))
print(bisect.bisect(data, ))


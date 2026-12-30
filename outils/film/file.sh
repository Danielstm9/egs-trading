P=../bv/v/bin/python
for v in s r; do VAR=$v $P file.py 810 1440 11 0:1 PF; done
for v in s r; do VAR=$v $P file.py 1600 900 11 0:1 LF; done
VAR=r $P file.py 2000 1000 20 9 PH

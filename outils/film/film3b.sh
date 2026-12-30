P=../bv/v/bin/python
for v in s d; do TOUT=1 PAS=1 VAR=$v $P film3.py 810 1440 10 :1 x >mf1$v 2>&1; done

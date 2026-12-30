# film4.sh FORMAT PAS : une moitié d'un format, haute définition
for v in s d; do FMT=$1 TOUT=1 PAS=$2 VAR=$v ../bv/v/bin/python film4.py 1215 2160 24 :1 x >m4$1$2$v 2>&1; done

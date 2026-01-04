p='input.py'
with open(p,'r',encoding='utf-8') as f:
    s=f.read()
checks=['eval(','literal_eval(','verify=False','hashlib.md5','S_IRWXO','0o777','API_KEY =']
for c in checks:
    print(c, c in s)
# show surrounding text for matches
for c in checks:
    i=s.find(c)
    if i!=-1:
        print('\n---',c,'---')
        print(s[max(0,i-40):i+40])

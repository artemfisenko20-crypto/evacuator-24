import re, time
s = open(r"C:\Users\Мазай\Desktop\22.htm", encoding="utf-8", errors="replace").read()
i = s.find("tripo_pbr_model_b0614567")
print(repr(s[i-60:i+1000]))
print("now", int(time.time()))

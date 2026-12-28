import re, subprocess
s = open(r"C:\Users\Мазай\Desktop\22.htm", encoding="utf-8", errors="replace").read()
s2 = s.replace("\\u002F", "/")
m = re.search(r'https://tripo-data\.rg1\.data\.tripo3d\.com/[^"\\\s]+?tripo_pbr_model[^"\\\s]+?\.glb\?[^"\\\s]+', s2)
url = m.group(0)
print("len", len(url), url[-80:])
open(r"D:\Projects\evacuator-24\tools\tripo_url.txt","w").write(url)
r = subprocess.run(["curl.exe","-sS","-L","-o",r"D:\Projects\evacuator-24\model\tripo\tripo_pbr_model.glb","-w","%{http_code} %{size_download}","-H","Referer: https://studio.tripo3d.ai/","-H","User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",url],capture_output=True,text=True)
print(r.stdout, r.stderr[:300])

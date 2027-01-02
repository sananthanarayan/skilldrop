import sys
import urllib.request

url = sys.argv[1]
vid = url.split("v=")[-1][:11]
with urllib.request.urlopen("https://www.youtube.com/watch?v=" + vid, timeout=20) as r:
    page = r.read().decode("utf-8", "replace")
print(page[:4000])

from _common import *
from PIL import Image, ImageDraw
from engine import candidate_ranking as R, modular

im=Image.new("RGBA",(32,32))
ImageDraw.Draw(im).rectangle((8,4,23,27),fill=(120,80,160,255))
good=modular.png_uri(im)
bad=modular.png_uri(Image.new("RGBA",(32,32),(120,80,160,255)))
empty=modular.png_uri(Image.new("RGBA",(32,32)))
d=R.rank([bad,good,empty])
ok(d["recommended"]==1,"clean cutout ranked first")
ok(d["ranked"][-1]["eligible"] is False,"empty candidate excluded")
ok(bool(d["ranked"][1]["feedback"]),"quality issue feedback")
ok(R.rank([good,good])["tie"],"tie reported")
ok(R.rank([good,good])["recommended"] is None,"no arbitrary tie recommendation")
ok(R.rank([empty])["recommended"] is None,"empty never recommended")
ok(R.rank([good],reference=good)["ranked"][0]["score"]==100,"matching reference score")
try:R.rank([])
except ValueError:ok(True,"empty batch rejected")
else:ok(False,"empty batch accepted")
done("test_phase74g_candidate_ranking")

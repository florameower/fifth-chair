import sys,glob,os; from PIL import Image
out=sys.argv[1]; f=[x for a in sys.argv[2:] for x in sorted(glob.glob(a),key=lambda z:int(z.split('_')[-1][:-4]))]; c=6; s=Image.new('RGB',(c*324,((len(f)+c-1)//c)*216))
for i,x in enumerate(f): s.paste(Image.open(x).resize((320,213)),(i%c*324,i//c*216))
s.save(out)

exec(open('rt.py',encoding='utf-8').read())
W=640
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',15)
sheet=Image.new('RGB',(W*3,W*2),(30,28,26))
for i,h in enumerate(H3):
    root,groups=load(h); T=tris(groups,True)
    xs=[v[0] for p in T for v in p]; ys=[v[1] for p in T for v in p]; zs=[v[2] for p in T for v in p]
    sc=(W-40)/max(max(xs)-min(xs),max(ys)-min(ys)); cx=(max(xs)+min(xs))/2; cy=(max(ys)+min(ys))/2
    f=lambda x,y:(W/2+(x-cx)*sc,W/2-(y-cy)*sc)
    print(h['name'],'x',round(min(xs),1),round(max(xs),1),'y',round(min(ys),1),round(max(ys),1),'zmin',round(min(zs),2))
    for row,(lo,hi) in enumerate(((-4.0,1.2),(1.2,4.5))):
        im=Image.new('RGB',(W,W),(30,28,26)); d=ImageDraw.Draw(im)
        sel=[p for p in T if up(p)>0.65 and lo<=sum(v[2] for v in p)/3<hi]
        for p in sorted(sel,key=lambda p:max(v[2] for v in p)):
            z=sum(v[2] for v in p)/3; k=(z-lo)/(hi-lo)
            d.polygon([f(v[0],v[1]) for v in p],fill=(int(40+210*k),int(90+120*k),int(200-170*k)))
        for gx in range(int(min(xs))-1,int(max(xs))+1,5):
            d.text((f(gx,0)[0]-8,W-16),str(gx),font=font,fill=(170,170,170))
        for gy in range(int(min(ys))-1,int(max(ys))+1,5):
            d.text((2,f(0,gy)[1]-8),str(gy),font=font,fill=(170,170,170))
        d.text((200,3),'%s z %.1f..%.1f  蓝低黄高'%(h['name'],lo,hi),font=font,fill=(255,255,0))
        sheet.paste(im,(i*W,row*W))
sheet.save('rtplan.png')

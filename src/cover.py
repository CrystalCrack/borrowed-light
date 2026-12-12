from film import Film,out,work,Image
w,h=3840,1608
renderer=Film(w,h,1)
renderer.cover=True
im=Image.frombytes('RGB',(w,h),renderer.draw(223.77))
im.save(out/'Borrowed-Light-Poster.jpg',quality=96,subsampling=0)
im.thumbnail((1200,600),Image.Resampling.LANCZOS)
im.save(work/'poster-check.jpg',quality=94)

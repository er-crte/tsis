import math
from collections import deque
def get_eq_tri(p1,p2):
 w=p2[0]-p1[0]
 return [p1,(p1[0]+w,p1[1]),(p1[0]+w//2,p1[1]-int(w*(math.sqrt(3)/2)))]
def get_rhombus(p1,p2):
 w,h=p2[0]-p1[0],p2[1]-p1[1]
 mx,my=p1[0]+w//2,p1[1]+h//2
 return [(mx,p1[1]),(p2[0],my),(mx,p2[1]),(p1[0],my)]
def flood_fill(surf,pos,tc,fc):
 if tc==fc:return
 r,q,v=surf.get_rect(),deque([pos]),set([pos])
 while q:
  x,y=q.popleft()
  if not r.collidepoint(x,y):continue
  if surf.get_at((x,y))[:3]==tc[:3]:
   surf.set_at((x,y),fc)
   for dx,dy in [(-1,0),(1,0),(0,-1),(0,1)]:
    nx,ny=x+dx,y+dy
    if (nx,ny) not in v:
     q.append((nx,ny));v.add((nx,ny))
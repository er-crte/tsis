import pygame,datetime,math
from tools import get_eq_tri,get_rhombus,flood_fill
pygame.init()
WIDTH,HEIGHT=1000,700
screen=pygame.display.set_mode((WIDTH,HEIGHT))
WHITE,BLACK,RED,GREEN,BLUE=(255,255,255),(0,0,0),(255,0,0),(0,255,0),(0,0,255)
COLORS=[BLACK,RED,GREEN,BLUE,WHITE]
brush_sizes={pygame.K_1:2,pygame.K_2:5,pygame.K_3:10}
current_size,current_color,current_tool=2,BLACK,'pencil'
font=pygame.font.SysFont(None,24)
text_font=pygame.font.SysFont(None,36)
canvas=pygame.Surface((WIDTH,HEIGHT))
canvas.fill(WHITE)
drawing,start_pos,last_pos,text_input,text_pos,is_typing=False,(0,0),(0,0),"",None,False
def draw_toolbar():
 pygame.draw.rect(screen,(220,220,220),(0,0,WIDTH,50))
 i=f"Tool: {current_tool.upper()} | Size: {current_size}px | Color: (C) | 'Ctrl+S' to Save"
 if is_typing:i+=" | TYPING MODE: Enter to apply, Esc to cancel"
 screen.blit(font.render(i,True,BLACK),(10,15))
running,color_index=True,0
while running:
 screen.blit(canvas,(0,0))
 for e in pygame.event.get():
  if e.type==pygame.QUIT:running=False
  if e.type==pygame.KEYDOWN:
   m=pygame.key.get_mods()
   if e.key==pygame.K_s and (m&pygame.KMOD_CTRL):
    pygame.image.save(canvas,f"canvas_{datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.png");continue
   if is_typing:
    if e.key==pygame.K_RETURN:canvas.blit(text_font.render(text_input,True,current_color),text_pos);is_typing,text_input=False,""
    elif e.key==pygame.K_ESCAPE:is_typing,text_input=False,""
    elif e.key==pygame.K_BACKSPACE:text_input=text_input[:-1]
    else:text_input+=e.unicode
    continue
   if e.key in brush_sizes:current_size=brush_sizes[e.key]
   if e.key==pygame.K_c:color_index=(color_index+1)%len(COLORS);current_color=COLORS[color_index]
   t={pygame.K_p:'pencil',pygame.K_l:'line',pygame.K_r:'rect',pygame.K_o:'circle',pygame.K_q:'square',pygame.K_t:'right_tri',pygame.K_y:'eq_tri',pygame.K_h:'rhombus',pygame.K_e:'eraser',pygame.K_f:'fill',pygame.K_x:'text'}
   if e.key in t:current_tool=t[e.key]
  if e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
   if e.pos[1]>50:
    if current_tool=='fill':flood_fill(canvas,e.pos,canvas.get_at(e.pos)[:3],current_color)
    elif current_tool=='text':is_typing,text_pos,text_input=True,e.pos,""
    else:drawing,start_pos,last_pos=True,e.pos,e.pos
  if e.type==pygame.MOUSEBUTTONUP and e.button==1:
   if drawing and current_tool not in ['pencil','eraser']:
    ep=e.pos
    rect=pygame.Rect(min(start_pos[0],ep[0]),min(start_pos[1],ep[1]),abs(ep[0]-start_pos[0]),abs(ep[1]-start_pos[1]))
    if current_tool=='line':pygame.draw.line(canvas,current_color,start_pos,ep,current_size)
    elif current_tool=='rect':pygame.draw.rect(canvas,current_color,rect,current_size)
    elif current_tool=='circle':pygame.draw.circle(canvas,current_color,start_pos,int(math.hypot(ep[0]-start_pos[0],ep[1]-start_pos[1])),current_size)
    elif current_tool=='square':pygame.draw.rect(canvas,current_color,pygame.Rect(start_pos[0],start_pos[1],max(abs(ep[0]-start_pos[0]),abs(ep[1]-start_pos[1])),max(abs(ep[0]-start_pos[0]),abs(ep[1]-start_pos[1]))),current_size)
    elif current_tool=='right_tri':pygame.draw.polygon(canvas,current_color,[start_pos,(start_pos[0],ep[1]),ep],current_size)
    elif current_tool=='eq_tri':pygame.draw.polygon(canvas,current_color,get_eq_tri(start_pos,ep),current_size)
    elif current_tool=='rhombus':pygame.draw.polygon(canvas,current_color,get_rhombus(start_pos,ep),current_size)
   drawing=False
  if e.type==pygame.MOUSEMOTION and drawing:
   if current_tool=='pencil':pygame.draw.line(canvas,current_color,last_pos,e.pos,current_size);last_pos=e.pos
   elif current_tool=='eraser':pygame.draw.circle(canvas,WHITE,e.pos,current_size*3);last_pos=e.pos
 if drawing and current_tool not in ['pencil','eraser']:
  ep=pygame.mouse.get_pos()
  rect=pygame.Rect(min(start_pos[0],ep[0]),min(start_pos[1],ep[1]),abs(ep[0]-start_pos[0]),abs(ep[1]-start_pos[1]))
  if current_tool=='line':pygame.draw.line(screen,current_color,start_pos,ep,current_size)
  elif current_tool=='rect':pygame.draw.rect(screen,current_color,rect,current_size)
  elif current_tool=='circle':pygame.draw.circle(screen,current_color,start_pos,int(math.hypot(ep[0]-start_pos[0],ep[1]-start_pos[1])),current_size)
  elif current_tool=='square':pygame.draw.rect(screen,current_color,pygame.Rect(start_pos[0],start_pos[1],max(abs(ep[0]-start_pos[0]),abs(ep[1]-start_pos[1])),max(abs(ep[0]-start_pos[0]),abs(ep[1]-start_pos[1]))),current_size)
  elif current_tool=='right_tri':pygame.draw.polygon(screen,current_color,[start_pos,(start_pos[0],ep[1]),ep],current_size)
  elif current_tool=='eq_tri':pygame.draw.polygon(screen,current_color,get_eq_tri(start_pos,ep),current_size)
  elif current_tool=='rhombus':pygame.draw.polygon(screen,current_color,get_rhombus(start_pos,ep),current_size)
 if is_typing and text_pos:screen.blit(text_font.render(text_input+"|",True,current_color),text_pos)
 draw_toolbar()
 pygame.display.flip()
pygame.quit()
"""Skyhop — original artwork drawn on a Tkinter Canvas; no assets required."""
import tkinter as tk
from pathlib import Path
import time
import math
from engine import Game, Leaderboard, WIDTH, HEIGHT, FLOOR, BIRD_X, RADIUS, PIPE_WIDTH, DT

class App:
    def __init__(self, root, score_path=None):
        self.root=root
        root.title('Skyhop | Flappy Bird DSA')
        root.resizable(False,False)
        self.canvas=tk.Canvas(root,width=WIDTH,height=HEIGHT,highlightthickness=0,bg='#132e43')
        self.canvas.pack()
        self.game=Game()
        self.board=Leaderboard(score_path or Path.home()/'.skyhop'/'scores.json')
        self.saved=False; self.notice=''; self.acc=0.; self.last=time.perf_counter(); self.held=set()
        root.bind('<KeyPress>',self.key);root.bind('<KeyRelease>',self.release)
        root.bind('<FocusOut>',self.focus_out)
        self.canvas.bind('<Button-1>',lambda e:self.action())
        self.draw(); self.job=root.after(8,self.loop)

    def focus_out(self,event):
        self.held.clear()
        if self.game.state=='playing':self.game.toggle_pause()

    def release(self,event):self.held.discard(event.keysym)

    def key(self,event):
        k=event.keysym
        if k in self.held:return
        self.held.add(k)
        if k in ('space','Up'):self.action()
        elif k.lower()=='p':self.game.toggle_pause()
        elif k.lower()=='r':self.restart()
        elif k=='Escape':self.root.destroy()

    def restart(self):self.game.reset();self.saved=False;self.acc=0.

    def action(self):
        if self.game.state=='over':self.restart();self.game.flap()
        elif self.game.state=='paused':self.game.toggle_pause()
        else:self.game.flap()

    def loop(self):
        now=time.perf_counter();self.acc+=min(now-self.last,.1);self.last=now
        while self.acc>=DT:
            self.game.step();self.acc-=DT
        if self.game.state=='over' and not self.saved:
            self.board.add(self.game.score);self.saved=True
            try:self.board.save()
            except OSError:self.notice='Scores could not be saved to disk.'
        self.draw();self.job=self.root.after(16,self.loop)

    def draw(self):
        c=self.canvas;g=self.game;c.delete('all')
        def rect(x,y,x2,y2,fill,**kw):c.create_rectangle(x,y,x2,y2,fill=fill,outline='',**kw)
        def text(x,y,s,size=12,color='#e8f6f7',weight='normal',**kw):c.create_text(x,y,text=s,fill=color,font=('Helvetica',size,weight),**kw)
        # Original vector landscape; scroll based on simulation, not render frames.
        for i in range(25):
            t=i/24;rgb=tuple(round(a+(b-a)*t) for a,b in zip((25,53,82),(111,176,178)))
            rect(0,i*23,WIDTH,(i+1)*23+1,'#%02x%02x%02x'%rgb)
        c.create_oval(340,82,418,160,fill='#f5d49a',outline='')
        offset=(g.ticks*DT*14)%480
        for shift in (-480,0,480):
            x=shift-offset
            c.create_polygon(x,460,x+95,330,x+160,420,x+244,285,x+356,430,x+440,350,x+520,460,x+520,FLOOR,x,FLOOR,fill='#3e7180',outline='')
        offset=(g.ticks*DT*27)%480
        for shift in (-480,0,480):
            x=shift-offset
            c.create_polygon(x,505,x+100,412,x+205,505,x+315,395,x+415,490,x+520,440,x+520,FLOOR,x,FLOOR,fill='#255563',outline='')
        for p in g.pipes:
            x=p.x
            for y1,y2 in ((0,p.top),(p.bottom,FLOOR)):
                rect(x,y1,x+PIPE_WIDTH,y2,'#17685d');rect(x+7,y1,x+13,y2,'#379687');rect(x+PIPE_WIDTH-9,y1,x+PIPE_WIDTH,y2,'#114c49')
            rect(x,p.top-19,x+PIPE_WIDTH,p.top,'#258675');rect(x,p.bottom,x+PIPE_WIDTH,p.bottom+19,'#258675')
        rect(0,FLOOR,WIDTH,HEIGHT,'#152d37');rect(0,FLOOR,WIDTH,FLOOR+5,'#6ab59f')
        for x in range(-30,WIDTH+30,32):
            xx=x-(g.ticks*DT*g.speed)%32;rect(xx,FLOOR+9,xx+15,FLOOR+12,'#35666a')
        y=g.y if g.state!='ready' else g.y+math.sin(time.perf_counter()*3)*6
        # Bird hitbox is a 28px square around its centre; decorative beak/tail are small.
        c.create_oval(BIRD_X-14,y-14,BIRD_X+14,y+14,fill='#ffcd65',outline='#9b6a36',width=2)
        c.create_oval(BIRD_X-11,y-1,BIRD_X+1,y+9,fill='#d99643',outline='')
        c.create_oval(BIRD_X+2,y-9,BIRD_X+10,y-1,fill='#fff9e8',outline='');c.create_oval(BIRD_X+6,y-7,BIRD_X+10,y-3,fill='#142b38',outline='')
        c.create_polygon(BIRD_X+12,y-1,BIRD_X+19,y+3,BIRD_X+12,y+6,fill='#f18d49',outline='')
        rect(16,15,464,67,'#183a4b');text(30,29,'S K Y H O P',10,'#9cdbca','bold',anchor='w');text(30,49,f'LEVEL {g.level:02d}',11,anchor='w');text(240,40,str(g.score).zfill(2),25,weight='bold');text(450,40,f'BEST  {max(self.board.scores() or [0])}',11,anchor='e')
        text(18,607,'SPACE / ↑  FLAP',10,'#b8d9d5',anchor='w');text(462,607,'P  PAUSE   ·   R  RESET',10,'#b8d9d5',anchor='e')
        if g.state!='playing':
            rect(42,174,438,470,'#102a39');c.create_rectangle(42,174,438,470,outline='#6ab59f',width=2)
            if g.state=='ready':
                text(240,206,'A LITTLE FLIGHT',10,'#9cdbca','bold');text(240,251,'Skyhop',36,weight='bold');text(240,295,'Thread the gaps. Beat your best.',13);text(240,333,'Speed rises every five points.',11,'#aac6cb');label='START FLIGHT'
            elif g.state=='paused':
                text(240,250,'Paused',32,weight='bold');text(240,303,'Take your time.',13);label='RESUME FLIGHT'
            else:
                text(240,204,'FLIGHT COMPLETE',10,'#9cdbca','bold');text(240,246,str(g.score).zfill(2),36,weight='bold');text(240,292,'TOP FLIGHTS',10,'#9cdbca','bold');text(240,320,'   ·   '.join(map(str,self.board.scores())),15);label='TRY AGAIN'
            rect(110,369,370,416,'#9cdbca');text(240,393,label,14,'#153c43','bold');text(240,441,'Press Space or click to continue',10,'#aac6cb')
        if self.notice:text(240,630,self.notice,9,'#ffc98b')

if __name__=='__main__':
    root=tk.Tk();App(root);root.mainloop()

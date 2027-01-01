REM > band.bas
REM Eight bars for all six built-in synths, played from strings.
REM Part of "Game sound synthesis". MIT OR Apache-2.0.

SYS "Synth_Volume",110 TO volume%
ON ERROR PROCfinish:REPORT:PRINT:END

analog%=0:lofi%=1:trio%=2:wheel%=3:noise%=4:phase%=5
PROCsounds

step%=12:REM centiseconds in a semiquaver
next%=TIME+20
FOR bar%=0 TO 7
  READ root%,third%,melody$
  FOR s%=0 TO 15
    REPEAT WAIT:UNTIL TIME>=next%
    next%+=step%
    PROCdrums(s%+1)
    PROCbass(s%+1)
    IF s%=0 PROCpad
    IF bar%>1 IF s%MOD4=2 PROCorgan
    n%=FNnote(MID$(melody$,s%+1,1))
    IF n% SYS "Synth_Note",0,n%,70,20,phase%+3
  NEXT
NEXT
next%+=200:REM the last notes die away
REPEAT WAIT:UNTIL TIME>=next%
PROCfinish
END

DEF PROCfinish
SYS "Synth_Stop",0
SYS "Synth_Volume",volume%
ENDPROC

DEF PROCdrums(s%)
LOCAL kick$,snare$,hat$
kick$ ="x.....x.x......."
snare$="....x.......x..x"
hat$  ="x.xxx.x.x.xxx.x."
IF MID$(kick$,s%,1)="x" SYS "Synth_Note",0,55,127,14,lofi%+3
IF bar%=0 ENDPROC
IF MID$(snare$,s%,1)="x" SYS "Synth_Note",0,60,95,8,noise%+3
IF MID$(hat$,s%,1)="x" SYS "Synth_Note",0,90,60,2,noise%+3
ENDPROC

DEF PROCbass(s%)
LOCAL c$
c$=MID$("1.1...8.1.5.8...",s%,1)
CASE c$ OF
  WHEN "1":SYS "Synth_Note",0,root%,60,18,trio%+3
  WHEN "5":SYS "Synth_Note",0,root%+7,50,18,trio%+3
  WHEN "8":SYS "Synth_Note",0,root%+12,50,10,trio%+3
ENDCASE
ENDPROC

DEF PROCpad
SYS "Synth_Note",0,root%+12,4,step%*15,analog%+3
SYS "Synth_Note",0,root%+12+third%,4,step%*15,analog%+3
SYS "Synth_Note",0,root%+19,4,step%*15,analog%+3
ENDPROC

DEF PROCorgan
SYS "Synth_Note",0,root%+24+third%,1,8,wheel%+3
SYS "Synth_Note",0,root%+31,1,8,wheel%+3
ENDPROC

REM a letter is a note: C to B, then c to b an octave higher
DEF FNnote(c$)
LOCAL p%
p%=INSTR("C.D.EF.G.A.Bc.d.ef.g.a.b",c$)
IF c$="." THEN =0
=59+p%

DEF PROCsounds
SYS "Synth_FEPreset",analog%,1:REM SOFT PAD
SYS "Synth_FEPreset",trio%,0  :REM FAT BASS
SYS "Synth_FEPreset",wheel%,1 :REM JAZZ PERC
SYS "Synth_FEPreset",phase%,4 :REM BELL
REM the kick: LOFI's triangle, sliding down as it dies away
SYS "Synth_FEPreset",lofi%,1
PROCset(lofi%,0,2):REM CHIP=8BIT
PROCset(lofi%,4,12):REM SWP
PROCset(lofi%,9,38):REM DEC
PROCset(lofi%,10,0):REM SUS
REM the snare and hat: one noise, whose filter follows the note
SYS "Synth_FEPreset",noise%,0
PROCset(noise%,1,0):REM COLR
PROCset(noise%,2,92):REM FREQ
PROCset(noise%,3,66):REM RES
PROCset(noise%,4,127):REM TRK
PROCset(noise%,6,0):REM DRFT
PROCset(noise%,8,0):REM ATK
PROCset(noise%,9,40):REM DEC
PROCset(noise%,10,0):REM SUS
PROCset(noise%,11,28):REM REL
ENDPROC

DEF PROCset(part%,what%,value%)
SYS "Synth_FEParam",part%,what%,value%
ENDPROC

DATA 38,3,"................"
DATA 34,4,"................"
DATA 38,3,"d..f..a...g.f..."
DATA 34,4,"d...f...d......."
DATA 41,4,"c..f..a...g.f..."
DATA 36,4,"e...g...e......."
DATA 38,3,"d..f..a...b.a..."
DATA 34,4,"f...e...d......."

REM > wind.bas
REM Twenty seconds of wind, from the NOISE synth and two slow waves.
REM Part of "Game sound synthesis". MIT OR Apache-2.0.

ON ERROR SYS "Synth_Stop",0:REPORT:PRINT:END

noise%=4:freq%=2:res%=3
SYS "Synth_FEPreset",noise%,0
SYS "Synth_FEParam",noise%,res%,85

REM a length of 0 holds the note until it is ended
SYS "Synth_Note",0,60,100,0,noise%+3

start%=TIME
REPEAT
  t=(TIME-start%)/100
  gust=0.6*SIN(t*0.9)+0.4*SIN(t*2.3)
  SYS "Synth_FEParam",noise%,freq%,74+16*gust
  WAIT:WAIT
UNTIL t>=20

SYS "Synth_Note",0,60,0,0,noise%+3

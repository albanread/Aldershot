REM > six-synths.bas
REM Plays every preset of the six built-in synths, one after another.
REM Part of "Game sound synthesis". MIT OR Apache-2.0.

ON ERROR SYS "Synth_Stop",0:REPORT:PRINT:END

SYS "Synth_FEInfo" TO synths%
FOR part%=0 TO synths%-1
  READ synth$
  SYS "Synth_FEPreset",part%,-1 TO presets%
  PRINT synth$;", engine ";part%+3;", ";presets%;" presets"
  FOR preset%=0 TO presets%-1
    READ preset$
    PRINT "  ";preset%;" ";preset$
    SYS "Synth_FEPreset",part%,preset%
    PROCphrase(part%+3)
  NEXT
NEXT
END

DEF PROCphrase(engine%)
LOCAL i%,note%
FOR i%=0 TO 3
  note%=VAL MID$("57606469",i%*2+1,2)
  SYS "Synth_Note",0,note%,50,18,engine%
  PROCwait(20)
NEXT
PROCwait(30)
ENDPROC

DEF PROCwait(cs%)
LOCAL until%
until%=TIME+cs%
REPEAT WAIT:UNTIL TIME>=until%
ENDPROC

DATA ANALOG
DATA SAW LEAD,SOFT PAD,SQR BASS,PWM STR,ACID,SINE KEY
DATA RAVE,SUB BASS,PLUCK,BRASS,WIND,STRINGS
DATA LOFI
DATA PULSE LD,WAVE BASS,ARP 8BIT,WAVE LEAD,STEP LEAD
DATA TRIO
DATA FAT BASS,ARP LEAD,SYNC LEAD,RING BELL,CHIP CHOIR
DATA WHEEL
DATA FULL ORGAN,JAZZ PERC,GOSPEL,SOFT FLUTE,ROCK DRIVE
DATA NOISE
DATA WIND,RAIN,ARCADE,METAL
DATA PHASE
DATA BRASS,ORGAN,STRING,RESO,BELL,WIRE

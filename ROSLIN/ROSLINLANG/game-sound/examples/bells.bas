REM > bells.bas
REM One bell of the TRIO synth, tuned in three ways, as three WAV files.
REM Nothing is played: the files are in Documents, to be opened.
REM Part of "Game sound synthesis". MIT OR Apache-2.0.

trio%=2:int3%=2
nl$=CHR$10
abc$="X:1"+nl$+"T:Bells"+nl$+"L:1/4"+nl$+"Q:1/4=100"+nl$+"K:Am"+nl$
abc$+="A c e a|e4|"+nl$
DIM tune% 255
$tune%=abc$
SYS "Synth_Load",0,tune%,LEN abc$ TO bells%

SYS "Synth_FEPreset",trio%,3
FOR i%=1 TO 3
  READ semitones%
  SYS "Synth_FEParam",trio%,int3%,semitones%
  file$="HostFS::Home.$.Documents.Bells"+STR$ semitones%+"/wav"
  SYS "Synth_Render",bells%,file$,trio%+3 TO frames%
  PRINT file$;", ";frames%/48000;" seconds"
NEXT
SYS "Synth_Free",bells%
END

DATA 18,12,19

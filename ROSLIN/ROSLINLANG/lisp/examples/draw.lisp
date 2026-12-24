;;; draw.lisp: a program for !GamePane. Drop this file on the !GamePane icon, or
;;; choose Run in > GamePane in !Lisp with it in front. (The suite lisp-gamepane
;;; draws this frame, with tiles and a text, in the box, from its own program.)

(gamepane:attach)                          ; the canvas the pane gives the program
(gamepane:colour 1 (gamepane:rgb 255 0 0))  ; colour 1 is red
(gamepane:colour 2 (gamepane:rgb 0 255 0))  ; and colour 2 is green
(gamepane:begin)                           ; a frame begins
(gamepane:clear 0)                         ; black
(gamepane:rect 100 100 200 100 1)          ; a red rectangle
(gamepane:rect 400 100 120 120 2)          ; a green square
(gamepane:line 320 220 600 340 2)          ; a green line
(gamepane:text 100 250 "drawn" (gamepane:rgb 255 255 255) 2)   ; white, twice the size
(gamepane:present)                         ; the frame is shown
(dotimes (i 360) (gamepane:wait))          ; six seconds, a sixtieth at a time

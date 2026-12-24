;;; squares.lisp: a program for !GraphTask. Drop this file on the !GraphTask icon,
;;; or choose Run in > GraphTask in !Lisp with it in front: the pane starts ROSLIN's
;;; Lisp with the file, and draws what the program writes as VDU codes. (The suite
;;; lisp-os draws the same two squares in the box, from its program LispOs.)

(defun vdu-plot (code x y)
  "VDU 25: PLOT CODE at X, Y, each coordinate in two bytes."
  (riscos:vdu 25 code (logand x 255) (logand (ash x -8) 255) (logand y 255) (logand (ash y -8) 255)))

(defun rectangle (x0 y0 x1 y1 colour)
  "A rectangle filled with a logical COLOUR, from PLOT's triangles: a move and
a line to its first two corners, then a triangle to each of the other corners."
  (riscos:vdu 18 0 colour)                 ; the graphics colour
  (vdu-plot 4 x0 y0)                       ; a point to start from
  (vdu-plot 5 x1 y0)                       ; a line along the bottom
  (vdu-plot 85 x1 y1)                      ; half the rectangle
  (vdu-plot 85 x0 y1))                     ; and the other half

(riscos:vdu 22 27)                         ; MODE 27
(rectangle 200 100 400 200 1)              ; a red square, low on the left
(rectangle 600 600 800 700 2)              ; and a green one, high on the right

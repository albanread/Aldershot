;;; windowsill.lisp: the program of the chapter "Objects and windows". Plants
;;; on a windowsill, that must be watered. Open it in !Lisp or !LispIDE and
;;; run it; or *Lisp --load windowsill.lisp

(require "desktop")

(defpackage :windowsill
  (:use :cl :desktop)
  (:export #:main))
(in-package :windowsill)

;;; ---- the plants ----

(defclass plant ()
  ((name :initarg :name :accessor name)
   (interval :initarg :interval :initform 7 :accessor interval :documentation "The days it can go without water.")
   (dry :initarg :dry :initform 0 :accessor dry :documentation "The days since it had any."))
  (:documentation "Something in a pot."))

(defclass cactus (plant) ()
  (:default-initargs :interval 30))

(defclass orchid (plant)
  ((waterings :initarg :waterings :initform 0 :accessor waterings)))

(defmethod initialize-instance :after ((p plant) &key)
  (unless (plusp (interval p))
    (error "~a must go at least a day without water" (name p))))

(defmethod print-object ((p plant) stream)
  (print-unreadable-object (p stream :type t)
    (format stream "~a, dry for ~d day~:p" (name p) (dry p))))

(defvar *winter* nil "Whether it is winter.")

(defgeneric thirst (plant)
  (:documentation "How much PLANT wants water: 0 not at all, 1 or more now."))
(defmethod thirst ((p plant)) (/ (dry p) (interval p)))
(defmethod thirst ((p cactus))
  "A cactus rests in winter."
  (if *winter* 0 (call-next-method)))

(defgeneric water (plant)
  (:documentation "PLANT is watered. Answers what to tell the user."))
(defmethod water ((p plant))
  (setf (dry p) 0)
  (format nil "~a has been watered" (name p)))
(defmethod water :before ((p orchid)) (incf (waterings p)))
(defmethod water ((p orchid))
  (if (zerop (mod (waterings p) 3))
      (format nil "~a, and fed" (call-next-method))
      (call-next-method)))

;;; ---- what each looks like ----

(defgeneric draw-plant (plant x)
  (:documentation "PLANT is drawn in the room for one, which begins at X."))

(defmethod draw-plant ((p plant) x)
  (let ((green (if (< (thirst p) 1) "#2E8B3D" "#A8952F")))
    (dolist (leaf '((40 110) (80 70) (120 110)))
      (draw-line (+ x 100) 260 (+ x 20 (first leaf)) (+ 40 (second leaf)) :colour green :thickness 6 :for p)
      (draw-oval (+ x (first leaf) -20) (second leaf) 80 70 :fill green :for p))))

(defmethod draw-plant ((p cactus) x)
  (draw-rectangle (+ x 75) 90 50 180 :fill "#4C8C5A" :for p)
  (draw-rectangle (+ x 35) 150 45 26 :fill "#4C8C5A" :for p)
  (draw-rectangle (+ x 35) 110 24 50 :fill "#4C8C5A" :for p))

(defmethod draw-plant :after ((p orchid) x)
  (draw-circle (+ x 100) 100 26 :fill "#C05AA8" :for p)
  (draw-circle (+ x 100) 100 9 :fill "#F2D24B" :for p))

(defmethod draw-plant :before ((p plant) x)
  (draw-polygon (list (list (+ x 50) 250) (list (+ x 150) 250) (list (+ x 135) 340) (list (+ x 65) 340))
                :fill "#B5562C" :for p)
  (draw-text (+ x 100) 362 (name p) :anchor :centre :for p))

;;; ---- the window ----

(define-window windowsill (document)
  ((plants :initform (list (make-instance 'plant :name "Fern" :dry 5)
                           (make-instance 'cactus :name "Spike" :dry 12)
                           (make-instance 'orchid :name "Ophelia" :dry 2))
           :accessor plants)
   (chosen :initform nil :accessor chosen))
  (:title "Windowsill")
  (:body '(:column
           (sill :sill :width 1040 :height 400)
           (:row (:button :water "Water" :default t :help "Waters the plant you chose.")
                 (:button :day "Next day")
                 (:button :new "New plant...")
                 (:checkbox :winter "It is winter"))
           (:text :said "Click a plant to choose it" :width 900)))
  (:values (said :said)))

(defun choose (w plant)
  (setf (chosen w) plant
        (said w) (if plant (format nil "~a: ~d day~:p without water" (name plant) (dry plant)) "Click a plant to choose it"))
  (redraw w))

(defclass sill (drawing) ()
  (:documentation "The part of the window that the plants stand on."))

(defmethod draw ((s sill))
  (let ((w (part-window s)))
    (draw-background "#DCE9F2")
    (draw-rectangle 0 340 (view-width s) 60 :fill "#E9DCC3")
    (loop for p in (plants w)
          for x from 20 by 200
          do (when (eq p (chosen w)) (draw-rectangle x 10 200 384 :outline "#1F4E8C" :thickness 4))
             (draw-plant p x))))

(defmethod item-clicked ((s sill) plant x y)
  (declare (ignore x y))
  (choose (part-window s) plant))

(defmethod command ((w windowsill) (name (eql :water)))
  (unless (chosen w) (refuse "Choose a plant first: click it."))
  (setf (said w) (water (chosen w))))

(defmethod command ((w windowsill) (name (eql :day)))
  (dolist (p (plants w)) (incf (dry p)))
  (let ((thirsty (remove-if (lambda (p) (< (thirst p) 1)) (plants w))))
    (setf (said w) (if thirsty
                       (format nil "Wanting water: ~{~a~^, ~}" (mapcar #'name thirsty))
                       "Nobody wants water today"))))

(defmethod command :after ((w windowsill) name)
  (when (member name '(:water :day))
    (modified w)
    (redraw w)))

(defmethod changed ((w windowsill) (name (eql :winter)) value)
  (setf *winter* value)
  (redraw w))

;;; ---- a dialogue box ----

(define-window new-plant (dialogue) ()
  (:title "New plant")
  (:body '(:form
           (:input :name "Name")
           (:select :kind "Kind" :options ((plant "A leafy plant") (cactus "A cactus") (orchid "An orchid")) :value "plant")
           (:row (:button :cancel "Cancel") (:button :ok "Add" :default t))))
  (:values (name :name) (kind :kind)))

(defmethod command ((w windowsill) (name (eql :new)))
  (open-window (make-instance 'new-plant :owner w)))

(defmethod accepted ((box new-plant))
  (when (string= (name box) "") (refuse "Give the plant a name."))
  (when (= (length (plants (owner box))) 5) (refuse "The windowsill is full."))
  (let ((plant (make-instance (intern (string-upcase (kind box)) :windowsill) :name (name box))))
    (setf (plants (owner box)) (append (plants (owner box)) (list plant)))
    (modified (owner box))
    (choose (owner box) plant)))

;;; ---- the file ----

(defgeneric facts (plant)
  (:documentation "What MAKE-INSTANCE needs to make PLANT again.")
  (:method-combination append))
(defmethod facts append ((p plant)) (list :name (name p) :interval (interval p) :dry (dry p)))
(defmethod facts append ((p orchid)) (list :waterings (waterings p)))

(defmethod write-document ((w windowsill) stream)
  (dolist (p (plants w))
    (format stream "~s~%" (cons (symbol-name (class-name (class-of p))) (facts p)))))

(defmethod read-document ((w windowsill) stream)
  (setf (chosen w) nil
        (plants w) (let ((*read-eval* nil))
                     (loop for (kind . facts) = (read stream nil)
                           while kind
                           collect (apply #'make-instance (intern kind :windowsill) facts)))))

(defun main ()
  (run-application 'application :name "Windowsill" :main-window 'windowsill
                                :purpose "Says which plants want water" :author "ROSLIN" :version "1.00"
                                :icon-bar '(:text "Windowsill")))

(main)

;;; greet.lisp: a Declaritive window from Lisp, as a program of its own.
;;; *Lisp --load greet.lisp opens it; Close ends it, and the Lisp with it.
;;; (The suite lisp-decl runs a window with a field, a save box and the REPL
;;; beside its loop in the box, from its program typed at the REPL.)

(declaritive:task "LispGreet"
  (let ((win (declaritive:window
              (concatenate 'string
                "{'type':'window','id':'greet','title':'Hello','open':false,'width':360,"
                " 'body':{'type':'form','children':[{'type':'input','id':'name','label':'Your name','value':'Ada'},"
                " {'type':'button','id':'go','text':'Greet','default':true},"
                " {'type':'button','id':'bye','text':'Close'}]}}"))))
    (declaritive:bind win "go"
                      (lambda (kind)
                        (declare (ignore kind))
                        (declaritive:set win "" "title"
                                        (format nil "Hello, ~a!" (declaritive:get win "name" "value")))
                        nil)
                      :click)
    (declaritive:bind win "bye" (lambda (kind) (declare (ignore kind)) t) :click)
    (declaritive:open-window win)
    (declaritive:run)))

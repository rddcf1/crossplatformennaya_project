; Configuration syntax: config contains sections, a section contains options.
; Semicolons inside string literals are NOT comments.
(define settings
  (config
    (section "server"
      (option "host" "localhost")
      (option "port" 8080))
    (section "application"
      (option "title" "Учебный Лисп; практика 3")
      (option "debug" #t)
      (option "greeting" "Hello, \"student\"!"))))
(display (to-json settings))
(newline)

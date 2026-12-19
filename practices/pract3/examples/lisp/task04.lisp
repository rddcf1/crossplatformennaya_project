; for includes both bounds; set! updates the enclosing accumulator.
(define factorial-loop
  (lambda (n)
    (define result 1)
    (for i 1 n (set! result (* result i)))
    result))
(display "factorial-loop(0) = ") (print-number (factorial-loop 0)) (newline)
(display "factorial-loop(5) = ") (print-number (factorial-loop 5)) (newline)
(display "factorial-loop(10) = ") (print-number (factorial-loop 10)) (newline)

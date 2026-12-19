; Only one branch of if is evaluated: this stops recursion at n=0.
(define factorial
  (lambda (n)
    (if (<= n 1) 1 (* n (factorial (- n 1))))))
(display "factorial(0) = ") (print-number (factorial 0)) (newline)
(display "factorial(5) = ") (print-number (factorial 5)) (newline)
(display "factorial(10) = ") (print-number (factorial 10)) (newline)

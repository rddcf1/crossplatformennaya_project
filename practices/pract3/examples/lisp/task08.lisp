; z = z*z + c, z0=0. Complex values are represented by real/imaginary parts.
(define palette (array 32 46 58 45 61 43 42 35 37 64))
(define escape
  (lambda (cx cy)
    (define zx 0.0) (define zy 0.0)
    (define count 0) (define active #t)
    (for step 1 35
      (if active
        (begin
          (define next-x (+ (- (* zx zx) (* zy zy)) cx))
          (set! zy (+ (* 2 (* zx zy)) cy))
          (set! zx next-x)
          (set! count step)
          (if (> (+ (* zx zx) (* zy zy)) 4) (set! active #f) #f))
        #f))
    (if active 64 (aref palette (mod count 9)))))
(for row 0 23
  (for col 0 71
    (print-char (escape (+ -2.2 (* col (/ 3.2 71)))
                        (+ -1.1 (* row (/ 2.2 23))))))
  (newline))
